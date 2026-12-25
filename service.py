"""Serialized device jobs, device-specific history and verified parameter changes."""

import copy
import hashlib
import json
import math
import queue
import re
import sqlite3
import threading
import time
import uuid
from colorsys import hls_to_rgb
from itertools import groupby
from pathlib import Path

from controllers import (
    CONTROLLER_ID,
    CONTROLLERS,
    DEFAULT_CONTROLLER,
    RESTART_ARM,
    RESTART_COMMAND,
    SPECIAL_FUNCTIONS,
    STATION_ADDRESS,
    load_controller,
    matches_identity,
)
from modbus import (
    RTU_OVER_TCP, ModbusClient, ModbusError, ModbusException, ModbusTimeout,
    RtuOverTcpClient,
)
from native_config import archive_table, site_token
from simulator import Simulator
from schedule_rules import CALENDARS
from registers import numeric, decode, encode, batches
from configuration import ConfigurationStore, point_info


BASE = Path(__file__).resolve().parent
DEFAULT = dict(
    mode="demo",
    host="localhost",
    port=7112,
    unit=247,
    timeout=10.0,
    pollSeconds=60,
    controller=DEFAULT_CONTROLLER,
)
# A deliberately broad plausibility range for temperature telemetry, in °C.
TEMPERATURE_RANGE = (-60, 160)
RECENT_JOBS = 50
DEVICE_DISPLAY_ORDER = (
    "sensor.vf1", "heating.flow.target", "sensor.ruef1", "sensor.af1",
    "sensor.rf1", "sensor.sf1", "hotwater.target", "heating.up1", "hotwater.slp",
    "hotwater.zp", "heating.control-output", "system.alarm", "rk1.room.day", "rk1.room.night",
)
ACTIVE_JOB_STATES = ("queued", "running")
PERSISTENT_OPERATIONS = ("write", "config-restore", "controller-restart")
STATION_POINT = "communication.station"
PUMP_POINTS = {"heating.up1", "hotwater.slp", "hotwater.zp"}
CURVE_PATTERNS = ("solid", "dashed", "dotted", "dash-dot")
CURVE_DEFAULTS = {
    "sensor.vf1": ("#be332a", "solid"),
    "heating.flow.target": ("#217345", "dashed"),
    "sensor.ruef1": ("#00008b", "dotted"),
    "sensor.af1": ("#007eb5", "dash-dot"),
    "sensor.rf1": ("#9050a2", "dashed"),
    "sensor.sf1": ("#c25d08", "dashed"),
    "hotwater.target": ("#77543b", "dash-dot"),
    "rk1.room.day": ("#8e6022", "dashed"),
    "rk1.room.night": ("#66568e", "dash-dot"),
    "heating.up1": ("#217365", "solid"),
    "hotwater.slp": ("#a43e70", "dashed"),
    "hotwater.zp": ("#536919", "dotted"),
}


def default_curve_style(point_id):
    if point_id in CURVE_DEFAULTS:
        color, pattern = CURVE_DEFAULTS[point_id]
    else:
        code = 0
        for char in point_id:
            code = (31 * code + ord(char)) & 0xFFFFFFFF
        rgb = hls_to_rgb((code % 360) / 360, 0.37, 0.54)
        color = "#" + "".join(f"{round(channel * 255):02x}" for channel in rgb)
        pattern = CURVE_PATTERNS[code % len(CURVE_PATTERNS)]
    return dict(color=color, pattern=pattern)


def validate_curve_style(style):
    if not isinstance(style, dict) or set(style) != {"color", "pattern"}:
        raise ValueError("INVALID_CURVE_STYLE")
    color, pattern = style["color"], style["pattern"]
    if (
        not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color)
        or pattern not in CURVE_PATTERNS
    ):
        raise ValueError("INVALID_CURVE_STYLE")
    return dict(color=color.lower(), pattern=pattern)


def chart_unit(point):
    if point["id"] in PUMP_POINTS:
        return "switch"
    if point["kind"] not in ("holding", "input") or any(
        point.get(field) for field in ("format", "choices", "choiceList", "action")
    ):
        return None
    unit = point.get("unit")
    if unit:
        return unit
    if point.get("group") in ("rk1", "dhw", "co6"):
        return ""
    return None


class Service:
    def __init__(self, directory):
        self.lock = threading.RLock()
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(
            directory / "monitor.sqlite3", check_same_thread=False
        )
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS app_state (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS samples (site TEXT, ts REAL, payload TEXT);
            CREATE INDEX IF NOT EXISTS sample_time ON samples(site,ts);
            CREATE INDEX IF NOT EXISTS sample_expiry ON samples(ts);
            CREATE TABLE IF NOT EXISTS snapshots (id TEXT PRIMARY KEY, site TEXT,name TEXT, ts REAL,payload TEXT);
            CREATE TABLE IF NOT EXISTS latest (site TEXT, point TEXT, value REAL, ts REAL, PRIMARY KEY(site,point));
            CREATE TABLE IF NOT EXISTS write_jobs (request TEXT PRIMARY KEY, digest TEXT, site TEXT,
                                                   id TEXT UNIQUE, payload TEXT);
            CREATE TABLE IF NOT EXISTS uncertain (site TEXT, point TEXT, job TEXT, raw INTEGER,
                                                  PRIMARY KEY(site,point));
        """)
        archive_table(self.db)
        reset = self.db.execute(
            "SELECT value FROM app_state WHERE key='last_reset'"
        ).fetchone()
        self.data_reset = json.loads(reset[0]) if reset else None
        row = self.db.execute("SELECT payload FROM settings WHERE id=1").fetchone()
        self.cfg = self.validate_profile(json.loads(row[0]) if row else DEFAULT.copy())
        self._load_controller()
        with self.db:
            for table in ("config_files", "native_files"):
                columns = self.db.execute(f"PRAGMA table_info({table})")
                if not any(column[1] == "comment" for column in columns):
                    self.db.execute(f"ALTER TABLE {table} ADD COLUMN comment TEXT NOT NULL DEFAULT ''")
        self.jobs = {}
        self._restore_writes()
        self.q = queue.Queue()
        self.stop = threading.Event()
        self.sim = None
        self.client = None
        self.connected = False
        self.observed_firmware = None
        self.last_success = None
        self.next_poll = time.monotonic() + 1
        self.worker = threading.Thread(
            target=self._worker, name="modbus-jobs", daemon=True
        )
        self.worker.start()

    def initialize_demo_history(self):
        """Supply a clearly simulated first-run trend, isolated from every proxy endpoint."""
        with self.lock:
            if (
                self.cfg["mode"] != "demo"
                or self.data_reset is not None
                or self.db.execute(
                    "SELECT 1 FROM samples WHERE site=? LIMIT 1",
                    (self.site(),),
                ).fetchone()
            ):
                return
            now = int(time.time() // 60) * 60
            records = []
            for minute in range(-48 * 60, 0):
                angle = minute * 2 * math.pi / 1440
                weather = math.sin(angle)
                load = math.sin(angle * 12)
                target = round(44.5 - 4.5 * weather, 1)
                values = {
                    "sensor.af1": round(5.4 + 3.2 * weather, 1),
                    "heating.flow.target": target,
                    "sensor.vf1": round(target - 1.3 + load * 1.6, 1),
                    "sensor.ruef1": round(32.1 - 2.8 * weather + 0.6 * load, 1),
                    "sensor.rf1": round(19.9 + 0.4 * weather, 1),
                    "sensor.sf1": round(49.1 + 1.5 * math.sin(angle * 6), 1),
                    "hotwater.target": 50,
                    "rk1.room.day": 20,
                    "rk1.room.night": 18,
                    "heating.up1": int(load > -0.76),
                    "hotwater.slp": int(minute % 360 < 24),
                    "hotwater.zp": int(minute % 60 < 12),
                }
                records.append((self.site(), now + minute * 60, json.dumps(values)))
            self.db.executemany("INSERT INTO samples VALUES (?,?,?)", records)
            self.db.commit()

    @staticmethod
    def validate_profile(cfg):
        cfg = {"controller": DEFAULT_CONTROLLER, **cfg}
        mode, host = cfg.get("mode"), cfg.get("host")
        if (
            mode not in ("demo", "proxy", RTU_OVER_TCP)
            or not isinstance(host, str)
            or not host.strip()
            or len(host) > 253
        ):
            raise ValueError("INVALID_PROFILE")
        if (
            not isinstance(cfg["controller"], str)
            or cfg["controller"] not in CONTROLLERS
        ):
            raise ValueError("INVALID_CONTROLLER_PROFILE")
        for key, low, high in (
            ("port", 1, 65535),
            ("unit", 1, 247),
            ("pollSeconds", 0, 86400),
        ):
            if type(cfg.get(key)) is not int or not low <= cfg[key] <= high:
                raise ValueError("INVALID_" + key.upper())
        if cfg["pollSeconds"] and cfg["pollSeconds"] < 5:
            raise ValueError("MINIMUM_POLL_5_SECONDS")
        if not numeric(cfg.get("timeout")) or not 0.1 <= cfg["timeout"] <= 30:
            raise ValueError("INVALID_TIMEOUT")
        return {key: (host.strip() if key == "host" else cfg[key]) for key in DEFAULT}

    def site(self):
        with self.lock:
            key = self._profile_site(self.cfg)
            row = self.db.execute(
                "SELECT value FROM app_state WHERE key=?", ("site_alias/" + key,)
            ).fetchone()
            return row[0] if row else key

    @staticmethod
    def _profile_site(profile):
        # Keep the existing 3.11 database keys. The legacy profile has its own history.
        legacy = profile["controller"] != DEFAULT_CONTROLLER
        if profile["mode"] == "demo":
            return profile["controller"] + "-demo" if legacy else "demo"
        parts = [profile["host"].lower(), profile["port"], profile["unit"]]
        if legacy:
            parts.append(profile["controller"])
        if profile["mode"] == RTU_OVER_TCP:
            parts.insert(0, RTU_OVER_TCP)
        return json.dumps(parts)

    def _load_controller(self):
        self.controller, self.document = load_controller(self.cfg["controller"])
        self.points = {p["id"]: p for p in self.document["points"]}
        self.configuration = ConfigurationStore(self, BASE / self.controller["catalog"])
        self.all_points = {
            **self.configuration.parameters,
            **self.points,
            **self.configuration.points,
        }

    def _restore_writes(self):
        rows = self.db.execute(
            "SELECT payload FROM write_jobs WHERE site=? ORDER BY rowid DESC LIMIT 100",
            (self.site(),),
        ).fetchall()
        for (payload,) in reversed(rows):
            job = json.loads(payload)
            if job["status"] in ("queued", "running"):
                pending = {
                    r[0]
                    for r in self.db.execute(
                        "SELECT point FROM uncertain WHERE job=?", (job["id"],)
                    )
                }
                for r in job["results"]:
                    if r["id"] in pending:
                        r["state"] = "unknown"
                    elif r["state"] == "pending":
                        r["state"] = "skipped"
                job.update(
                    status="partial", error="SERVICE_RESTARTED", ended=time.time()
                )
                self._save_write(job)
            self.jobs[job["id"]] = job
        self.db.commit()

    def _save_write(self, job):
        if job["type"] in PERSISTENT_OPERATIONS:
            self.db.execute(
                "UPDATE write_jobs SET payload=? WHERE id=?",
                (json.dumps(job), job["id"]),
            )

    def _active(self):
        return [
            p
            for p in self.points.values()
            if self.cfg["mode"] == "demo" or p.get("live", True)
        ]

    def _selectable_values(self):
        active = {p["id"]: self._parameter(p["id"]) for p in self._active()}
        active.update(
            (point["id"], point) for point in self._active_parameters()
            if not point.get("writeGroup") and not point.get("scheduleKey")
        )
        return active

    def _display_setting(self, name, default):
        row = self.db.execute(
            "SELECT value FROM app_state WHERE key=?", (name + "/" + self.site(),)
        ).fetchone()
        return json.loads(row[0]) if row else default

    def _save_display_setting(self, name, value):
        self.db.execute(
            "INSERT OR REPLACE INTO app_state(key,value) VALUES (?,?)",
            (name + "/" + self.site(), json.dumps(value)),
        )

    def _device_selection(self, options):
        ids = self._display_setting("device_values", None)
        if ids is None:
            ids = [point["id"] for point in self._active()]
        return [key for key in ids if key in options]

    def _validate_device_selection(self, selected, options):
        if (
            not isinstance(selected, list) or len(selected) > len(options)
            or any(not isinstance(key, str) or key not in options for key in selected)
            or len(set(selected)) != len(selected)
        ):
            raise ValueError("INVALID_DEVICE_VALUES")

    @staticmethod
    def _top_device_selection(selected, preferred=()):
        ordered = [key for key in DEVICE_DISPLAY_ORDER if key in selected]
        ordered.extend(key for key in selected if key not in DEVICE_DISPLAY_ORDER)
        top = [key for key in preferred if key in selected]
        return (top + [key for key in ordered if key not in top])[:4]

    def _validate_top_device_selection(self, top, selected):
        self._validate_device_selection(top, selected)
        if len(top) != min(4, len(selected)):
            raise ValueError("INVALID_DEVICE_VALUES")

    def set_device_selection(self, payload):
        with self.lock, self.db:
            self._check_expected_profile(payload, required=True)
            selected = payload.get("points")
            self._validate_device_selection(selected, self._selectable_values())
            if "topDevicePoints" in payload:
                top = payload["topDevicePoints"]
                self._validate_top_device_selection(top, selected)
            else:
                top = self._top_device_selection(selected, self._display_setting("top_device_values", []))
            self._save_display_setting("device_values", selected)
            self._save_display_setting("top_device_values", top)
            return {"points": selected}

    def _curve_overrides(self, options):
        return {
            key: style
            for key, style in self._display_setting("curve_styles", {}).items()
            if key in options and chart_unit(options[key]) is not None
        }

    def set_curve_style(self, payload):
        with self.lock, self.db:
            self._check_expected_profile(payload, required=True)
            key = payload.get("point")
            options = self._selectable_values()
            if not isinstance(key, str) or key not in options or chart_unit(options[key]) is None:
                raise ValueError("INVALID_CURVE_STYLE")
            overrides = self._curve_overrides(options)
            default = default_curve_style(key)
            change = payload.get("style")
            if change is None and "style" in payload:
                style = default
            elif isinstance(change, dict) and change and set(change) <= {"color", "pattern"}:
                style = validate_curve_style({**overrides.get(key, default), **change})
            else:
                raise ValueError("INVALID_CURVE_STYLE")
            if style == default:
                overrides.pop(key, None)
            else:
                overrides[key] = style
            self._save_display_setting("curve_styles", overrides)
            return {"style": style}

    def set_curve_visibility(self, payload):
        with self.lock, self.db:
            self._check_expected_profile(payload, required=True)
            point, enabled = payload.get("point"), payload.get("enabled")
            options = self._selectable_values()
            if (
                type(enabled) is not bool
                or not isinstance(point, str)
                or point not in options
                or chart_unit(options[point]) is None
            ):
                raise ValueError("INVALID_CURVE_VISIBILITY")
            visibility = self._display_setting("curve_visibility", {})
            visibility[point] = enabled
            self._save_display_setting("curve_visibility", visibility)
            return {"enabled": enabled}

    def dashboard(self, options=None):
        if options is None:
            options = self._selectable_values()
        selected = self._device_selection(options)
        styles = self._curve_overrides(options)
        top = self._top_device_selection(selected, self._display_setting("top_device_values", []))
        return dict(devicePoints=selected, topDevicePoints=top,
                    seriesStyles=self._with_default_styles(selected, styles, options))

    @staticmethod
    def _with_default_styles(selected, styles, options):
        return {
            **{
                key: default_curve_style(key)
                for key in selected
                if key not in styles and chart_unit(options[key]) is not None
            },
            **styles,
        }

    def validate_dashboard(self, data):
        if not isinstance(data, dict) or set(data) not in (
            {"devicePoints", "seriesStyles"}, {"devicePoints", "seriesStyles", "topDevicePoints"}
        ):
            raise ValueError("CONFIG_DASHBOARD_INVALID")
        options = self._selectable_values()
        selected, styles = data["devicePoints"], data["seriesStyles"]
        if not isinstance(styles, dict) or len(styles) > len(options) or any(
            key not in options or chart_unit(options[key]) is None for key in styles
        ):
            raise ValueError("CONFIG_DASHBOARD_INVALID")
        try:
            self._validate_device_selection(selected, options)
            top = data.get("topDevicePoints", self._top_device_selection(selected))
            self._validate_top_device_selection(top, selected)
            styles = {key: validate_curve_style(style) for key, style in styles.items()}
        except ValueError as exc:
            raise ValueError("CONFIG_DASHBOARD_INVALID") from exc
        return dict(devicePoints=selected, topDevicePoints=top,
                    seriesStyles=self._with_default_styles(selected, styles, options))

    def store_dashboard(self, data):
        styles = {
            key: style for key, style in data["seriesStyles"].items()
            if style != default_curve_style(key)
        }
        self._save_display_setting("device_values", data["devicePoints"])
        self._save_display_setting("top_device_values", data["topDevicePoints"])
        self._save_display_setting("curve_styles", styles)

    def _device_read_points(self):
        options = self._selectable_values()
        points = {p["id"]: p for p in self._active()}
        for key in self._device_selection(options):
            points.setdefault(key, options[key])
        return list(points.values())

    def _parameter(self, key):
        return self.configuration.parameters.get(key) or self.points.get(key)

    def _active_parameters(self):
        return [
            p
            for p in self.configuration.parameters.values()
            if self.cfg["mode"] == "demo" or p.get("live", True)
        ]

    def _parameter_writable(self, point):
        return bool(
            point
            and point["write"]
            and not point.get("writeGroup")
            and not point.get("manualRestore")
            and (
                self.cfg["mode"] == "demo"
                or point.get("live", True)
                and point.get("liveWrite", True)
            )
        )

    def _close_link(self):
        if self.client:
            self.client.close()
            self.client = None
        if self.sim:
            self.sim.close()
            self.sim = None

    def configure(self, cfg):
        validated = self.validate_profile(cfg)
        with self.lock:
            self._require_idle()
            self._close_link()
            changed_controller = self.cfg["controller"] != validated["controller"]
            self.cfg = validated
            if changed_controller:
                self._load_controller()
            self.connected = False
            self.last_success = None
            self.jobs.clear()
            self.configuration.previews.clear()
            self._restore_writes()
            self.db.execute(
                "INSERT OR REPLACE INTO settings VALUES (1,?)", (json.dumps(validated),)
            )
            self.db.commit()
            self.next_poll = time.monotonic() + 1

    @staticmethod
    def _new_client(cfg, host, port):
        client_type = RtuOverTcpClient if cfg["mode"] == RTU_OVER_TCP else ModbusClient
        return client_type(host, port, cfg["unit"], cfg["timeout"])

    def _link(self):
        if self.client is None:
            host, port = self.cfg["host"], self.cfg["port"]
            if self.cfg["mode"] == "demo":
                self.sim = Simulator(
                    dict(self.document, points=list(self.all_points.values())),
                    unit=self.cfg["unit"],
                )
                self.sim.start()
                host, port = "127.0.0.1", self.sim.port
            self.client = self._new_client(self.cfg, host, port)
        return self.client

    def _values(self):
        rows = self.db.execute(
            "SELECT point,value,ts FROM latest WHERE site=?", (self.site(),)
        )
        return {
            key: {"v": self._plausible_value(self.points.get(key), value), "ts": ts}
            for key, value, ts in rows
        }

    @staticmethod
    def _plausible_value(point, value):
        if point and point.get("unit") == "°C":
            low, high = TEMPERATURE_RANGE
            if not numeric(value) or not low <= value <= high:
                return None
        return value

    def reset_local_data(self, scope, confirmed):
        if (
            type(confirmed) is not bool
            or not confirmed
            or scope not in ("history", "all")
        ):
            raise ValueError("DATA_RESET_CONFIRMATION")
        with self.lock:
            if self.stop.is_set():
                raise ValueError("SERVICE_STOPPING")
            self._require_idle()
            if (
                scope == "all"
                and self.db.execute("SELECT 1 FROM uncertain LIMIT 1").fetchone()
            ):
                raise ValueError("DATA_RESET_UNVERIFIED_WRITE")
            marker = {"id": uuid.uuid4().hex, "scope": scope}
            with self.db:
                self.db.execute("DELETE FROM samples")
                self.db.execute("DELETE FROM latest")
                if scope == "all":
                    self.db.execute("DELETE FROM settings")
                    self.db.execute("DELETE FROM snapshots")
                    self.db.execute("DELETE FROM config_files")
                    self.db.execute("DELETE FROM native_files")
                    self.db.execute("DELETE FROM write_jobs")
                    self.db.execute(
                        "DELETE FROM app_state WHERE key LIKE 'jobs_cleared/%' "
                        "OR key LIKE 'device_values/%' OR key LIKE 'site_alias/%' "
                        "OR key LIKE 'calendar_comments/%' OR key LIKE 'curve_styles/%' "
                        "OR key LIKE 'top_device_values/%' OR key LIKE 'curve_visibility/%'"
                    )
                self.db.execute(
                    "INSERT OR REPLACE INTO app_state(key,value) VALUES ('last_reset',?)",
                    (json.dumps(marker),),
                )
            self.last_success = None
            self.data_reset = marker
            if scope == "all":
                self._close_link()
                changed_controller = self.cfg["controller"] != DEFAULT_CONTROLLER
                self.cfg = DEFAULT.copy()
                if changed_controller:
                    self._load_controller()
                self.connected = False
                self.jobs.clear()
                self.configuration.previews.clear()
            else:
                self.jobs = {
                    k: j
                    for k, j in self.jobs.items()
                    if j["type"] not in ("read", "parameters-read")
                }
            self.next_poll = time.monotonic() + self.cfg["pollSeconds"]
            return marker

    def clear_job_list(self, payload):
        if payload.get("confirmed") is not True:
            raise ValueError("JOB_CLEAR_CONFIRMATION")
        with self.lock, self.db:
            self._check_expected_profile(payload)
            # Keep write receipts available for readback, duplicate requests and restore plans.
            self.db.execute(
                "INSERT OR REPLACE INTO app_state(key,value) VALUES (?,?)",
                ("jobs_cleared/" + self.site(), str(time.time())),
            )

    def _recent_jobs(self):
        saved = self.db.execute(
            "SELECT value FROM app_state WHERE key=?", ("jobs_cleared/" + self.site(),)
        ).fetchone()
        cutoff = float(saved[0]) if saved else 0
        return [
            job
            for job in reversed(self.jobs.values())
            if job["status"] in ACTIVE_JOB_STATES or (job.get("ended") or 0) > cutoff
        ][:RECENT_JOBS]

    def state(self, include_parameters=False, include_device_options=False):
        with self.lock:
            snaps = self.db.execute(
                "SELECT id,name,ts FROM snapshots WHERE site=? ORDER BY ts DESC",
                (self.site(),),
            )
            values = self._values()
            options = self._selectable_values()
            dashboard = self.dashboard(options)
            selected = dashboard["devicePoints"]
            data = dict(
                mode=self.cfg["mode"],
                profile=self.cfg.copy(),
                controller=dict(
                    model=self.controller["model"],
                    firmware=self.observed_firmware if self.connected else self.controller["firmware"],
                    firmwareSeries=self.controller["firmwareSeries"],
                    system=self.controller["system"],
                ),
                pollSeconds=self.cfg["pollSeconds"],
                connected=self.connected,
                lastSuccess=self.last_success,
                temperatureRange=TEMPERATURE_RANGE,
                dataReset=self.data_reset,
                values={key: values[key] for key in set(self.points) | set(selected) if key in values},
                devicePoints=[
                    dict(self.configuration.parameter_info(options[key]), chartUnit=chart_unit(options[key]))
                    for key in selected
                ],
                topDevicePoints=dashboard["topDevicePoints"],
                seriesStyles=dashboard["seriesStyles"],
                curveVisibility=self._display_setting("curve_visibility", {}),
                parameterChoices=self.configuration.catalog.get("choices", {}),
                stationAddress=values.get(STATION_POINT, {}).get("v"),
                points=[
                    dict(
                        p,
                        write=p["write"]
                        and (self.cfg["mode"] == "demo" or p.get("liveWrite", True)),
                    )
                    for p in self._active()
                ],
                jobs=copy.deepcopy(self._recent_jobs()),
                snapshots=[dict(id=k, name=n, ts=t) for k, n, t in snaps],
                configBackups=self.configuration.index(),
                configCoverage=dict(
                    self.configuration.catalog["coverage"],
                    count=len(self.configuration.points),
                ),
            )
            if include_device_options:
                data["deviceOptions"] = [self.configuration.parameter_info(p) for p in options.values()]
                data["defaultDevicePoints"] = [p["id"] for p in self._active()]
            if include_parameters:
                data.update(
                    self.configuration.parameter_view(self._active_parameters(), values)
                )
            return data

    def history(self, hours):
        if hours not in (6, 24, 48):
            raise ValueError("INVALID_HISTORY_WINDOW")
        with self.lock:
            # At most about 2,880 chart points. SQLite returns the payload of the
            # row containing MAX(ts) within each display bucket.
            bucket = max(1, hours * 3600 // 2880)
            rows = self.db.execute(
                """SELECT MAX(ts),payload FROM samples WHERE site=? AND ts>=?
                                      GROUP BY CAST(ts/? AS INTEGER) ORDER BY MAX(ts)""",
                (self.site(), time.time() - hours * 3600, bucket),
            )
            options = self._selectable_values()
            points = dict(self.points)
            points.update(
                (key, options[key]) for key in self._device_selection(options)
                if chart_unit(options[key]) is not None
            )
            samples = []
            excluded = 0
            for timestamp, payload in rows:
                values = {}
                for key, value in json.loads(payload).items():
                    if key not in points:
                        continue
                    filtered = self._plausible_value(points[key], value)
                    if value is not None and filtered is None:
                        excluded += 1
                    values[key] = filtered
                samples.append({"ts": timestamp, "values": values})
            return {"interval": bucket, "samples": samples, "excluded": excluded}

    def snapshot(self, name):
        if not isinstance(name, str) or not name.strip() or len(name) > 100:
            raise ValueError("INVALID_NAME")
        with self.lock:
            if not self.last_success or not self.connected:
                raise ValueError("COMPLETE_READ_REQUIRED")
            # Freeze exactly the last successful complete read, including its timestamp.
            row = self.db.execute(
                "SELECT payload FROM samples WHERE site=? AND ts=?",
                (self.site(), self.last_success),
            ).fetchone()
            if not row:
                raise ValueError("COMPLETE_READ_REQUIRED")
            key = uuid.uuid4().hex
            values = {
                point: value for point, value in json.loads(row[0]).items()
                if point in self.points
            }
            self.db.execute(
                "INSERT INTO snapshots VALUES (?,?,?,?,?)",
                (key, self.site(), name.strip(), self.last_success, json.dumps(values)),
            )
            self.db.commit()
            return {"id": key}

    def get_snapshot(self, key):
        with self.lock:
            row = self.db.execute(
                "SELECT name,ts,payload FROM snapshots WHERE site=? AND id=?",
                (self.site(), key),
            ).fetchone()
            if row is None:
                raise KeyError(key)
            return dict(id=key, name=row[0], ts=row[1], values=json.loads(row[2]))

    def delete_snapshot(self, payload):
        if payload.get("confirmed") is not True:
            raise ValueError("SNAPSHOT_DELETE_CONFIRMATION")
        key = payload.get("id")
        if not isinstance(key, str) or not key or len(key) > 100:
            raise ValueError("INVALID_SNAPSHOT_ID")
        with self.lock:
            self._check_expected_profile(payload, required=True)
            with self.db:
                result = self.db.execute(
                    "DELETE FROM snapshots WHERE id=? AND site=?", (key, self.site())
                )
                return {"deleted": result.rowcount == 1}

    def update_config_file(self, action, payload):
        kind = payload.get("kind")
        if kind == "backup":
            table, id_length = "config_files", 32
        elif kind == "native":
            table, id_length = "native_files", 64
        else:
            raise ValueError("INVALID_CONFIG_FILE_ID")
        key = payload.get("id")
        if not isinstance(key, str) or len(key) != id_length or not re.fullmatch(r"[a-f0-9]+", key):
            raise ValueError("INVALID_CONFIG_FILE_ID")
        if action == "comment":
            comment = payload.get("comment")
            if (
                not isinstance(comment, str)
                or len(comment) > 500
                or re.search(r"[\x00\ud800-\udfff]", comment)
            ):
                raise ValueError("INVALID_CONFIG_COMMENT")
            comment = comment.strip()
        elif payload.get("confirmed") is not True:
            raise ValueError("CONFIG_FILE_DELETE_CONFIRMATION")

        with self.lock, self.db:
            self._check_expected_profile(payload, required=True)
            site = self.site()
            if kind == "native" and payload.get("site") != site_token(site):
                raise ValueError("PROFILE_CHANGED")
            if action == "comment":
                result = self.db.execute(
                    f"UPDATE {table} SET comment=? WHERE id=? AND site=?", (comment, key, site)
                )
                if not result.rowcount:
                    raise KeyError(key)
                return {"comment": comment}
            result = self.db.execute(f"DELETE FROM {table} WHERE id=? AND site=?", (key, site))
            return {"deleted": result.rowcount == 1}

    def _check_expected_profile(self, payload, required=False):
        if not required and "expectedProfile" not in payload:
            return
        expected = {k: self.cfg[k] for k in ("mode", "host", "port", "unit")}
        controller = self.cfg["controller"]
        supplied = payload.get("expectedProfile")
        if supplied != dict(expected, controller=controller) and not (
            controller == DEFAULT_CONTROLLER and supplied == expected
        ):
            raise ValueError("PROFILE_CHANGED")

    def submit(self, op, payload=None):
        with self.lock:
            if self.stop.is_set():
                raise ValueError("SERVICE_STOPPING")
            if any(
                j["type"] == "station-adopt" and j["status"] in ACTIVE_JOB_STATES
                for j in self.jobs.values()
            ):
                raise ValueError("JOB_ACTIVE")
            changes = []
            calendar_edits = {}
            payload = payload or {}
            persistent = op in PERSISTENT_OPERATIONS
            self._check_expected_profile(
                payload, required=op in (
                    "config-preview", "config-restore", "station-prepare", "station-adopt",
                    "controller-restart", "calendar-read",
                )
            )
            if op == "parameters-read":
                for job in self.jobs.values():
                    if job["type"] == op and job["status"] in ACTIVE_JOB_STATES:
                        return {"id": job["id"]}
            if op == "controller-restart" and payload.get("confirmed") is not True:
                raise ValueError("CONTROLLER_RESTART_CONFIRMATION")
            if persistent:
                key = payload.get("requestId")
                if not isinstance(key, str) or not 1 <= len(key) <= 128:
                    raise ValueError("REQUEST_ID_REQUIRED")
                changes = payload.get("changes") if op == "write" else []
                digest = hashlib.sha256(
                    json.dumps(
                        [self.site(), changes]
                        if op == "write"
                        else [
                            self.site(),
                            op,
                            payload.get("previewId"),
                            payload.get("skipBlocked", False),
                        ],
                        sort_keys=True,
                    ).encode()
                ).hexdigest()
                receipt = self.db.execute(
                    "SELECT id,digest FROM write_jobs WHERE request=?", (key,)
                ).fetchone()
                if receipt:
                    existing, fingerprint = receipt
                    if fingerprint != digest:
                        raise ValueError("REQUEST_ID_CONFLICT")
                    return {"id": existing}
                if op == "config-restore":
                    plan = self.configuration.get_preview(payload.get("previewId"))
                    result = plan["result"]
                    if plan.get("claimed"):
                        raise ValueError("CONFIG_PREVIEW_STALE")
                    if not result["canRestore"]:
                        raise ValueError("CONFIG_NO_CHANGES")
                    changes = result["changes"]
                    if (
                        changes and (result["blocked"] or result.get("nativeOmitted"))
                        and payload.get("skipBlocked") is not True
                    ):
                        raise ValueError("CONFIG_RESTORE_BLOCKED")
            writing = op == "write" or (op == "config-restore" and bool(changes))
            if writing:
                if not isinstance(changes, list) or not 1 <= len(changes) <= len(
                    self.all_points
                ):
                    raise ValueError("INVALID_CHANGES")
                if op == "write":
                    changes, calendar_edits = self.configuration.expand_direct_changes(changes)
                ids = set()
                for change in changes:
                    if not isinstance(change, dict):
                        raise ValueError("INVALID_CHANGE")
                    pid = change.get("id")
                    if not isinstance(pid, str):
                        raise ValueError("INVALID_CHANGE")
                    p = (
                        self._parameter(pid)
                        if op == "write"
                        else self.configuration.points.get(pid)
                    )
                    grouped = (
                        p
                        and p.get("writeGroup")
                        and change.get("writeGroup") == p["writeGroup"]
                    )
                    if (
                        not p
                        or not p["write"]
                        or p["id"] in ids
                        or (
                            op == "write"
                            and not grouped
                            and not self._parameter_writable(p)
                        )
                        or (
                            self.cfg["mode"] != "demo"
                            and (
                                not p.get("live", True) or not p.get("liveWrite", True)
                            )
                        )
                    ):
                        raise ValueError("PARAMETER_NOT_WRITABLE")
                    if not numeric(change.get("old")):
                        raise ValueError("BASELINE_REQUIRED")
                    raw = encode(p, change.get("value"))
                    if "allowedRaw" in p and raw not in p["allowedRaw"]:
                        raise ValueError("VALUE_OUT_OF_RANGE")
                    ids.add(p["id"])
            elif op == "config-preview":
                if "nativeId" in payload:
                    from native_config import mapped_native

                    native = mapped_native(self, payload["nativeId"])
                    changes = {"native": native, "firmware": native["firmware"]}
                else:
                    doc = payload.get("file")
                    values, dashboard = self.configuration.validate(doc)
                    changes = {
                        "values": values, "sourceMode": doc["sourceMode"],
                        "dashboard": dashboard, "firmware": doc["identity"]["firmware"],
                    }
            elif op == "config-backup":
                changes = self.dashboard()
            elif op == "calendar-read":
                changes = payload.get("calendar")
                if not isinstance(changes, str) or changes not in CALENDARS:
                    raise ValueError("INVALID_CALENDAR")
            elif op == "station-adopt":
                self._require_idle()
                unit = payload.get("unit")
                if type(unit) is not int or not 1 <= unit <= 247:
                    raise ValueError("INVALID_UNIT")
                prepared = payload.get("preparedJobId")
                source = self.jobs.get(prepared) if isinstance(prepared, str) else None
                if not source or source["type"] != "station-prepare" or source["status"] != "done":
                    raise ValueError("STATION_PREPARATION_REQUIRED")
                changes = {"unit": unit, **source["stationSource"]}
            elif op == "controller-restart":
                self._require_idle()
            elif op not in ("read", "parameters-read", "config-restore", "station-prepare"):
                raise ValueError("INVALID_OPERATION")
            if self.q.qsize() >= 24:
                raise ValueError("QUEUE_FULL")
            job_id = uuid.uuid4().hex
            if writing:
                items = changes
            elif op == "read":
                items = self._device_read_points()
            elif op == "parameters-read":
                items = self._active_parameters()
            elif op == "calendar-read":
                items = self.configuration.groups[changes]
            elif op.startswith("station-"):
                items = [self._parameter(STATION_POINT)]
            elif op == "controller-restart":
                items = [dict(id="controller.restart", de="Reglerneustart", en="Controller restart")]
            else:
                items = []
            results = [dict(id=i["id"], state="pending") for i in items]
            if writing:
                for r, c in zip(results, changes):
                    r.update(old=c["old"], target=c["value"])
                    if op == "config-restore":
                        r.update({k: c[k] for k in ("de", "en", "unit")})
                    else:
                        r.update(point_info(self._parameter(r["id"])))
            elif op in ("parameters-read", "calendar-read") or op.startswith(("station-", "controller-")):
                for r, p in zip(results, items):
                    r.update(point_info(p))
            job = dict(
                id=job_id,
                type=op,
                status="queued",
                done=0,
                total=len(self.configuration.points)
                if op in ("config-preview", "config-backup")
                else len(items),
                results=results,
                metrics=dict(
                    requests=0, retries=0, timeouts=0, reconnects=0, duration=0
                ),
                log=[],
            )
            if calendar_edits:
                job["calendarEdits"] = calendar_edits
            if persistent:
                self.db.execute(
                    "INSERT INTO write_jobs VALUES (?,?,?,?,?)",
                    (key, digest, self.site(), job_id, json.dumps(job)),
                )
                self.db.commit()
            if op == "config-restore":
                plan["claimed"] = job_id
                changes = plan
            self.jobs[job_id] = job
            if len(self.jobs) > 100:
                self.jobs.pop(next(iter(self.jobs)))
            self.q.put((job, changes))
            return {"id": job_id}

    def _io(self, job, phase, kind, addr, count_or_value, write=False, *, client=None):
        client = client or self._link()
        before = client.connects
        with self.lock:
            job["metrics"]["requests"] += 1
        try:
            if write:
                if isinstance(count_or_value, list):
                    return client.write_words(addr, count_or_value)
                return client.write(kind, addr, count_or_value)
            return client.read(kind, addr, count_or_value)
        except (ModbusError, OSError) as exc:
            with self.lock:
                if isinstance(exc, ModbusTimeout):
                    job["metrics"]["timeouts"] += 1
                job["log"].append(
                    dict(
                        ts=time.time(),
                        phase=phase,
                        kind=kind,
                        address=addr,
                        count=(
                            len(count_or_value)
                            if isinstance(count_or_value, list)
                            else 1
                        )
                        if write
                        else count_or_value,
                        error=str(exc),
                    )
                )
            raise
        finally:
            with self.lock:
                job["metrics"]["reconnects"] += max(0, client.connects - max(before, 1))

    def _identity(self, job, retry=True, *, client=None):
        ident = self.document["identity"]
        if set(ident) != {"model", "firmware", "system"}:
            raise ValueError("MISSING_IDENTITY_DEFINITION")
        fields = list(ident.values())
        lo, hi = min(f["address"] for f in fields), max(f["address"] for f in fields)
        try:
            words = self._io(job, "identity", "holding", lo, hi - lo + 1, client=client)
        except (ModbusError, OSError) as exc:
            if not retry or isinstance(exc, ModbusException):
                raise
            with self.lock:
                job["metrics"]["retries"] += 1
            return self._identity(job, False, client=client)
        observed = {key: words[field["address"] - lo] for key, field in ident.items()}
        if not matches_identity(self.document, observed):
            details = " ".join(
                f"{name}={observed[name]}"
                for name in ("model", "system", "firmware")
            )
            raise ValueError(f"PROFILE_MISMATCH {details}")
        return observed

    def _read(self, job, phase, kind, addr, count):
        try:
            return self._io(job, phase, kind, addr, count)
        except (ModbusError, OSError) as exc:
            if isinstance(exc, ModbusException):
                raise
            with self.lock:
                job["metrics"]["retries"] += 1
            self._identity(job, False)
            return self._io(job, phase, kind, addr, count)

    def _read_point_block(self, job, phase, points):
        first = points[0]
        words = self._read(job, phase, first["kind"], first["address"], len(points))
        for index, point in enumerate(points):
            if "ownership" in point and self._read(
                job, "mode-ownership", "coil", point["ownership"], 1
            )[0]:
                words[index] = 1  # Auto releases remote ownership to the controller.
        return words

    def _record(self, point_id, value, ts):
        if self._parameter(point_id) is None:
            return
        self.db.execute(
            "INSERT OR REPLACE INTO latest VALUES (?,?,?,?)",
            (self.site(), point_id, value, ts),
        )

    def _reconcile(self, job):
        """Resolve interrupted writes using a fresh read before issuing new device work."""
        with self.lock:
            rows = self.db.execute(
                "SELECT point,job,raw FROM uncertain WHERE site=?", (self.site(),)
            ).fetchall()
        for pid, old_id, expected in rows:
            p = self.all_points[pid]
            actual = self._read_point_block(job, "reconcile", [p])[0]
            with self.lock:
                previous = self.jobs.get(old_id)
                if previous is None:
                    row = self.db.execute(
                        "SELECT payload FROM write_jobs WHERE id=?", (old_id,)
                    ).fetchone()
                    previous = json.loads(row[0])
                item = next(r for r in previous["results"] if r["id"] == pid)
                item.update(
                    value=decode(p, actual),
                    state="verified" if actual == expected else "failed",
                )
                if actual != expected:
                    item["error"] = "READBACK_MISMATCH"
                previous["done"] = sum(
                    r["state"] not in ("unknown", "pending", "skipped")
                    for r in previous["results"]
                )
                if previous["type"] == "write" and all(
                    r["state"] == "verified" for r in previous["results"]
                ):
                    previous.update(status="done", ended=time.time())
                    previous.pop("error", None)
                previous["log"].append(
                    dict(ts=time.time(), phase="reconciled", point=pid)
                )
                self._record(pid, item["value"], time.time())
                if (group := p.get("writeGroup")) in CALENDARS:
                    self.configuration._store_verified_calendar_comments(previous, group)
                self._save_write(previous)
                self.db.execute(
                    "DELETE FROM uncertain WHERE site=? AND point=?", (self.site(), pid)
                )
                self.db.commit()

    def _read_job(self, job):
        sample = {}
        base = {p["id"] for p in self._active()}
        by_id = {r["id"]: r for r in job["results"]}
        # Additional selected values can fail independently of the measured series.
        blocks = batches(self.points[key] for key in by_id if key in base)
        blocks.extend(batches(self._parameter(key) for key in by_id if key not in base))
        for block in blocks:
            try:
                raw = self._read_point_block(job, "block", block)
            except ModbusException as exc:
                with self.lock:
                    for p in block:
                        by_id[p["id"]].update(state="failed", error=str(exc))
                    job["done"] += len(block)
                continue
            with self.lock:
                ts = time.time()
                for p, word in zip(block, raw):
                    v = self._plausible_value(self.points.get(p["id"]), decode(p, word))
                    if p["id"] in base or chart_unit(p) is not None:
                        sample[p["id"]] = v
                    self._record(p["id"], v, ts)
                    by_id[p["id"]].update(state="read", value=v)
                self.db.commit()
                job["done"] += len(block)
        with self.lock:
            ts = time.time()
            self.db.execute(
                "INSERT INTO samples VALUES (?,?,?)",
                (self.site(), ts, json.dumps(sample)),
            )
            self.db.execute("DELETE FROM samples WHERE ts<?", (ts - 3 * 86400,))
            self.db.commit()
            if base and base.issubset(sample):
                self.last_success = ts
            passed = sum(result["state"] == "read" for result in by_id.values())
            return "done" if passed == job["total"] else "partial" if passed else "error"

    def _write_job(self, job, changes, results=None):
        if results is None:
            results = job["results"]
        for result, change in zip(results, changes):
            pid = change["id"]
            p = (
                self._parameter(pid)
                if job["type"] == "write"
                else self.configuration.points[pid]
            )
            value = change["value"]
            target = encode(p, value)

            def read_one(phase):
                return self._read_point_block(job, phase, [p])[0]

            current = read_one("preflight")
            if decode(p, current) != change["old"]:
                with self.lock:
                    result.update(state="conflict", value=decode(p, current))
                    self._record(p["id"], decode(p, current), time.time())
                    self.db.commit()
                    job["done"] += 1
                break
            if not self.configuration.check_live_limits(job, p, value):
                with self.lock:
                    result.update(
                        state="conflict", value=decode(p, current), error="DEPENDENCY"
                    )
                    job["done"] += 1
                break
            try:
                if current != target:
                    with self.lock:
                        self.db.execute(
                            "INSERT INTO uncertain VALUES (?,?,?,?)",
                            (self.site(), p["id"], job["id"], target),
                        )
                        result.update(state="unknown")
                        self._save_write(job)
                        self.db.commit()
                    if "ownership" not in p:
                        self._io(job, "write", p["kind"], p["address"], target, True)
                    elif target == 1:
                        self._io(job, "mode-auto", "coil", p["ownership"], 1, True)
                    else:
                        self._io(job, "mode-command", "holding", p["command"], target, True)
            except ModbusException as exc:
                if exc.code in (1, 2, 3):
                    with self.lock:
                        result.update(state="failed", error=str(exc))
                        job["done"] += 1
                        self.db.execute(
                            "DELETE FROM uncertain WHERE site=? AND point=?",
                            (self.site(), p["id"]),
                        )
                        self._save_write(job)
                        self.db.commit()
                    break
                self._identity(job)
            except (ModbusError, OSError):
                # Write may already have reached the device. Never issue it again.
                with self.lock:
                    result.update(state="unknown")
                self._identity(job)
            with self.lock:
                result.update(state="unknown")
            actual = read_one("readback")
            if "ownership" in p:
                deadline = time.monotonic() + 3
                while actual != target and time.monotonic() < deadline and not self.stop.wait(0.25):
                    actual = read_one("mode-settling")
            with self.lock:
                v = decode(p, actual)
                result.update(
                    state="verified" if actual == target else "failed", value=v
                )
                if actual != target:
                    result["error"] = "READBACK_MISMATCH"
                self._record(p["id"], v, time.time())
                job["done"] += 1
                self.db.execute(
                    "DELETE FROM uncertain WHERE site=? AND point=?",
                    (self.site(), p["id"]),
                )
                self._save_write(job)
                self.db.commit()
            if actual != target:
                break
        return "done" if all(r["state"] == "verified" for r in results) else "partial"

    def _direct_write(self, job, changes):
        offset = 0
        for key, batch in groupby(changes, key=lambda change: change.get("writeGroup")):
            batch = list(batch)
            rows = job["results"][offset : offset + len(batch)]
            offset += len(batch)
            if key is None:
                complete = self._write_job(job, batch, rows) == "done"
            else:
                complete = self.configuration.write_group(
                    job,
                    key,
                    rows,
                    [c["old"] for c in batch],
                    [c["value"] for c in batch],
                )
            if not complete:
                return "partial"
        return "done"

    def _prepare_station(self, job, identity):
        address = self._read(job, "station-prepare", "holding", STATION_ADDRESS, 1)[0]
        serial = self._read(job, "station-prepare", "holding", CONTROLLER_ID, 1)[0]
        with self.lock:
            job["stationSource"] = {"identity": identity, "serial": serial}
            job["results"][0].update(state="read", value=address)
            job["done"] = 1
            self._record(STATION_POINT, address, time.time())
        return "done"

    def _adopt_station(self, job, prepared):
        unit = prepared["unit"]
        old_site = self.site()
        cfg = {**self.cfg, "unit": unit}
        current = self.client
        host, port = cfg["host"], cfg["port"]
        demo = self.sim if cfg["mode"] == "demo" else None
        if demo:
            host, port = "127.0.0.1", demo.port
            demo.change_unit(unit)
        if current and cfg["mode"] == RTU_OVER_TCP:
            current.close()  # A transparent adapter may only accept one TCP client.
        candidate = self._new_client(cfg, host, port)
        adopted = False
        try:
            identity = self._identity(job, client=candidate)
            address = self._io(job, "station-verify", "holding", STATION_ADDRESS, 1, client=candidate)[0]
            serial = self._io(job, "station-verify", "holding", CONTROLLER_ID, 1, client=candidate)[0]
            if address != unit:
                raise ValueError("STATION_ADDRESS_MISMATCH")
            if serial != prepared["serial"] or identity != prepared["identity"]:
                raise ValueError("STATION_DEVICE_MISMATCH")
            with self.lock:
                with self.db:
                    physical_site = self._profile_site(cfg)
                    self.db.execute(
                        "INSERT OR REPLACE INTO app_state VALUES (?,?)",
                        ("site_alias/" + physical_site, old_site),
                    )
                    self.db.execute(
                        "INSERT OR REPLACE INTO settings VALUES (1,?)", (json.dumps(cfg),)
                    )
                    self._record(STATION_POINT, address, time.time())
                self.cfg = cfg
                self.configuration.previews.clear()
                self.client = candidate
                adopted = True
                job["results"][0].update(state="verified", value=address)
                job["done"] = 1
            if current:
                current.close()
        finally:
            if not adopted:
                candidate.close()
                if demo:
                    demo.change_unit(self.cfg["unit"])
        return "done"

    def _restart_controller(self, job, identity):
        serial = self._read(job, "restart-before", "holding", CONTROLLER_ID, 1)[0]
        self._io(job, "restart-arm", "holding", SPECIAL_FUNCTIONS, RESTART_ARM, True)
        row = job["results"][0]
        with self.lock:
            row["state"] = "unknown"
            self._save_write(job)
            self.db.commit()
        acknowledged = True
        try:
            self._io(job, "restart", "holding", SPECIAL_FUNCTIONS, RESTART_COMMAND, True)
        except ModbusException as exc:
            if exc.code in (1, 2, 3):
                with self.lock:
                    row.update(state="failed", error=str(exc))
                raise
            acknowledged = False
        except (OSError, ModbusError):
            acknowledged = False
        self.client.close()
        with self.lock:
            self.connected = False
            self.last_success = None
        # RTU gateways may keep the TCP socket open while the controller reboots.
        # Probe with a fresh connection, and never retransmit the restart command.
        client = self.client
        probe = type(client)(client.host, client.port, client.unit, min(client.timeout, 2))
        deadline = time.monotonic() + 15
        try:
            while time.monotonic() < deadline and not self.stop.wait(0.6):
                try:
                    observed = self._identity(job, False, client=probe)
                    observed_id = self._io(job, "restart-verify", "holding", CONTROLLER_ID, 1, client=probe)[0]
                except (OSError, ModbusError):
                    probe.close()
                    continue
                if observed != identity or observed_id != serial:
                    raise ValueError("STATION_DEVICE_MISMATCH")
                with self.lock:
                    if acknowledged:
                        row["state"] = "verified"
                        job["done"] = 1
                    else:
                        job["error"] = "RESTART_ACK_UNKNOWN"
                return "done" if acknowledged else "partial"
        finally:
            probe.close()
        raise ValueError("RESTART_UNREACHABLE")

    def _run(self, job, changes):
        started = time.monotonic()
        with self.lock:
            if self.stop.is_set():
                return
            job.update(status="running", started=time.time())
        try:
            operation = job["type"]
            if operation != "station-adopt":
                identity = self._identity(job)
                self._reconcile(job)
            if operation == "station-prepare":
                status = self._prepare_station(job, identity)
            elif operation == "station-adopt":
                status = self._adopt_station(job, changes)
                identity = changes["identity"]
            elif operation == "controller-restart":
                status = self._restart_controller(job, identity)
            elif operation == "read":
                status = self._read_job(job)
            elif operation == "parameters-read":
                status = self.configuration.read_parameters(job)
            elif operation == "calendar-read":
                status = self.configuration.read_parameters(job, calendar=changes)
            elif operation == "write":
                status = self._direct_write(job, changes)
            elif operation == "config-backup":
                status = self.configuration.backup(job, identity, changes)
            elif operation == "config-preview":
                status = self.configuration.preview(job, changes, identity)
            else:
                status = self.configuration.restore(job, changes, identity)
            with self.lock:
                firmware = identity["firmware"]
                self.observed_firmware = f"{firmware // 100}.{firmware % 100:02d}"
                self.connected = True
        except Exception as exc:
            with self.lock:
                self.connected = False
                job["error"] = str(exc) or type(exc).__name__
                if self.client:
                    self.client.close()
                status = (
                    "partial"
                    if job["done"]
                    or any(r["state"] == "unknown" for r in job["results"])
                    else "error"
                )
        finally:
            with self.lock:
                for r in job["results"]:
                    if r["state"] == "pending":
                        r.update(state="skipped")
                job["metrics"]["duration"] = round(time.monotonic() - started, 4)
                job.update(status=status, ended=time.time())
                self._save_write(job)
                self.db.commit()

    def job(self, key):
        with self.lock:
            if key in self.jobs:
                return copy.deepcopy(self.jobs[key])
            row = self.db.execute(
                "SELECT payload FROM write_jobs WHERE site=? AND id=?",
                (self.site(), key),
            ).fetchone()
            if row:
                return json.loads(row[0])
            raise KeyError(key)

    def _worker(self):
        while not self.stop.is_set():
            try:
                job, changes = self.q.get(timeout=0.25)
            except queue.Empty:
                with self.lock:
                    if (
                        self.cfg["pollSeconds"]
                        and not self.stop.is_set()
                        and time.monotonic() >= self.next_poll
                        and self.q.empty()
                    ):
                        self.submit("read")
                        self.next_poll = time.monotonic() + self.cfg["pollSeconds"]
                continue
            self._run(job, changes)
            with self.lock:
                self.next_poll = time.monotonic() + self.cfg["pollSeconds"]
            self.q.task_done()

    def _require_idle(self):
        if any(j["status"] in ACTIVE_JOB_STATES for j in self.jobs.values()):
            raise ValueError("JOB_ACTIVE")

    def request_shutdown(self, *, finish_current=False):
        with self.lock:
            if not finish_current:
                self._require_idle()
            self.stop.set()

    def close(self):
        self.stop.set()
        self.worker.join()
        self._close_link()
        self.db.close()

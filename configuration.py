"""Versioned configuration backups with controller-side baselines and verified restore plans."""

import hashlib
import hmac
import json
import operator
import time
import uuid
from datetime import datetime, timezone

from controllers import matches_identity, operating_modes
from modbus import RTU_OVER_TCP, ModbusException, ModbusError
from registers import batches, decode, encode
from schedule_rules import (
    CALENDARS,
    calendar_entry_keys,
    calendar_matches,
    intervals,
    points as schedule_points,
    schedule_write_order,
    valid_words,
    validate_group,
)

FORMAT = "trovis-web.configuration"
CALENDAR_COMMENT_LIMIT = 160


def digest(data):
    payload = json.dumps(
        data, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def point_info(point):
    return {
        k: point[k]
        for k in ("id", "de", "en", "unit", "kind", "writeGroup", "format", "choices")
        if k in point
    }


def invalid_value(point, raw):
    if not point.get("write") or not point.get("liveWrite", True):
        return "READ_ONLY"
    if point.get("manualRestore"):
        return "DEPENDENCY"
    value = decode(point, raw)
    if value is None or "min" not in point or "max" not in point:
        return "INVALID_VALUE"
    try:
        if encode(point, value) != raw:
            return "INVALID_VALUE"
    except (ValueError, TypeError):
        return "INVALID_VALUE"
    if "allowedRaw" in point and raw not in point["allowedRaw"]:
        return "INVALID_VALUE"
    return None


class ConfigurationStore:
    def __init__(self, service, catalog_path):
        self.app = service
        self.catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        self.catalog["points"].extend(schedule_points())
        self.points = {p["id"]: p for p in self.catalog["points"]}
        if not self.points or len(self.points) != len(self.catalog["points"]):
            raise ValueError("Invalid configuration inventory")
        # A file is bound to the field definitions used for its raw values.
        self.fields = {
            p["id"]: [p["kind"], p["address"], str(p["scale"]), p["signed"]]
            for p in self.points.values()
        }
        self.layout = digest(self.fields)
        self.previews = {}
        inactive = {"rk2", "co2", "schedule.hk2", "schedule.mbus"}
        for p in self.points.values():
            if p["group"] in inactive:
                p["write"] = False
            if "choiceList" in p:
                p["allowedRaw"] = [
                    option[0] for option in self.catalog["choices"][p["choiceList"]]
                ]
        self.parameters = {
            p["id"]: p
            for p in (
                *self.points.values(),
                *self.catalog.get("diagnostics", ()),
                *operating_modes(self.app.controller["firmwareRaw"]),
            )
            if p["group"] not in inactive
        }
        for p in self.app.points.values():
            if p["id"] not in self.parameters and not p["write"]:
                self.parameters[p["id"]] = dict(p, group="sensors")
        self.groups = {}
        for p in self.points.values():
            if p.get("writeGroup") and p["write"]:
                self.groups.setdefault(p["writeGroup"], []).append(p)
        for group in self.groups.values():
            group.sort(key=lambda p: p["address"])
            if [p["address"] for p in group] != list(
                range(group[0]["address"], group[0]["address"] + len(group))
            ):
                raise ValueError("Invalid configuration group")
        addresses = {(p["kind"], p["address"]) for p in self.points.values()}
        if len(addresses) != len(self.points):
            raise ValueError("Duplicate configuration address")
        self.app.db.execute("""CREATE TABLE IF NOT EXISTS config_files
            (id TEXT PRIMARY KEY, site TEXT NOT NULL, ts REAL NOT NULL, mode TEXT NOT NULL,
             count INTEGER NOT NULL, missing_count INTEGER NOT NULL, payload TEXT NOT NULL,
             comment TEXT NOT NULL DEFAULT '')""")

    def parameter_info(self, p):
        fields = (
            "id",
            "de",
            "en",
            "group",
            "kind",
            "unit",
            "reference",
            "min",
            "max",
            "step",
            "scale",
            "choices",
            "choiceList",
            "format",
            "writeRestriction",
            "address",
            "action",
        )
        return dict(
            {key: p[key] for key in fields if key in p},
            write=self.app._parameter_writable(p),
        )

    def parameter_view(self, parameters, values):
        points = []
        current = {}
        for p in parameters:
            if p.get("writeGroup") in self.groups or p.get("scheduleKey"):
                continue
            points.append(self.parameter_info(p))
            if p["id"] in values:
                current[p["id"]] = values[p["id"]]
        for key, group in self.groups.items():
            day = group[0]
            points.append(
                dict(
                    id=key,
                    de=day.get("deDay", day["deGroup"]),
                    en=day.get("enDay", day["enGroup"]),
                    group=day["group"],
                    kind=day["group"] if key in CALENDARS else "schedule",
                    reference=f"HR{day['address'] + 1}–HR{group[-1]['address'] + 1}",
                    unit="",
                    write=True,
                )
            )
            readings = [values.get(p["id"]) for p in group]
            if all(row and row["v"] is not None for row in readings):
                words = [int(row["v"]) for row in readings]
                current[key] = dict(v=words, ts=min(row["ts"] for row in readings))
                if key in CALENDARS:
                    current[key]["comments"] = self.calendar_comments(key, words)
        return dict(
            parameterPoints=points,
            parameterValues=current,
            parameterChoices=self.catalog.get("choices", {}),
        )

    def _calendar_comment_key(self, key):
        return f"calendar_comments/{key}/{self.app.site()}"

    def calendar_comments(self, key, words):
        row = self.app.db.execute(
            "SELECT value FROM app_state WHERE key=?", (self._calendar_comment_key(key),)
        ).fetchone()
        saved = json.loads(row[0]) if row else {}
        return [saved.get(entry, "") for entry in calendar_entry_keys(key, words)]

    @staticmethod
    def _validate_calendar_comments(key, words, comments):
        entries = list(calendar_entry_keys(key, words))
        if (
            not isinstance(comments, list)
            or len(comments) != len(entries)
            or any(not isinstance(text, str) or len(text) > CALENDAR_COMMENT_LIMIT for text in comments)
        ):
            raise ValueError("INVALID_CALENDAR_COMMENT")
        return [text.strip() for text in comments]

    def _store_verified_calendar_comments(self, job, key):
        edit = job.get("calendarEdits", {}).get(key)
        if not edit:
            return
        rows = [r for r in job["results"] if r.get("writeGroup") == key]
        if len(rows) != len(self.groups[key]) or any(r["state"] != "verified" for r in rows):
            return
        entries = calendar_entry_keys(key, edit["words"])
        comments = {entry: text for entry, text in zip(entries, edit["comments"]) if text}
        storage_key = self._calendar_comment_key(key)
        if comments:
            self.app.db.execute(
                "INSERT OR REPLACE INTO app_state(key,value) VALUES (?,?)",
                (storage_key, json.dumps(comments, ensure_ascii=False)),
            )
        else:
            self.app.db.execute("DELETE FROM app_state WHERE key=?", (storage_key,))

    def expand_direct_changes(self, changes):
        expanded = []
        calendar_edits = {}
        for change in changes:
            if not isinstance(change, dict) or not isinstance(change.get("id"), str):
                raise ValueError("INVALID_CHANGE")
            key, old, desired = change["id"], change.get("old"), change.get("value")
            if key not in self.groups:
                expanded.append(dict(id=key, old=old, value=desired))
                continue
            size = len(self.groups[key])
            if not valid_words(old, size) or not valid_words(desired, size) or (
                (key not in CALENDARS or desired != old) and not validate_group(key, desired)
            ):
                raise ValueError("INVALID_CALENDAR" if key in CALENDARS else "INVALID_SCHEDULE")
            if key in CALENDARS and ("comments" in change or "oldComments" in change):
                calendar_edits[key] = {
                    "words": desired,
                    "comments": self._validate_calendar_comments(key, desired, change.get("comments")),
                    "oldComments": self._validate_calendar_comments(key, old, change.get("oldComments")),
                }
            for p, baseline, target in zip(self.groups[key], old, desired):
                expanded.append(
                    dict(id=p["id"], old=baseline, value=target, writeGroup=key)
                )
        return expanded, calendar_edits

    def index(self):
        rows = self.app.db.execute(
            """SELECT id,ts,mode,count,missing_count,comment FROM config_files
                                    WHERE site=? ORDER BY ts DESC""",
            (self.app.site(),),
        )
        return [
            dict(id=key, ts=ts, mode=m, count=c, missingCount=n, complete=(n == 0), comment=comment)
            for key, ts, m, c, n, comment in rows
        ]

    def file(self, key):
        row = self.app.db.execute(
            "SELECT payload FROM config_files WHERE site=? AND id=?",
            (self.app.site(), key),
        ).fetchone()
        if not row:
            raise KeyError(key)
        return json.loads(row[0])

    def _read_fields(self, job, points):
        # Exclude live telemetry. The device sees only documented addresses.
        values, missing, read_at = {}, {}, {}
        began = utc()

        def read_block(block):
            try:
                words = self.app._read_point_block(job, "configuration-read", block)
            except ModbusException as exc:
                if len(block) > 1 and exc.code in (2, 3):
                    half = len(block) // 2
                    read_block(block[:half])
                    read_block(block[half:])
                    return
                for field in block:
                    missing[field["id"]] = str(exc)
            else:
                stamp = time.time()
                for field, raw in zip(block, words):
                    values[field["id"]] = raw
                    read_at[field["id"]] = stamp
            with self.app.lock:
                job["captureDone"] = len(values) + len(missing)
                if job["type"] != "config-restore":
                    job["done"] = job["captureDone"]

        for block in batches(points):
            read_block(block)
        return values, missing, began, read_at

    def read_parameters(self, job, *, calendar=None):
        entries = [self.parameters[r["id"]] for r in job["results"]]
        values, missing, _, read_at = self._read_fields(job, entries)
        failed_at = time.time()
        with self.app.lock, self.app.db:
            for result in job["results"]:
                key = result["id"]
                value = (
                    decode(self.parameters[key], values[key]) if key in values else None
                )
                self.app._record(key, value, read_at.get(key, failed_at))
                if key in missing:
                    result.update(state="failed", error=missing[key])
                else:
                    result.update(state="read", value=value)
            if calendar and not missing:
                words = [values[p["id"]] for p in entries]
                job["calendar"] = dict(words=words, comments=self.calendar_comments(calendar, words))
        return "done" if not missing else "partial" if values else "error"

    def _document(self, identity, values, missing, began, dashboard):
        body = dict(
            format=FORMAT,
            version=1,
            model=self.app.controller["model"],
            identity=identity,
            sourceMode=self.app.cfg["mode"],
            catalog=self.layout,
            scope="direct-registers",
            readStartedAt=began,
            capturedAt=utc(),
            values=values,
            missing=missing,
            fields=self.fields,
            missingFields={pid: point_info(self.points[pid]) for pid in missing},
            dashboard=dashboard,
        )
        return dict(body, sha256=digest(body))

    def _store_file(self, key, document):
        with self.app.lock:
            self.app.db.execute(
                """INSERT INTO config_files (id,site,ts,mode,count,missing_count,payload)
                   VALUES (?,?,?,?,?,?,?)""",
                (
                    key,
                    self.app.site(),
                    time.time(),
                    self.app.cfg["mode"],
                    len(document["values"]),
                    len(document["missing"]),
                    json.dumps(document, ensure_ascii=False),
                ),
            )
            self.app.db.commit()

    def _matches_field_encoding(self, key, encoding):
        current = self.fields[key]
        # Earlier 5573-1 backups recorded an incorrect scale for HR40118.
        # The Modbus word itself uses the same encoding and is kept as stored.
        return encoding == current or (
            key == "outdoor.adjustment-delay"
            and current == ["holding", 117, "0.1", False]
            and encoding == ["holding", 117, "1", False]
        )

    def validate(self, doc):
        if (
            not isinstance(doc, dict)
            or doc.get("format") != FORMAT
            or type(doc.get("version")) is not int
            or doc["version"] != 1
        ):
            raise ValueError("CONFIG_FILE_FORMAT")
        identity = doc.get("identity")
        if doc.get("model") != self.app.controller["model"] or not matches_identity(
            self.app.document, identity
        ):
            raise ValueError("CONFIG_FILE_PROFILE")
        if doc.get("sourceMode") not in ("demo", "proxy", RTU_OVER_TCP) or (
            self.app.cfg["mode"] != "demo" and doc["sourceMode"] == "demo"
        ):
            raise ValueError("CONFIG_FILE_SOURCE")
        checksum = doc.get("sha256")
        if (
            not isinstance(checksum, str)
            or len(checksum) != 64
            or not checksum.isascii()
            or not hmac.compare_digest(
                checksum, digest({k: v for k, v in doc.items() if k != "sha256"})
            )
        ):
            raise ValueError("CONFIG_FILE_INTEGRITY")
        fields = doc.get("fields")
        # A later catalog can add fields while still accepting an older backup
        # of matching definitions. The local definitions always drive device I/O.
        if (
            doc.get("scope") != "direct-registers"
            or not isinstance(fields, dict)
            or not fields
            or not set(fields) <= set(self.fields)
            or digest(fields) != doc.get("catalog")
            or any(not self._matches_field_encoding(key, encoding) for key, encoding in fields.items())
        ):
            raise ValueError("CONFIG_CATALOG_MISMATCH")
        raw, missing = doc.get("values"), doc.get("missing")
        if (
            not isinstance(raw, dict)
            or not raw
            or not isinstance(missing, dict)
            or set(raw) & set(missing)
            or (set(raw) | set(missing)) != set(fields)
        ):
            raise ValueError("CONFIG_FILE_INCOMPLETE")
        for key, value in raw.items():
            limit = 1 if self.points[key]["kind"] == "coil" else 65535
            if type(value) is not int or not 0 <= value <= limit:
                raise ValueError("CONFIG_FILE_VALUE")
        dashboard = self.app.validate_dashboard(doc["dashboard"]) if "dashboard" in doc else None
        return raw, dashboard

    def backup(self, job, identity, dashboard):
        values, missing, began, _ = self._read_fields(job, self.points.values())
        self._store_file(job["id"], self._document(identity, values, missing, began, dashboard))
        with self.app.lock:
            job.update(
                backupAvailable=True, available=len(values), missingCount=len(missing)
            )
        return "partial" if missing else "done"

    def preview(self, job, payload, identity):
        native = payload.get("native")
        if payload["firmware"] != identity["firmware"]:
            raise ValueError("NATIVE_PROFILE_MISMATCH" if native is not None else "CONFIG_FILE_PROFILE")
        dashboard = payload.get("dashboard")
        if native is None:
            target = payload["values"]
            source = payload["sourceMode"]
        else:
            target = native["values"]
            source = "native"
        current, missing, _, _ = self._read_fields(job, self.points.values())
        invalid_groups = set()
        for key, group in self.groups.items():
            ids = [p["id"] for p in group]
            if any(pid in target for pid in ids) and (
                not all(pid in target and pid in current for pid in ids)
                or not validate_group(key, [target[pid] for pid in ids])
            ):
                invalid_groups.add(key)
        differences, blocked = [], []
        unchanged = 0
        for pid, desired in target.items():
            p = self.points[pid]
            old = current.get(pid)
            if old == desired:
                unchanged += 1
                continue
            reason = "UNAVAILABLE" if pid in missing else invalid_value(p, desired)
            if p.get("writeGroup") in invalid_groups:
                reason = "DEPENDENCY"
            item = dict(
                point_info(p),
                old=None if old is None else decode(p, old),
                value=decode(p, desired),
            )
            if old is not None and item["old"] is None:
                reason = "UNAVAILABLE"
            if not reason and not self._in_current_limits(p, item["value"], current):
                reason = "DEPENDENCY"
            if reason:
                blocked.append(dict(item, reason=reason))
            else:
                differences.append(item)
        if native is None:
            for pid in sorted(set(self.points) - set(target)):
                p = self.points[pid]
                blocked.append(
                    dict(
                        point_info(p),
                        old=decode(p, current[pid]) if pid in current else None,
                        value=None,
                        reason="UNAVAILABLE",
                    )
                )
        # Keep the exported and current raw data on the server. Apply never accepts
        # register addresses, arbitrary Modbus requests or client-supplied baselines.
        schedules = []
        changed_groups = {change.get("writeGroup") for change in differences}
        for key in sorted(changed_groups - {None} - CALENDARS.keys()):
            group = self.groups[key]
            schedules.append(
                dict(
                    id=key,
                    de=group[0]["deGroup"],
                    en=group[0]["enGroup"],
                    old=list(intervals([current[p["id"]] for p in group])),
                    value=list(intervals([target[p["id"]] for p in group])),
                )
            )
        result = dict(
            changes=differences,
            blocked=blocked,
            unchanged=unchanged,
            sourceMode=source,
            schedules=schedules,
            nativeOmitted=native["omittedCount"] if native else 0,
            coverage=self.catalog["coverage"].get("de", ""),
            coverageEn=self.catalog["coverage"].get("en", ""),
            canRestore=bool(differences),
        )
        with self.app.lock:
            display_baseline = self.app.dashboard() if dashboard is not None else None
            dashboard_changed = dashboard != display_baseline
            if dashboard is not None:
                result["dashboard"] = dict(
                    readings=len(dashboard["devicePoints"]),
                    topReadings=len(dashboard["topDevicePoints"]),
                    styles=len(dashboard["seriesStyles"]),
                    changed=dashboard_changed,
                )
                result["canRestore"] = result["canRestore"] or dashboard_changed
            self.previews[job["id"]] = dict(
                site=self.app.site(),
                created=time.monotonic(),
                result=result,
                baseline=current,
                firmware=identity["firmware"],
                target=target,
                dashboard=dashboard if dashboard_changed else None,
                displayBaseline=display_baseline,
                claimed=None,
            )
            self.prune()
            job["changeCount"] = len(differences)
            job["blockedCount"] = len(blocked)
        return "done"

    def _in_current_limits(self, point, value, raw):
        comparison = (
            (operator.gt, operator.lt)
            if point.get("strictRange")
            else (operator.ge, operator.le)
        )
        for compare, pid in zip(comparison, point.get("rangeFrom", ())):
            if pid is None:
                continue
            bound = decode(self.points[pid], raw[pid]) if pid in raw else None
            if bound is None or not compare(value, bound):
                return False
        if point.get("requiresOn") and value and raw.get(point["requiresOn"]) != 1:
            return False
        if "maxWhenSet" in point:
            pid, maximum = point["maxWhenSet"]
            if value > maximum and raw.get(pid) != 0:
                return False
        return True

    def check_live_limits(self, job, point, value):
        linked = [pid for pid in point.get("rangeFrom", ()) if pid is not None]
        if point.get("requiresOn") and value:
            linked.append(point["requiresOn"])
        if "maxWhenSet" in point:
            switch, maximum = point["maxWhenSet"]
            if value > maximum:
                linked.append(switch)
        raw = {}
        for pid in linked:
            bound = self.points[pid]
            raw[pid] = self.app._read(
                job, "parameter-limit", bound["kind"], bound["address"], 1
            )[0]
        return self._in_current_limits(point, value, raw)

    def prune(self):
        now = time.monotonic()
        for key, entry in list(self.previews.items()):
            if now - entry["created"] > 1200 or len(self.previews) > 24:
                del self.previews[key]

    def get_preview(self, key):
        self.prune()
        entry = self.previews.get(key) if isinstance(key, str) else None
        if not entry or entry["site"] != self.app.site():
            raise ValueError("CONFIG_PREVIEW_EXPIRED")
        return entry

    def restore(self, job, plan, identity):
        if plan["firmware"] != identity["firmware"]:
            raise ValueError("CONFIG_PREVIEW_STALE")
        changes_to_apply = plan["result"]["changes"]
        self._phase(job, "configVerifyBaseline")
        current, missing, began, _ = self._read_fields(job, self.points.values())
        if changes_to_apply and current != plan["baseline"]:
            raise ValueError("CONFIG_PREVIEW_STALE")
        rollback = uuid.uuid4().hex
        with self.app.lock:
            dashboard = self.app.dashboard()
            if plan["dashboard"] is not None and dashboard != plan["displayBaseline"]:
                job["error"] = "CONFIG_DASHBOARD_CHANGED"
                return "error"
            self._store_file(rollback, self._document(identity, current, missing, began, dashboard))
            job["beforeBackupId"] = rollback
            self.app._save_write(job)
            self.app.db.commit()
        if not changes_to_apply:
            return self._finish_restore(job, plan)
        self._phase(job, "configWriting")
        by_id = {r["id"]: r for r in job["results"]}
        pending = {}
        for change in changes_to_apply:
            group = self.points[change["id"]].get("writeGroup")
            pending.setdefault(group or change["id"], []).append(change)
        for key, changes in pending.items():
            rows = [by_id[c["id"]] for c in changes]
            if key in self.groups:
                ids = [p["id"] for p in self.groups[key]]
                complete = self.write_group(
                    job,
                    key,
                    rows,
                    [plan["baseline"][pid] for pid in ids],
                    [plan["target"][pid] for pid in ids],
                )
            else:
                complete = self.app._write_job(job, changes, rows) == "done"
            if not complete:
                return "partial"
        # A change in one function block can affect another already checked setting.
        self._phase(job, "configVerifyAfter")
        final, _, _, _ = self._read_fields(job, self.points.values())
        excluded = {b["id"] for b in plan["result"]["blocked"]}
        for key in CALENDARS.keys() & pending.keys():
            ids = [point["id"] for point in self.groups[key]]
            if all(pid in final for pid in ids) and calendar_matches(
                key, [final[pid] for pid in ids], [plan["target"][pid] for pid in ids]
            ):
                excluded.update(ids)
        mismatches = [
            key
            for key, raw in plan["target"].items()
            if key not in excluded and final.get(key) != raw
        ]
        if mismatches:
            with self.app.lock:
                job["error"] = "CONFIG_POSTCHECK_DIFFERENCE"
                for key in mismatches:
                    job["log"].append(
                        dict(
                            ts=time.time(),
                            phase="configuration-final-read",
                            point=key,
                            error="READBACK_MISMATCH",
                        )
                    )
            return "partial"
        return self._finish_restore(job, plan)

    def _finish_restore(self, job, plan):
        if plan["dashboard"] is not None:
            with self.app.lock, self.app.db:
                if self.app.dashboard() != plan["displayBaseline"]:
                    job["error"] = "CONFIG_DASHBOARD_CHANGED"
                    return "partial" if job["done"] else "error"
                self.app.store_dashboard(plan["dashboard"])
                job["dashboardRestored"] = True
                self.app._save_write(job)
        return "done"

    def _phase(self, job, phase):
        with self.app.lock:
            job.update(phase=phase, captureDone=0, captureTotal=len(self.points))

    def _group_write_request(self, job, addr, value, phase="group-write"):
        app = self.app
        try:
            app._io(job, phase, "holding", addr, value, True)
        except ModbusException as exc:
            if exc.code not in (1, 2, 3):
                app._identity(job)
            return exc
        except (ModbusError, OSError) as exc:
            app._identity(job)
            return exc
        return None

    def _write_schedule_registers(self, job, addr, current, desired, order):
        app = self.app
        expected = current.copy()
        for index in order:
            expected[index] = desired[index]
            error = self._group_write_request(
                job, addr + index, desired[index], "group-write-single"
            )
            actual = app._read(job, "group-readback", "holding", addr, len(expected))
            if actual != expected or (
                isinstance(error, ModbusException) and error.code in (1, 2, 3)
            ):
                return actual, error
        return expected, None

    def write_group(self, job, key, rows, old, desired):
        app = self.app
        group = self.groups[key]
        ids = [p["id"] for p in group]
        addr = group[0]["address"]
        current = app._read(job, "group-preflight", "holding", addr, len(group))
        edit = job.get("calendarEdits", {}).get(key)
        with app.lock, app.db:
            comments_changed = edit and edit["oldComments"] != self.calendar_comments(key, current)
            if current != old or comments_changed or (
                current != desired and not validate_group(key, desired)
            ):
                for row in rows:
                    row.update(state="conflict", value=current[ids.index(row["id"])])
                    if key in CALENDARS:
                        row["error"] = "CALENDAR_CHANGED"
                for pid, raw in zip(ids, current):
                    app._record(pid, raw, time.time())
                job["done"] += len(rows)
                return False
            if current == desired:
                for row in rows:
                    row.update(state="verified", value=current[ids.index(row["id"])])
                self._store_verified_calendar_comments(job, key)
                job["done"] += len(rows)
                app._save_write(job)
                return True
        with app.lock:
            for row in rows:
                pid = row["id"]
                app.db.execute(
                    "INSERT INTO uncertain VALUES (?,?,?,?)",
                    (app.site(), pid, job["id"], desired[ids.index(pid)]),
                )
                row["state"] = "unknown"
            app._save_write(job)
            app.db.commit()
        schedule = key not in CALENDARS
        changed = [index for index, value in enumerate(desired) if value != current[index]]
        if schedule and len(changed) == 1:
            index = changed[0]
            error = self._group_write_request(job, addr + index, desired[index])
        else:
            error = self._group_write_request(job, addr, desired)
        final = app._read(job, "group-readback", "holding", addr, len(group))
        # A controller may reject FC16 or fail to answer it. Only use FC06 after
        # reading back the complete, unchanged day, and only along a valid sequence.
        if (
            schedule and len(changed) > 1
            and isinstance(error, ModbusException)
            and error.function == 16 and error.code in (1, 11)
            and final == current
        ):
            order = schedule_write_order(key, current, desired)
            if order:
                final, error = self._write_schedule_registers(job, addr, current, desired, order)
        rejected = isinstance(error, ModbusException) and error.code in (1, 2, 3)
        ok = not rejected and (
            final == desired or (key in CALENDARS and calendar_matches(key, final, desired))
        )
        with app.lock:
            stamp = time.time()
            for pid, raw in zip(ids, final):
                app._record(pid, raw, stamp)
            for row in rows:
                pid = row["id"]
                index = ids.index(pid)
                verified = ok or (schedule and final[index] == desired[index])
                row.update(state="verified" if verified else "failed", value=final[index])
                if not verified:
                    row["error"] = str(error) if error else "READBACK_MISMATCH"
                app.db.execute(
                    "DELETE FROM uncertain WHERE site=? AND point=?", (app.site(), pid)
                )
            if ok:
                self._store_verified_calendar_comments(job, key)
            job["done"] += len(rows)
            app._save_write(job)
            app.db.commit()
        return ok

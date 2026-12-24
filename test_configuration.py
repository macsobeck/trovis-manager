"""Exercise backup and restore through the application's normal HTTP endpoints."""

import http.client
import io
import json
import tempfile
import threading
import unittest
import zipfile
from xml.etree import ElementTree as ET

from app import Handler, HttpServer
from configuration import digest
from service import DEFAULT, Service


def original(firmware="311"):
    controller = ET.Element("Trovis_View_File")
    header = ET.SubElement(controller, "Header")
    legacy = firmware == "214"
    ET.SubElement(header, "Database").text = "5573" if legacy else "5573_1"
    ET.SubElement(header, "Version").text = "210" if legacy else firmware
    data = ET.SubElement(controller, "Data")
    ET.SubElement(data, "ConsistentDataset").text = "True"
    fields = [
        (6 if legacy else 5, "21"),
        (1130, "19.5"),
        (1801, "000080FFFFFFFFFFFFFFFF03"),
        (9999, "00ff"),
        (2350, "2"),
    ]
    if legacy:
        fields.append((2, firmware))
    for key, value in fields:
        param = ET.SubElement(controller, "Parameter")
        ET.SubElement(param, "Item").text = str(key)
        ET.SubElement(param, "Value").text = value
        ET.SubElement(param, "StateEx").text = "device"
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("compressedData", ET.tostring(controller, encoding="utf-8"))
    return stream.getvalue()


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = Service(self.tmp.name)
        self.app.configure(dict(DEFAULT, pollSeconds=0, timeout=0.25))
        self.server = HttpServer(("127.0.0.1", 0), Handler)
        self.server.application = self.app
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.025},
            daemon=True,
        )
        self.thread.start()
        self.profile = {
            key: self.app.cfg[key] for key in ("mode", "host", "port", "unit")
        }
        self.initial_read = self.job("/api/config/backup", {})
        self.assertEqual(self.initial_read["status"], "done")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.app.close()
        self.tmp.cleanup()

    def request(self, path, payload=None):
        conn = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_port, timeout=4
        )
        try:
            is_json = isinstance(payload, dict)
            body = json.dumps(payload).encode() if is_json else payload
            conn.request(
                "GET" if body is None else "POST",
                path,
                body,
                {
                    "Content-Type": "application/json"
                    if is_json
                    else "application/octet-stream"
                },
            )
            res = conn.getresponse()
            return res.status, res.getheader("Content-Disposition"), res.read()
        finally:
            conn.close()

    def api(self, path, payload=None, code=200):
        status, _, body = self.request(path, payload)
        self.assertEqual(status, code, body)
        return json.loads(body)

    def job(self, path, payload):
        key = self.api(path, payload, 202)["id"]
        self.app.q.join()
        return self.api("/api/jobs/" + key)

    def file(self, key=None):
        status, filename, body = self.request(
            "/api/config/files/" + (key or self.initial_read["id"])
        )
        self.assertEqual(status, 200)
        self.assertIn(".trovis-config.json", filename)
        return json.loads(body)

    def raw(self, key):
        p = self.app.configuration.points[key]
        return self.app.sim._data[p["kind"]][p["address"]]

    def set_raw(self, key, value):
        p = self.app.configuration.points[key]
        self.app.sim._data[p["kind"]][p["address"]] = value

    def preview(self, **payload):
        job = self.job(
            "/api/config/preview", dict(expectedProfile=self.profile, **payload)
        )
        self.assertEqual(job["status"], "done", job)
        return job["id"], self.api("/api/config/previews/" + job["id"])

    def restore(self, key, **options):
        return dict(
            previewId=key,
            requestId="restore-" + key,
            expectedProfile=self.profile,
            **options,
        )

    def test_legacy_config_archive_backup_and_restore(self):
        modern = self.file()
        self.api("/api/profile", dict(DEFAULT, controller="5573-214", pollSeconds=0))
        self.profile["controller"] = "5573-214"
        legacy = self.job("/api/config/backup", {})
        backup = self.file(legacy["id"])
        self.assertEqual(len(backup["values"]), 467)
        self.assertEqual(backup["identity"]["firmware"], 214)
        self.assertEqual(backup["model"], "5573")

        site = self.api("/api/native-config")["site"]
        content = original("214")
        archived = self.api("/api/native-config?site=" + site, content, 201)
        self.assertEqual(archived["metadata"]["firmware"], "214")
        self.assertTrue(archived["metadata"]["matchesProfile"])
        original_url = "/api/native-config/" + archived["id"] + "/file?site=" + site
        self.assertEqual(self.request(original_url)[2], content)
        _, preview = self.preview(nativeId=archived["id"])
        self.assertTrue(
            any(change["id"] == "rk1.room.day" for change in preview["changes"])
        )

        wrong_profile = self.api(
            "/api/config/preview", dict(file=modern, expectedProfile=self.profile), 400
        )
        self.assertEqual(wrong_profile["error"], "CONFIG_FILE_PROFILE")
        self.set_raw("rk1.room.day", 215)
        key, preview = self.preview(file=backup)
        self.assertEqual(
            [change["id"] for change in preview["changes"]], ["rk1.room.day"]
        )
        self.assertEqual(
            self.job("/api/config/restore", self.restore(key))["status"], "done"
        )
        self.assertEqual(self.raw("rk1.room.day"), backup["values"]["rk1.room.day"])

    def test_backup_uses_detected_firmware(self):
        for firmware in (308, 309, 310, 312):
            with self.subTest(firmware=firmware):
                self.app.sim._data["holding"][2] = firmware
                job = self.job("/api/config/backup", {})
                self.assertEqual(job["status"], "done", job)
                backup = self.file(job["id"])
                self.assertEqual(backup["identity"]["firmware"], firmware)
                self.assertEqual(len(backup["values"]), 519)
                self.set_raw("rk1.room.day", 215)
                key, preview = self.preview(file=backup)
                self.assertTrue(preview["canRestore"])

                self.app.sim._data["holding"][2] = 311
                job = self.job("/api/config/restore", self.restore(key))
                self.assertEqual(job["error"], "CONFIG_PREVIEW_STALE")
                self.assertEqual(self.raw("rk1.room.day"), 215)
                job = self.job(
                    "/api/config/preview", dict(expectedProfile=self.profile, file=backup)
                )
                self.assertEqual(job["error"], "CONFIG_FILE_PROFILE")

                self.app.sim._data["holding"][2] = firmware
                key, _ = self.preview(file=backup)
                job = self.job("/api/config/restore", self.restore(key))
                self.assertEqual(job["status"], "done", job)
                self.assertEqual(self.raw("rk1.room.day"), backup["values"]["rk1.room.day"])

    def test_reset_confirmation_scopes_and_restart(self):
        self.app.initialize_demo_history()
        self.job("/api/read", {})
        snapshot = self.api("/api/snapshots", {"name": "Before reset"}, 201)["id"]
        native = self.api("/api/native-config")
        self.api("/api/native-config?site=" + native["site"], original(), 201)
        self.assertEqual(
            self.api("/api/data/reset", {"scope": "all"}, 400)["error"],
            "DATA_RESET_CONFIRMATION",
        )
        self.assertTrue(self.api("/api/history?hours=24")["samples"])
        style = self.curve_style("sensor.vf1", {"pattern": "dotted"})

        marker = self.api("/api/data/reset", {"scope": "history", "confirmed": True})
        state = self.api("/api/state")
        self.assertEqual(state["dataReset"], marker)
        self.assertEqual(state["values"], {})
        self.assertEqual(state["seriesStyles"]["sensor.vf1"], style)
        self.assertTrue(self.file()["values"])
        self.assertTrue(self.api("/api/native-config")["files"])
        self.assertEqual(self.api("/api/snapshots/" + snapshot)["name"], "Before reset")
        self.assertEqual(state["profile"]["pollSeconds"], 0)
        self.assertEqual(self.api("/api/history?hours=24")["samples"], [])

        marker = self.api("/api/data/reset", {"scope": "all", "confirmed": True})
        state = self.api("/api/state")
        self.assertEqual(state["dataReset"], marker)
        self.assertEqual(state["profile"], DEFAULT)
        self.assertEqual(state["configBackups"], [])
        self.assertEqual(state["snapshots"], [])
        self.assertNotEqual(state["seriesStyles"]["sensor.vf1"], style)
        self.assertEqual(self.api("/api/native-config")["files"], [])
        self.app.close()
        self.server.application = self.app = Service(self.tmp.name)
        self.app.initialize_demo_history()
        self.assertEqual(self.api("/api/state")["dataReset"], marker)
        self.assertEqual(self.api("/api/history?hours=24")["samples"], [])

    def curve_style(self, point, style):
        return self.api("/api/curve-style", {
            "point": point, "style": style, "expectedProfile": self.profile,
        })["style"]

    def test_dashboard_backup_restores_selection_and_styles_without_device_writes(self):
        flow = "sensor.vf1"
        pump = "heating.up1"
        selected = [pump, "system.alarm", flow]
        top = ["system.alarm", flow, pump]
        payload = {"points": selected, "topDevicePoints": top, "expectedProfile": self.profile}
        self.api("/api/device-values", payload)
        for invalid in ([flow, flow, pump], [flow, pump], [flow, pump, "sensor.af1"]):
            self.api("/api/device-values", {**payload, "topDevicePoints": invalid}, 400)
        self.assertEqual(self.api("/api/state")["topDevicePoints"], top)
        self.curve_style(flow, {"color": "#A055B5"})
        style = self.curve_style(flow, {"pattern": "dash-dot"})
        self.assertEqual(style, {"color": "#a055b5", "pattern": "dash-dot"})
        backup = self.job("/api/config/backup", {"expectedProfile": self.profile})
        doc = self.file(backup["id"])
        self.assertEqual(doc["dashboard"]["devicePoints"], selected)
        self.assertEqual(doc["dashboard"]["topDevicePoints"], top)
        legacy = {key: value for key, value in doc["dashboard"].items() if key != "topDevicePoints"}
        self.assertEqual(self.app.validate_dashboard(legacy)["topDevicePoints"], [flow, pump, "system.alarm"])
        styles = doc["dashboard"]["seriesStyles"]
        self.assertEqual(styles, {flow: style, pump: {"color": "#217365", "pattern": "solid"}})

        self.api("/api/device-values", {"points": [], "expectedProfile": self.profile})
        other = self.curve_style(flow, {"color": "#102030", "pattern": "dashed"})
        self.set_raw("communication.station", 246)
        key, preview = self.preview(file=doc)
        self.assertEqual(preview["changes"], [])
        self.assertTrue(preview["blocked"])
        self.assertEqual(preview["dashboard"], {"readings": 3, "topReadings": 3, "styles": 2, "changed": True})
        self.assertTrue(preview["canRestore"])

        job = self.job("/api/config/restore", self.restore(key))
        self.assertEqual(job["status"], "done", job)
        self.assertTrue(job["dashboardRestored"])
        self.assertEqual(self.app.sim.writes, 0)
        self.assertEqual(self.raw("communication.station"), 246)
        self.assertEqual(self.file(job["beforeBackupId"])["dashboard"], {
            "devicePoints": [], "topDevicePoints": [], "seriesStyles": {flow: other},
        })

        self.app.close()
        self.server.application = self.app = Service(self.tmp.name)
        state = self.api("/api/state")
        self.assertEqual([point["id"] for point in state["devicePoints"]], selected)
        self.assertEqual(state["seriesStyles"], styles)
        self.assertEqual(state["topDevicePoints"], top)

    def test_dashboard_is_integrity_checked_and_changes_after_preview_are_preserved(self):
        flow = "sensor.vf1"
        doc = self.file()
        original = doc["dashboard"]["seriesStyles"][flow]
        doc["dashboard"]["seriesStyles"][flow] = {"color": "#514271", "pattern": "invalid"}
        payload = {"file": doc, "expectedProfile": self.profile}
        self.assertEqual(self.api("/api/config/preview", payload, 400)["error"], "CONFIG_FILE_INTEGRITY")
        doc["sha256"] = digest({key: value for key, value in doc.items() if key != "sha256"})
        self.assertEqual(self.api("/api/config/preview", payload, 400)["error"], "CONFIG_DASHBOARD_INVALID")

        doc["dashboard"]["seriesStyles"][flow] = original
        doc["sha256"] = digest({key: value for key, value in doc.items() if key != "sha256"})
        self.set_raw("rk1.room.day", 210)
        self.curve_style(flow, {"pattern": "dashed"})
        key, preview = self.preview(file=doc)
        self.assertTrue(preview["dashboard"]["changed"])
        self.assertTrue(preview["changes"])
        latest = self.curve_style(flow, {"color": "#112233"})
        job = self.job("/api/config/restore", self.restore(key))
        self.assertEqual(job["error"], "CONFIG_DASHBOARD_CHANGED")
        self.assertEqual(self.app.sim.writes, 0)
        state = self.api("/api/state")
        self.assertEqual(state["seriesStyles"][flow], latest)
        self.assertTrue(state["connected"])

    def test_roundtrip_scalars_and_day_with_lost_confirmation(self):
        doc = self.file()
        changed_style = self.curve_style("sensor.vf1", {"pattern": "dotted"})
        self.assertEqual(len(doc["values"]), 519)
        self.assertEqual(doc["missing"], {})
        pc = "rk1.room.day"
        hour = "week.hk1.mon.1"
        self.set_raw(pc, 210)
        self.set_raw(hour, 0xF000)
        self.set_raw("week.hk1.mon.2", 0x000F)
        key, result = self.preview(file=doc)
        self.assertEqual(result["schedules"][0]["old"], [[420, 540]])
        self.assertEqual(result["schedules"][0]["value"], [])
        self.assertEqual(len(result["changes"]), 3)
        # A lost acknowledgement on the six-word FC16 must not replay the write.
        original_write = self.app.client.write_words

        def drop_confirmation(*args):
            self.app.sim.fault_next("lost_write_ack")
            return original_write(*args)

        from unittest.mock import patch

        request = self.restore(key)
        with patch.object(
            self.app.client, "write_words", side_effect=drop_confirmation
        ):
            job = self.job("/api/config/restore", request)
        self.assertEqual(job["status"], "done", job)
        self.assertEqual(self.api("/api/config/restore", request, 202)["id"], job["id"])
        self.assertEqual(self.app.sim.writes, 2)
        self.assertEqual(self.raw(pc), doc["values"][pc])
        self.assertEqual(self.raw(hour), doc["values"][hour])
        rollback = self.file(job["beforeBackupId"])
        self.assertEqual(rollback["values"][pc], 210)
        self.assertEqual(rollback["dashboard"]["seriesStyles"]["sensor.vf1"], changed_style)
        self.assertEqual(self.api("/api/state")["seriesStyles"], doc["dashboard"]["seriesStyles"])

    def test_conflict_after_preview_and_checksum_mismatch(self):
        doc = self.file()
        p = "rk1.room.day"
        self.set_raw(p, 210)
        key, plan = self.preview(file=doc)
        self.assertEqual(len(plan["changes"]), 1)
        self.set_raw(p, 220)
        result = self.job("/api/config/restore", self.restore(key))
        self.assertEqual(result["error"], "CONFIG_PREVIEW_STALE")
        self.assertEqual(self.app.sim.writes, 0)
        doc["values"][p] = 205
        result = self.api(
            "/api/config/preview", dict(file=doc, expectedProfile=self.profile), 400
        )
        self.assertEqual(result["error"], "CONFIG_FILE_INTEGRITY")

    def test_older_catalogue_file_and_blocked_changes(self):
        doc = self.file()
        del doc["dashboard"]
        style = self.curve_style("sensor.vf1", {"color": "#8048a0"})
        p = "rk1.room.day"
        ro = "communication.station"
        doc["fields"] = {key: doc["fields"][key] for key in (p, ro)}
        doc["values"] = {p: 195, ro: 200}
        doc["catalog"] = digest(doc["fields"])
        del doc["sha256"]
        doc["sha256"] = digest(doc)
        key, plan = self.preview(file=doc)
        self.assertEqual([x["id"] for x in plan["changes"]], [p])
        self.assertTrue(
            any(x["id"] == ro and x["reason"] == "READ_ONLY" for x in plan["blocked"])
        )
        self.assertEqual(
            self.api("/api/config/restore", self.restore(key), 400)["error"],
            "CONFIG_RESTORE_BLOCKED",
        )
        job = self.job("/api/config/restore", self.restore(key, skipBlocked=True))
        self.assertEqual(job["status"], "done", job)
        self.assertEqual(self.raw(ro), 247)
        self.assertEqual(self.raw(p), 195)
        self.assertEqual(self.api("/api/state")["seriesStyles"]["sensor.vf1"], style)

    def test_partial_read_and_schedule_validation(self):
        self.set_raw("week.hk1.mon.0", 0x0055)  # Four separate quarter-hour periods.
        self.app.sim._data["holding"].pop(3499)
        job = self.job("/api/config/backup", {})
        self.assertEqual(job["status"], "partial")
        doc = self.file(job["id"])
        self.assertIn("holiday.1", doc["missing"])
        self.set_raw("week.hk1.mon.0", 0)
        self.set_raw("rk1.room.day", 210)
        key, plan = self.preview(file=doc)
        self.assertEqual(len(plan["changes"]), 1)
        blocked = {item["id"]: item["reason"] for item in plan["blocked"]}
        self.assertEqual(blocked["holiday.1"], "UNAVAILABLE")
        self.assertEqual(blocked["week.hk1.mon.0"], "DEPENDENCY")
        self.assertEqual(
            self.api("/api/config/restore", self.restore(key), 400)["error"],
            "CONFIG_RESTORE_BLOCKED",
        )
        self.assertEqual(self.app.sim.writes, 0)

    def test_config_file_comments_and_deletion(self):
        backup = self.initial_read["id"]
        backup_path = "/api/config/files/" + backup
        saved_backup = self.request(backup_path)[2]
        other = self.job("/api/config/backup", {})["id"]
        original_data = original()
        site = self.api("/api/native-config")["site"]
        archive = self.api("/api/native-config?site=" + site, original_data, 201)["id"]

        for kind, key, path, content in (
            ("backup", backup, backup_path, saved_backup),
            ("native", archive, "/api/native-config/" + archive + "/file", original_data),
        ):
            with self.subTest(kind=kind):
                target = dict(kind=kind, id=key, expectedProfile=self.profile, site=site)

                def list_item():
                    files = (
                        self.api("/api/state")["configBackups"] if kind == "backup"
                        else self.api("/api/native-config")["files"]
                    )
                    return next((item for item in files if item["id"] == key), None)

                self.assertEqual(list_item()["comment"], "")
                comment = "Vor der Änderung 🌡"
                self.api("/api/config/files/comment", dict(target, comment="x" * 501), 400)
                self.api("/api/config/files/comment", dict(target, comment=" " + comment + " "))
                self.assertEqual(list_item()["comment"], comment)
                self.assertEqual(self.request(path)[2], content)
                self.api("/api/config/files/comment", dict(target, comment=""))
                self.assertEqual(list_item()["comment"], "")

                self.api("/api/config/files/delete", target, 400)
                self.api("/api/config/files/delete", dict(target, expectedProfile={}, confirmed=True), 400)
                if kind == "native":
                    self.api("/api/config/files/delete", dict(target, site="stale", confirmed=True), 400)
                self.assertIsNotNone(list_item())
                self.assertTrue(self.api("/api/config/files/delete", dict(target, confirmed=True))["deleted"])
                self.assertIsNone(list_item())
                self.assertEqual(self.request(path)[0], 404)

        self.assertEqual([item["id"] for item in self.api("/api/state")["configBackups"]], [other])

    def test_native_roundtrip_and_preview(self):
        original_data = original()
        site = self.api("/api/native-config")["site"]
        native = self.api(
            "/api/native-config?site=" + site + "&filename=sample.tro_55xx",
            original_data,
            201,
        )
        status, disposition, body = self.request(
            "/api/native-config/" + native["id"] + "/file"
        )
        self.assertEqual((status, body), (200, original_data))
        self.assertIn("sample.tro_55xx", disposition)
        _, plan = self.preview(nativeId=native["id"])
        self.assertEqual(plan["nativeOmitted"], 2)
        self.assertTrue(
            any(change["id"] == "logging.interval" for change in plan["changes"])
        )
        self.assertEqual(plan["schedules"][0]["value"], [[345, 1350]])
        self.assertEqual(self.app.sim.writes, 0)

    def test_native_archives_match_actual_firmware(self):
        site = self.api("/api/native-config")["site"]
        for firmware in (308, 309, 310):
            with self.subTest(firmware=firmware):
                self.app.sim._data["holding"][2] = firmware
                self.set_raw("rk1.room.day", 200)
                content = original(str(firmware))
                archived = self.api("/api/native-config?site=" + site, content, 201)
                self.assertTrue(archived["metadata"]["matchesProfile"])
                self.assertEqual(archived["metadata"]["firmware"], str(firmware))
                native_id = archived["id"]
                self.assertEqual(
                    self.request("/api/native-config/" + native_id + "/file")[2],
                    content,
                )

                self.app.sim._data["holding"][2] = 311
                writes = self.app.sim.writes
                job = self.job(
                    "/api/config/preview",
                    dict(expectedProfile=self.profile, nativeId=native_id),
                )
                self.assertEqual(job["error"], "NATIVE_PROFILE_MISMATCH")
                self.assertEqual(self.app.sim.writes, writes)

                self.app.sim._data["holding"][2] = firmware
                key, preview = self.preview(nativeId=native_id)
                self.assertTrue(preview["canRestore"], preview)
                self.assertTrue(
                    any(change["id"] == "rk1.room.day" for change in preview["changes"])
                )
                self.app.sim._data["holding"][2] = 311
                job = self.job("/api/config/restore", self.restore(key, skipBlocked=True))
                self.assertEqual(job["error"], "CONFIG_PREVIEW_STALE")
                self.assertEqual(self.app.sim.writes, writes)

                self.app.sim._data["holding"][2] = firmware
                key, _ = self.preview(nativeId=native_id)
                job = self.job("/api/config/restore", self.restore(key, skipBlocked=True))
                self.assertEqual(job["status"], "done", job)
                self.assertEqual(self.raw("rk1.room.day"), 195)

        unverified = self.api("/api/native-config?site=" + site, original("312"), 201)
        self.assertFalse(unverified["metadata"]["matchesProfile"])
        self.assertEqual(
            self.api(
                "/api/config/preview",
                dict(expectedProfile=self.profile, nativeId=unverified["id"]),
                400,
            )["error"],
            "NATIVE_PROFILE_MISMATCH",
        )

    def test_dynamic_limits_block_incompatible_hot_water_setpoint(self):
        doc = self.file()
        self.set_raw("dhw.setpoint.maximum", 450)
        self.set_raw("hotwater.target", 420)
        _, plan = self.preview(file=doc)
        self.assertIn(
            ("hotwater.target", "DEPENDENCY"),
            [(x["id"], x["reason"]) for x in plan["blocked"]],
        )
        self.assertEqual(self.app.sim.writes, 0)

import base64
import http.client
import json
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from app import Handler, HttpServer, SESSION_IDLE_TIMEOUT, SESSION_LIFETIME, Sessions, server_configuration
from controllers import CONTROLLER_ID, RESTART_COMMAND, SPECIAL_FUNCTIONS
from modbus import RTU_OVER_TCP, ModbusConnectionError
from service import DEFAULT, Service
from schedule_rules import validate_schedule
from simulator import Simulator
from test_transport import RtuSimulator


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = Service(self.temp.name)
        self.app.configure(dict(DEFAULT, pollSeconds=0, timeout=0.15))
        self.server = HttpServer(("127.0.0.1", 0), Handler)
        self.server.application = self.app
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.03},
            daemon=True,
        )
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.app.close()
        self.temp.cleanup()

    def api(self, path, payload=None, extra_headers=None):
        headers = {"Content-Type": "application/json"}
        headers.update(extra_headers or {})
        conn = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_port, timeout=5
        )
        try:
            conn.request(
                "GET" if payload is None else "POST",
                path,
                json.dumps(payload) if payload is not None else None,
                headers,
            )
            res = conn.getresponse()
            return res.status, json.load(res)
        finally:
            conn.close()

    def execute(self, path, payload=None):
        status, body = self.api(path, payload or {})
        self.assertEqual(status, 202, body)
        self.app.q.join()
        status, job = self.api("/api/jobs/" + body["id"])
        self.assertEqual(status, 200)
        return job

    def change(self, old=None):
        state = self.api("/api/state")[1]
        point = next(p for p in state["points"] if p["write"])
        value = state["values"][point["id"]]["v"] if old is None else old
        step = point.get("step", point["scale"])
        target = value + step if value + step <= point["max"] else value - step
        return dict(id=point["id"], old=value, value=target)

    def test_100_complete_fresh_reads(self):
        before = 0
        for run in range(100):
            with self.subTest(run=run):
                job = self.execute("/api/read")
                self.assertEqual(job["status"], "done", job)
                self.assertEqual(job["done"], len(self.app.points))
                self.assertTrue(all(r["state"] == "read" for r in job["results"]))
                self.assertGreaterEqual(job["metrics"]["requests"], 2)
                requests = self.app.sim.requests
                self.assertEqual(requests - before, job["metrics"]["requests"])
                before = requests
        self.assertEqual(self.app.sim.connections, 1)
        self.assertTrue(self.api("/api/history?hours=48")[1]["samples"])
        self.assertEqual(
            self.app.db.execute(
                "SELECT COUNT(*) FROM samples WHERE site='demo'"
            ).fetchone()[0],
            100,
        )

    def test_direct_rtu_reads_write_recovery_and_configuration(self):
        document = {**self.app.document, "points": list(self.app.all_points.values())}
        simulator = RtuSimulator(document, unit=247, delay=0.45).start()
        self.addCleanup(simulator.close)
        self.assertEqual(self.execute("/api/read")["status"], "done")
        demo_backup = self.execute("/api/config/backup")
        _, saved_demo = self.api("/api/config/files/" + demo_backup["id"])
        profile = dict(
            DEFAULT, mode=RTU_OVER_TCP, host="127.0.0.1", port=simulator.port,
            pollSeconds=0, timeout=0.25,
        )
        self.assertEqual(self.api("/api/profile", profile)[0], 200)
        expected = self.profile_target()
        self.assertEqual(expected["mode"], RTU_OVER_TCP)
        self.assertEqual(
            self.api("/api/config/preview", {"expectedProfile": expected, "file": saved_demo})[1]["error"],
            "CONFIG_FILE_SOURCE",
        )

        for _ in range(2):
            read = self.execute("/api/read")
            self.assertEqual((read["status"], read["done"]), ("done", 14), read)
            self.assertEqual(read["metrics"]["retries"], 0)
        self.assertEqual(simulator.connections, 1)
        simulator.fault_next("late")
        recovered = self.execute("/api/read")
        self.assertEqual(recovered["status"], "done", recovered)
        self.assertEqual(recovered["metrics"]["retries"], 1)
        self.assertEqual(recovered["metrics"]["reconnects"], 1)

        change = self.change()
        simulator.fault_next("lost_write_ack")
        written = self.execute("/api/write", {"requestId": "rtu-write", "changes": [change]})
        self.assertEqual(written["status"], "done", written)
        self.assertEqual(written["results"][0]["value"], change["value"])
        self.assertEqual(simulator.writes, 1)

        backup = self.execute("/api/config/backup", {"expectedProfile": expected})
        self.assertEqual(backup["status"], "done", backup)
        _, saved = self.api("/api/config/files/" + backup["id"])
        self.assertEqual(saved["sourceMode"], RTU_OVER_TCP)
        preview = self.execute("/api/config/preview", {"expectedProfile": expected, "file": saved})
        self.assertEqual(preview["status"], "done", preview)
        self.assertTrue(self.api("/api/history?hours=6")[1]["samples"])
        self.assertEqual(self.api("/api/profile", {**profile, "mode": "proxy"})[0], 200)
        self.assertEqual(self.api("/api/history?hours=6")[1]["samples"], [])
        self.assertEqual(self.api("/api/state")[1]["configBackups"], [])

    def test_change_conflict_restore_and_snapshots(self):
        self.execute("/api/read")
        _, snap = self.api("/api/snapshots", {"name": "Before"})
        change = self.change()
        payload = dict(requestId="1", changes=[change])
        job = self.execute("/api/write", payload)
        self.assertEqual(job["results"][0]["state"], "verified")
        self.assertEqual(self.app.sim.writes, 1)
        self.assertEqual(self.api("/api/write", payload)[1]["id"], job["id"])
        self.assertEqual(self.app.sim.writes, 1)
        conflict = self.execute("/api/write", dict(requestId="2", changes=[change]))
        self.assertEqual(conflict["results"][0]["state"], "conflict")
        self.execute("/api/read")
        self.assertEqual(
            self.api("/api/snapshots/" + snap["id"])[1]["values"][change["id"]],
            change["old"],
        )
        restore = dict(id=change["id"], old=change["value"], value=change["old"])
        self.assertEqual(
            self.execute("/api/write", dict(requestId="3", changes=[restore]))[
                "status"
            ],
            "done",
        )
        self.assertEqual(self.app.sim.writes, 2)
        self.assertEqual(self.execute("/api/read")["status"], "done")

    def test_lost_ack_and_next_read(self):
        self.execute("/api/read")
        self.app.sim.fault_next("lost_write_ack")
        job = self.execute(
            "/api/write", dict(requestId="lost", changes=[self.change()])
        )
        self.assertEqual(job["status"], "done", job)
        self.assertEqual(self.app.sim.writes, 1)
        self.assertEqual(job["results"][0]["state"], "verified")
        self.assertTrue(any(event["phase"] == "write" for event in job["log"]))
        self.assertEqual(self.execute("/api/read")["status"], "done")

    def test_reload_and_retry_while_write_is_running(self):
        self.execute("/api/read")
        payload = dict(requestId="double-click", changes=[self.change()])
        waiting, release = threading.Event(), threading.Event()
        write = self.app.client.write

        def delayed(*args):
            waiting.set()
            if not release.wait(5):
                raise TimeoutError("test timed out waiting for page reload")
            return write(*args)

        with patch.object(self.app.client, "write", side_effect=delayed):
            status, first = self.api("/api/write", payload)
            self.assertEqual(status, 202)
            try:
                self.assertTrue(waiting.wait(3))
                state = self.api("/api/state")[1]
                self.assertEqual(state["jobs"][0]["id"], first["id"])
                self.assertEqual(state["jobs"][0]["status"], "running")
                self.assertEqual(self.api("/api/write", payload)[1], first)
                self.assertEqual(self.api("/api/quit", {})[1]["error"], "JOB_ACTIVE")
                self.assertEqual(
                    self.api("/api/jobs/clear", {"confirmed": True})[0], 200
                )
                self.assertEqual(
                    [j["id"] for j in self.api("/api/state")[1]["jobs"]], [first["id"]]
                )
                self.assertEqual(
                    self.api("/api/data/reset", {"scope": "all", "confirmed": True})[1][
                        "error"
                    ],
                    "JOB_ACTIVE",
                )
                self.assertEqual(
                    self.api("/api/profile", dict(DEFAULT, pollSeconds=0))[0], 400
                )
            finally:
                release.set()
            self.app.q.join()
        self.assertEqual(self.api("/api/jobs/" + first["id"])[1]["status"], "done")
        self.assertEqual(self.app.sim.writes, 1)

    def profile_target(self):
        profile = self.api("/api/state")[1]["profile"]
        return {key: profile[key] for key in ("mode", "host", "port", "unit", "controller")}

    def test_delete_snapshot_checks_confirmation_and_connection(self):
        self.execute("/api/read")
        target = self.profile_target()
        first = self.api("/api/snapshots", {"name": "First"})[1]["id"]
        second = self.api("/api/snapshots", {"name": "Second"})[1]["id"]
        payload = {"id": first, "expectedProfile": target}
        self.assertEqual(self.api("/api/snapshots/delete", payload)[1]["error"],
                         "SNAPSHOT_DELETE_CONFIRMATION")
        mismatched = {**payload, "expectedProfile": {**target, "unit": 14}, "confirmed": True}
        self.assertEqual(self.api("/api/snapshots/delete", mismatched)[1]["error"], "PROFILE_CHANGED")

        self.app.configure(dict(DEFAULT, controller="5573-214", pollSeconds=0))
        other = {**payload, "expectedProfile": self.profile_target(), "confirmed": True}
        self.assertEqual(self.api("/api/snapshots/delete", other), (200, {"deleted": False}))
        self.app.configure(dict(DEFAULT, pollSeconds=0))
        self.assertEqual(self.api("/api/snapshots/" + first)[0], 200)

        payload["confirmed"] = True
        self.assertEqual(self.api("/api/snapshots/delete", payload), (200, {"deleted": True}))
        self.assertEqual(self.api("/api/snapshots/" + first)[0], 404)
        self.assertEqual(self.api("/api/snapshots/" + second)[1]["name"], "Second")
        self.assertEqual(self.api("/api/snapshots/delete", payload), (200, {"deleted": False}))
        self.assertEqual(len(self.api("/api/history?hours=6")[1]["samples"]), 1)

    def test_device_selection_and_operating_modes(self):
        selection = ["sensor.vf1", "hotwater.target", "rk1.operating-mode", "dhw.operating-mode"]
        for controller in ("5573-1-311", "5573-214"):
            with self.subTest(controller=controller):
                self.app.configure(dict(DEFAULT, controller=controller, pollSeconds=0))
                expected = self.profile_target()
                self.assertEqual(self.api("/api/device-values", {
                    "points": selection, "expectedProfile": expected,
                }), (200, {"points": selection}))
                options = self.api("/api/state?deviceOptions=1")[1]["deviceOptions"]
                self.assertTrue(any(p["id"] == "hotwater.target" and p["write"] for p in options))
                self.assertEqual(self.api("/api/device-values", {
                    "points": ["not-a-register"], "expectedProfile": expected,
                })[1]["error"], "INVALID_DEVICE_VALUES")
                self.assertEqual(self.execute("/api/read")["status"], "done")
                current = self.api("/api/state")[1]
                self.assertEqual([p["id"] for p in current["devicePoints"]], selection)
                for mode in (2, 4, 5, 1):
                    payload = {
                        "requestId": f"{controller}-mode-{mode}",
                        "expectedProfile": expected,
                        "changes": [
                            {"id": key, "old": current["values"][key]["v"], "value": mode}
                            for key in selection[2:]
                        ],
                    }
                    report = self.execute("/api/write", payload)
                    self.assertEqual(report["status"], "done", report)
                    self.assertEqual([r["value"] for r in report["results"]], [mode, mode])
                    current = self.api("/api/state")[1]
                    self.assertEqual(current["values"]["dhw.operating-mode"]["v"], mode)

                # Return to the same settings through the standard profile loader.
                self.app.configure(self.app.cfg.copy())
                self.assertEqual(
                    [p["id"] for p in self.api("/api/state")[1]["devicePoints"]], selection
                )

    def test_curve_visibility_is_saved_per_profile(self):
        path = "/api/curve-visibility"
        expected = self.profile_target()
        flow = dict(point="sensor.vf1", enabled=False, expectedProfile=expected)
        pump = dict(point="heating.up1", enabled=True, expectedProfile=expected)

        def visibility():
            return self.api("/api/state")[1]["curveVisibility"]

        self.assertEqual(visibility(), {})
        self.assertEqual(self.api(path, dict(flow, enabled="false"))[0], 400)
        self.assertEqual(self.api(path, dict(flow, point="system.alarm"))[0], 400)
        self.assertEqual(self.api(path, flow), (200, {"enabled": False}))
        self.assertEqual(self.api(path, pump), (200, {"enabled": True}))
        selected = {"sensor.vf1": False, "heating.up1": True}
        self.assertEqual(visibility(), selected)

        self.app.configure(dict(DEFAULT, controller="5573-214", pollSeconds=0))
        self.assertEqual(visibility(), {})
        self.assertEqual(self.api(path, flow)[1]["error"], "PROFILE_CHANGED")
        self.app.configure(dict(DEFAULT, pollSeconds=0))
        self.app.close()
        self.app = Service(self.temp.name)
        self.server.application = self.app
        self.assertEqual(visibility(), selected)
        self.assertEqual(self.api("/api/data/reset", {"scope": "history", "confirmed": True})[0], 200)
        self.assertEqual(visibility(), selected)
        self.assertEqual(self.api("/api/data/reset", {"scope": "all", "confirmed": True})[0], 200)
        self.assertEqual(visibility(), {})

    def test_default_control_output_device_reading(self):
        point_id = "heating.control-output"
        for controller in ("5573-1-311", "5573-214"):
            with self.subTest(controller=controller):
                self.app.configure(dict(DEFAULT, controller=controller, pollSeconds=0))
                state = self.api("/api/state?deviceOptions=1")[1]
                point = next(p for p in state["deviceOptions"] if p["id"] == point_id)
                self.assertEqual((point["reference"], point["address"], point["unit"], point["scale"]),
                                 ("HR40107", 106, "%", 1))
                self.assertFalse(point["write"])
                self.assertIn(point_id, state["defaultDevicePoints"])
                self.assertIn(point_id, [p["id"] for p in state["devicePoints"]])
                expected = self.profile_target()
                self.assertEqual(self.api("/api/device-values", {
                    "points": [point_id], "expectedProfile": expected,
                }), (200, {"points": [point_id]}))
                self.assertEqual(self.execute("/api/read")["status"], "done")
                for raw in (0, 100):
                    self.app.sim._data["holding"][106] = raw
                    self.assertEqual(self.execute("/api/read")["status"], "done")
                    current = self.api("/api/state")[1]
                    self.assertEqual(current["devicePoints"][0]["chartUnit"], "%")
                    self.assertEqual(current["values"][point_id]["v"], raw)
                    history = self.api("/api/history?hours=6")[1]["samples"][-1]
                    self.assertEqual(history["values"][point_id], raw)

    def test_calendars_and_disinfection_write_and_restore(self):
        for controller in ("5573-1-311", "5573-214"):
            with self.subTest(controller=controller):
                self.app.configure(dict(DEFAULT, controller=controller, pollSeconds=0))
                expected = self.profile_target()
                self.assertEqual(self.execute("/api/parameters/read")["status"], "done")
                values = self.api("/api/state?parameters=1")[1]["parameterValues"]
                backup = self.execute("/api/config/backup")
                saved = self.api("/api/config/files/" + backup["id"])[1]
                points = {
                    "calendar.holidays": [2512, 2902] + [0] * 18,
                    "calendar.vacations": [2712, 201, 9] + [0] * 27,
                    "dhw.disinfection.weekday": 7,
                    "dhw.disinfection.start": 345,
                    "dhw.disinfection.end": 630,
                    "co4.f14": 1,
                }

                def write(key, value):
                    return {"id": key, "old": values[key]["v"], "value": value}

                for key, bad, error in (
                    ("calendar.holidays", [3102] + [0] * 19, "INVALID_CALENDAR"),
                    ("calendar.vacations", [1210, 1310, 16] + [0] * 27, "INVALID_CALENDAR"),
                    ("dhw.disinfection.start", 368, "INVALID_TIME"),
                ):
                    self.assertEqual(self.api("/api/write", {
                        "requestId": controller + key, "changes": [write(key, bad)],
                    })[1]["error"], error)
                report = self.execute("/api/write", {
                    "requestId": controller + "-calendar-thermal",
                    "changes": [write(key, value) for key, value in points.items()],
                })
                self.assertEqual((report["status"], report["done"]), ("done", 54), report)
                self.assertEqual(self.app.sim.writes, 6)
                refreshed = self.api("/api/state?parameters=1")[1]["parameterValues"]
                self.assertEqual({key: refreshed[key]["v"] for key in points}, points)
                plan = self.execute("/api/config/preview", {"expectedProfile": expected, "file": saved})
                restore = self.execute("/api/config/restore", {
                    "expectedProfile": expected, "requestId": controller + "-restore-calendar",
                    "previewId": plan["id"], "skipBlocked": True,
                })
                self.assertEqual(restore["status"], "done", restore)
                restored = self.api("/api/state?parameters=1")[1]["parameterValues"]
                for key in points:
                    self.assertEqual(restored[key]["v"], values[key]["v"])

    def test_calendar_comments_follow_entries_and_survive_service_restart(self):
        document = {**self.app.document, "points": list(self.app.all_points.values())}
        simulator = Simulator(document, unit=247).start()
        try:
            self.app.configure(dict(
                DEFAULT, mode="proxy", host="127.0.0.1", port=simulator.port,
                pollSeconds=0, timeout=0.15,
            ))
            expected = self.profile_target()
            key = "calendar.holidays"
            first_register = self.app.configuration.groups[key][0]["address"]

            def read_calendar():
                job = self.execute("/api/calendars/read", {
                    "expectedProfile": expected, "calendar": key,
                })
                self.assertEqual(job["status"], "done", job)
                return job["calendar"]

            def save_calendar(token, old, target, comments):
                return self.execute("/api/write", {
                    "requestId": token, "expectedProfile": expected,
                    "changes": [{
                        "id": key, "old": old["words"], "value": target,
                        "oldComments": old["comments"], "comments": comments,
                    }],
                })

            baseline = read_calendar()
            target = [112, 2512] + [0] * 18
            result = save_calendar("new-holidays", baseline, target, ["Advent", "Weihnachten"])
            self.assertEqual((result["status"], simulator.writes), ("done", 1))
            self.assertEqual(read_calendar()["comments"], ["Advent", "Weihnachten"])
            saved = read_calendar()
            result = save_calendar("rename-holiday", saved, target, ["Erster Advent", "Weihnachten"])
            self.assertEqual((result["status"], simulator.writes), ("done", 1))
            result = save_calendar("stale-holiday-label", saved, target, ["Alt", "Alt"])
            self.assertEqual(result["results"][0]["error"], "CALENDAR_CHANGED")
            self.assertEqual(simulator.writes, 1)

            # A different tool may move an entry to another slot on the same controller.
            with simulator._lock:
                simulator._data["holding"][first_register] = 2512
                simulator._data["holding"][first_register + 1] = 112
            self.app.close()
            self.app = Service(self.temp.name)
            self.server.application = self.app
            changed = read_calendar()
            self.assertEqual(changed["comments"], ["Weihnachten", "Erster Advent"])
            self.assertEqual(changed["words"][:2], [2512, 112])
        finally:
            simulator.close()

    def test_calendar_readback_accepts_default_mask_for_empty_vacation_period(self):
        key = "calendar.vacations"
        expected = self.profile_target()
        before = self.execute("/api/calendars/read", {
            "expectedProfile": expected, "calendar": key,
        })["calendar"]
        desired = [2312, 401, 9] + [0] * 27
        original = self.app._read
        start = self.app.configuration.groups[key][0]["address"]

        def read_with_defaults(job, phase, kind, address, count):
            if phase == "group-readback":
                with self.app.sim._lock:
                    # The 5573-1 leaves a default circuit mask in unused slots.
                    self.app.sim._data["holding"][start + 5] = 15
            return original(job, phase, kind, address, count)

        with patch.object(self.app, "_read", side_effect=read_with_defaults):
            report = self.execute("/api/write", {
                "requestId": "calendar-empty-masks",
                "changes": [{
                    "id": key, "old": before["words"], "value": desired,
                    "comments": ["Winterferien"], "oldComments": before["comments"],
                }],
            })
        self.assertEqual(report["status"], "done")
        fresh = self.execute("/api/calendars/read", {
            "expectedProfile": expected, "calendar": key,
        })["calendar"]
        self.assertEqual(fresh["words"][:6], [2312, 401, 9, 0, 0, 15])
        self.assertEqual(fresh["comments"], ["Winterferien"])
        self.assertEqual(self.app.sim.writes, 1)

    def test_calendar_comments_wait_for_verified_words(self):
        expected = self.profile_target()
        key = "calendar.vacations"
        before = self.execute("/api/calendars/read", {
            "expectedProfile": expected, "calendar": key,
        })["calendar"]
        desired = [2312, 401, 9] + [0] * 27
        change = {
            "id": key, "old": before["words"], "value": desired,
            "oldComments": before["comments"], "comments": ["Winterferien"],
        }
        original = self.app._read

        def unavailable(job, phase, kind, address, count):
            if phase == "group-readback":
                raise ModbusConnectionError("test readback unavailable")
            return original(job, phase, kind, address, count)

        with patch.object(self.app, "_read", side_effect=unavailable):
            job = self.execute("/api/write", {"requestId": "calendar-uncertain", "changes": [change]})
        self.assertEqual(job["status"], "partial")
        with self.app.lock:
            self.assertEqual(self.app.configuration.calendar_comments(key, desired), [""])
        checked = self.execute("/api/calendars/read", {
            "expectedProfile": expected, "calendar": key,
        })
        self.assertEqual(checked["calendar"], {"words": desired, "comments": ["Winterferien"]})
        self.assertEqual(self.app.sim.writes, 1)

    def test_station_migration_verifies_address_and_same_device(self):
        document = {**self.app.document, "points": list(self.app.all_points.values())}
        simulator = Simulator(document, unit=247).start()
        try:
            self.app.configure(dict(
                DEFAULT, mode="proxy", host="127.0.0.1", port=simulator.port,
                pollSeconds=0, timeout=0.15,
            ))
            expected = self.profile_target()
            self.assertEqual(self.execute("/api/read")["status"], "done")
            self.assertEqual(self.api("/api/device-values", {
                "expectedProfile": expected, "points": ["sensor.vf1"],
            })[0], 200)
            prepared = self.execute("/api/station/prepare", {"expectedProfile": expected})
            target = {"expectedProfile": expected, "unit": 14, "preparedJobId": prepared["id"]}
            self.assertEqual(self.execute("/api/station/adopt", target)["status"], "error")
            self.assertEqual(self.profile_target()["unit"], 247)
            simulator.change_unit(14)
            with simulator._lock:
                simulator._data["holding"][CONTROLLER_ID] = 2
            failed = self.execute("/api/station/adopt", target)
            self.assertEqual(failed["error"], "STATION_DEVICE_MISMATCH")
            self.assertEqual(self.profile_target()["unit"], 247)
            with simulator._lock:
                simulator._data["holding"][CONTROLLER_ID] = 1
            self.assertEqual(self.execute("/api/station/adopt", target)["status"], "done")
            self.assertEqual(self.profile_target()["unit"], 14)
            self.assertEqual(simulator.writes, 0)
            self.assertEqual(len(self.api("/api/history?hours=6")[1]["samples"]), 1)
            self.assertEqual(
                [p["id"] for p in self.api("/api/state")[1]["devicePoints"]], ["sensor.vf1"]
            )
            self.assertEqual(self.execute("/api/read")["status"], "done")
            self.assertEqual(self.app._link().unit, 14)
        finally:
            simulator.close()

    def test_controller_restart_confirms_and_never_resends_on_lost_ack(self):
        self.execute("/api/read")
        expected = self.profile_target()
        payload = {"expectedProfile": expected, "requestId": "restart-1"}
        self.assertEqual(self.api("/api/controller/restart", payload)[1]["error"],
                         "CONTROLLER_RESTART_CONFIRMATION")
        payload["confirmed"] = True
        report = self.execute("/api/controller/restart", payload)
        self.assertEqual((report["status"], self.app.sim.restarts), ("done", 1), report)
        self.assertEqual(self.api("/api/controller/restart", payload)[1]["id"], report["id"])
        write = self.app.client.write

        def lose_restart_response(kind, address, raw):
            if (address, raw) == (SPECIAL_FUNCTIONS, RESTART_COMMAND):
                self.app.sim.fault_next("lost_write_ack")
            return write(kind, address, raw)

        with patch.object(self.app.client, "write", side_effect=lose_restart_response):
            result = self.execute("/api/controller/restart", {**payload, "requestId": "restart-2"})
        self.assertEqual((result["status"], result["error"]), ("partial", "RESTART_ACK_UNKNOWN"))
        self.assertEqual(self.app.sim.restarts, 2)
        self.assertEqual(self.execute("/api/read")["status"], "done")

    def test_controller_parameters_read_write_and_dependent_limits(self):
        path = "/api/state?parameters=1"
        views = [("5573-1-311", 406, 223), ("5573-214", 355, 174)]
        for controller, fields, writable in views:
            with self.subTest(controller=controller):
                self.app.configure(dict(DEFAULT, controller=controller, pollSeconds=0))
                self.assertNotIn("parameterPoints", self.api("/api/state")[1])
                capture = self.execute("/api/parameters/read")
                self.assertEqual((capture["status"], capture["done"]), ("done", fields))
                state = self.api(path)[1]
                entries = {p["id"]: p for p in state["parameterPoints"]}
                self.assertEqual(sum(p["write"] for p in entries.values()), writable)
                self.assertFalse(entries["communication.station"]["write"])
                self.assertNotIn("rk1.flow.maximum", state["values"])
                maximum = "rk1.flow.maximum"
                minimum = "rk1.flow.minimum"
                old = state["parameterValues"][maximum]["v"]
                low = state["parameterValues"][minimum]["v"]
                self.assertGreater(old, low)
                self.assertEqual(self.app.sim.writes, 0)
                switch = self.app.configuration.points["co1.f05"]
                self.app.sim._data["coil"][switch["address"]] = 1
                for value in (low - 1, 51):
                    result = self.execute(
                        "/api/write",
                        {
                            "requestId": f"{controller}-{value}",
                            "changes": [dict(id=maximum, old=old, value=value)],
                        },
                    )
                    self.assertEqual(result["results"][0]["error"], "DEPENDENCY")
                result = self.execute(
                    "/api/write",
                    {
                        "requestId": f"{controller}-valid",
                        "changes": [dict(id=maximum, old=old, value=50)],
                    },
                )
                self.assertEqual(result["results"][0]["state"], "verified")
                self.assertEqual(self.api(path)[1]["parameterValues"][maximum]["v"], 50)
                self.assertEqual(self.app.sim.writes, 1)
                for key in (
                    "communication.station",
                    "week.hk1.mon.1",
                    "co2.f01",
                    "co6.f01",
                    "co6.f02",
                ):
                    status, rejected = self.api(
                        "/api/write",
                        {"requestId": key, "changes": [dict(id=key, old=0, value=1)]},
                    )
                    self.assertEqual(
                        (status, rejected["error"]), (400, "PARAMETER_NOT_WRITABLE")
                    )

    def test_outdoor_adjustment_delay_scales_for_controller_firmware(self):
        point_id = "outdoor.adjustment-delay"
        profiles = [
            ("5573-1-311", 0.1, 0.2, 30, 3.1, 31),
            ("5573-214", 1, 1, 3, 4, 4),
        ]
        for controller, scale, minimum, initial_raw, target, target_raw in profiles:
            with self.subTest(controller=controller):
                self.app.configure(dict(DEFAULT, controller=controller, pollSeconds=0))
                capture = self.execute("/api/parameters/read")
                self.assertEqual(capture["status"], "done")
                state = self.api("/api/state?parameters=1")[1]
                parameter = next(p for p in state["parameterPoints"] if p["id"] == point_id)
                self.assertEqual(parameter["reference"], "HR40118")
                self.assertEqual((parameter["scale"], parameter["min"], parameter["max"],
                                  parameter["step"]), (scale, minimum, 6, scale))
                self.assertEqual(self.app.sim._data["holding"][117], initial_raw)
                self.assertEqual(state["parameterValues"][point_id]["v"], 3.0)
                job = self.execute("/api/write", {
                    "requestId": f"set-adjustment-delay-{controller}",
                    "expectedProfile": self.profile_target(),
                    "changes": [{"id": point_id, "old": 3.0, "value": target}],
                })
                self.assertEqual(job["status"], "done", job)
                self.assertEqual(self.app.sim._data["holding"][117], target_raw)

    def test_meter_bus_parameters(self):
        self.execute("/api/parameters/read")
        values = self.api("/api/state?parameters=1")[1]["parameterValues"]
        desired = {"co6.f10": 1, "meter.wmz1.address": 42,
                   "meter.wmz1.type": 3, "meter.wmz1.mode": 129}
        job = self.execute("/api/write", {
            "requestId": "meter-bus",
            "changes": [dict(id=key, old=values[key]["v"], value=value)
                        for key, value in desired.items()],
        })
        self.assertEqual([r["state"] for r in job["results"]], ["verified"] * len(desired))
        current = self.api("/api/state?parameters=1")[1]["parameterValues"]
        self.assertEqual({key: current[key]["v"] for key in desired}, desired)
        status, error = self.api("/api/write", {
            "requestId": "meter-bus-invalid-tariff",
            "changes": [dict(id="meter.wmz1.mode", old=129, value=128)],
        })
        self.assertEqual((status, error["error"]), (400, "VALUE_OUT_OF_RANGE"))

    def test_plant_21_function_blocks_and_atomic_program_writes(self):
        state_url = "/api/state?parameters=1"
        for controller in ("5573-1-311", "5573-214"):
            with self.subTest(controller=controller):
                self.app.configure(dict(DEFAULT, controller=controller, pollSeconds=0))
                self.execute("/api/parameters/read")
                state = self.api(state_url)[1]
                entries = {p["id"]: p for p in state["parameterPoints"]}
                self.assertFalse(
                    any(
                        p["group"] in {"rk2", "co2", "schedule.hk2"}
                        for p in entries.values()
                    )
                )
                self.assertTrue(
                    {"plant", "fault", "holiday", "vacation", "logging", "schedule.zp"}
                    <= {p["group"] for p in entries.values()}
                )
                changes = []
                for fn in (1, 2, 3):
                    key = f"co1.f{fn:02}"
                    self.assertTrue(entries[key]["write"])
                    self.assertEqual(entries[key]["reference"], f"CL{1024 + fn}")
                    old = state["parameterValues"][key]["v"]
                    changes.append(dict(id=key, old=old, value=1 - old))
                writes = self.execute(
                    "/api/write",
                    {"requestId": controller + "-coils", "changes": changes},
                )
                self.assertEqual(
                    [r["state"] for r in writes["results"]], ["verified"] * 3
                )
                self.assertEqual(self.app.sim.writes, 3)

                program = "week.hk1.mon"
                old = state["parameterValues"][program]["v"]
                invalid = dict(id=program, old=old, value=[0x55, 0, 0, 0, 0, 0])
                status, error = self.api(
                    "/api/write",
                    {"requestId": controller + "-bad", "changes": [invalid]},
                )
                self.assertEqual((status, error["error"]), (400, "INVALID_SCHEDULE"))
                desired = [0, 0xFF00, 0xFFFF, 0xFFFF, 0xFFFF, 0xFF]
                request = {
                    "requestId": controller + "-schedule",
                    "changes": [dict(id=program, old=old, value=desired)],
                }
                self.app.sim.fault_next("lost_write_ack")
                capture = self.execute("/api/write", request)
                self.assertEqual(capture["status"], "done", capture)
                self.assertEqual(
                    [r["state"] for r in capture["results"]], ["verified"] * 6
                )
                self.assertEqual(
                    self.api(state_url)[1]["parameterValues"][program]["v"], desired
                )
                self.assertEqual(
                    self.api("/api/write", request)[1]["id"], capture["id"]
                )
                self.assertEqual(self.app.sim.writes, 4)

    def test_schedule_single_changed_register_and_failed_readback(self):
        self.execute("/api/read")
        key = "week.hk1.sun"
        start = self.app.configuration.groups[key][0]["address"]
        old = [0, 64512, 65535, 65535, 65535, 1023]
        desired = [0, 64512, 65535, 65535, 65535, 255]
        respond = self.app.sim._respond
        for fail in (False, True):
            with self.subTest(fail=fail):
                self.app.sim._data["holding"].update(zip(range(start, start + 6), old))
                writes = []

                def controller(pdu):
                    if pdu[0] in (6, 16):
                        writes.append(pdu)
                        if pdu[0] == 16 or fail:
                            return bytes((pdu[0] | 0x80, 11))
                    return respond(pdu)

                with patch.object(self.app.sim, "_respond", side_effect=controller):
                    job = self.execute("/api/write", {
                        "requestId": f"sunday-single-{fail}",
                        "changes": [dict(id=key, old=old, value=desired)],
                    })
                self.assertEqual(len(writes), 1)
                self.assertEqual(writes[0], bytes([6]) + (start + 5).to_bytes(2, "big") + (255).to_bytes(2, "big"))
                self.assertEqual(job["status"], "partial" if fail else "done", job)
                self.assertEqual([row["state"] for row in job["results"]], ["verified"] * 5 + ["failed" if fail else "verified"])
                self.assertEqual(job["results"][-1]["value"], old[-1] if fail else desired[-1])
                if fail:
                    self.assertIn("FC06", job["results"][-1]["error"])
                    self.assertIn("0x0B", job["results"][-1]["error"])
                self.assertTrue(all("error" not in row for row in job["results"][:5]))

    def test_schedule_fc16_gateway_error_safe_single_register_fallback(self):
        self.execute("/api/read")
        key = "week.hk1.sun"
        start = self.app.configuration.groups[key][0]["address"]
        old = [0, 1, 0, 1, 0, 1]
        desired = [1, 0, 0, 1, 0, 1]
        respond = self.app.sim._respond
        for mode in ("unapplied", "applied", "fallback-failure", "illegal-function"):
            with self.subTest(mode=mode):
                registers = self.app.sim._data["holding"]
                registers.update(zip(range(start, start + 6), old))
                writes = []
                intermediate = []

                def controller(pdu):
                    if pdu[0] == 16:
                        writes.append((16, int.from_bytes(pdu[1:3], "big")))
                        if mode == "applied":
                            respond(pdu)
                        return bytes((0x90, 1 if mode == "illegal-function" else 11))
                    if pdu[0] == 6:
                        address = int.from_bytes(pdu[1:3], "big")
                        writes.append((6, address))
                        if mode == "fallback-failure" and address == start:
                            return bytes((0x86, 11))
                        response = respond(pdu)
                        intermediate.append([registers[start + i] for i in range(6)])
                        return response
                    return respond(pdu)

                with patch.object(self.app.sim, "_respond", side_effect=controller):
                    job = self.execute("/api/write", {
                        "requestId": f"sunday-fallback-{mode}",
                        "changes": [dict(id=key, old=old, value=desired)],
                    })
                expected_writes = [(16, start)]
                if mode != "applied":
                    # Remove the old interval first. Adding the new one first would create four.
                    expected_writes.extend([(6, start + 1), (6, start)])
                self.assertEqual(writes, expected_writes)
                self.assertTrue(all(validate_schedule(key, words) for words in intermediate))
                expected = desired if mode != "fallback-failure" else [0, 0, 0, 1, 0, 1]
                self.assertEqual([registers[start + i] for i in range(6)], expected)
                self.assertEqual(job["status"], "partial" if mode == "fallback-failure" else "done", job)
                if mode == "fallback-failure":
                    self.assertEqual([row["state"] for row in job["results"]], ["failed"] + ["verified"] * 5)

    def test_extra_configuration_rejects_malformed_dates_and_unknown_logger_sources(
        self,
    ):
        self.execute("/api/parameters/read")
        state = self.api("/api/state?parameters=1")[1]
        for key, requested, error in (
            ("summer.start", 3102, "INVALID_DATE"),
            ("logging.analog.1", 12345, "VALUE_OUT_OF_RANGE"),
        ):
            with self.subTest(field=key):
                old = state["parameterValues"][key]["v"]
                status, rejected = self.api(
                    "/api/write",
                    {
                        "requestId": key,
                        "changes": [dict(id=key, old=old, value=requested)],
                    },
                )
                self.assertEqual((status, rejected["error"]), (400, error))
        self.assertEqual(self.app.sim.writes, 0)

    def test_job_list_limits_clears_and_keeps_write_receipts(self):
        self.execute("/api/read")
        payload = dict(requestId="kept-receipt", changes=[self.change()])
        write = self.execute("/api/write", payload)
        fresh = [self.execute("/api/read")["id"] for _ in range(52)]
        self.assertEqual(
            [j["id"] for j in self.api("/api/state")[1]["jobs"]], fresh[-50:][::-1]
        )
        self.assertEqual(
            self.api("/api/jobs/clear", {})[1]["error"], "JOB_CLEAR_CONFIRMATION"
        )
        self.assertEqual(
            self.api("/api/jobs/clear", {"confirmed": True, "expectedProfile": {}})[1][
                "error"
            ],
            "PROFILE_CHANGED",
        )
        self.assertEqual(self.api("/api/jobs/clear", {"confirmed": True})[0], 200)
        self.assertEqual(self.api("/api/state")[1]["jobs"], [])
        self.assertEqual(self.api("/api/jobs/" + write["id"])[1]["status"], "done")
        self.assertEqual(self.api("/api/write", payload)[1]["id"], write["id"])
        newest = self.execute("/api/read")
        self.assertEqual(
            [j["id"] for j in self.api("/api/state")[1]["jobs"]], [newest["id"]]
        )
        self.app.close()
        self.server.application = self.app = Service(self.temp.name)
        self.assertEqual(self.api("/api/state")[1]["jobs"], [])
        self.assertEqual(self.api("/api/jobs/" + write["id"])[1]["status"], "done")

    def test_partial_batch_does_not_repeat_completed_changes(self):
        self.execute("/api/read")
        first = self.change()
        second = dict(id="rk1.room.night", old=0, value=17)
        payload = dict(requestId="batch", changes=[first, second])
        job = self.execute("/api/write", payload)
        self.assertEqual(job["status"], "partial")
        self.assertEqual([r["state"] for r in job["results"]], ["verified", "conflict"])
        self.assertEqual(self.api("/api/write", payload)[1]["id"], job["id"])
        self.assertEqual(self.app.sim.writes, 1)

    def test_reconcile_after_unavailable_readback(self):
        self.execute("/api/read")
        change = self.change()
        self.app.sim.fault_next("lost_write_ack")
        identity = self.app._identity

        def unreachable_after_write(job, retry=True):
            if self.app.sim.writes:
                raise ModbusConnectionError("test disconnect")
            return identity(job, retry)

        with patch.object(self.app, "_identity", side_effect=unreachable_after_write):
            job = self.execute("/api/write", dict(requestId="lost2", changes=[change]))
        self.assertEqual(job["results"][0]["state"], "unknown", job)
        self.assertEqual(
            self.api("/api/data/reset", {"scope": "all", "confirmed": True})[1][
                "error"
            ],
            "DATA_RESET_UNVERIFIED_WRITE",
        )
        self.assertEqual(self.execute("/api/read")["status"], "done")
        self.assertEqual(
            self.api("/api/jobs/" + job["id"])[1]["results"][0]["state"], "verified"
        )
        self.assertEqual(self.app.sim.writes, 1)

    def test_history_tracks_selected_chart_values_and_keeps_complete_snapshots(self):
        flow = "meter.flow-limit"
        flow_target = "heating.flow.target"
        slope = "rk1.curve.slope"
        pump = "heating.up1"
        alarm = "system.alarm"
        mode = "rk1.operating-mode"
        metadata = "identity.model"
        selection = [flow, flow_target, slope, pump, alarm, mode, metadata]
        self.execute("/api/read")
        target = self.profile_target()
        self.assertEqual(self.api("/api/device-values", {
            "points": selection, "expectedProfile": target,
        })[0], 200)

        # Older samples have no entries for newly selected points.
        old = self.api("/api/history?hours=6")[1]["samples"][-1]
        self.assertNotIn(flow, old["values"])
        self.assertEqual(self.execute("/api/read")["status"], "done")
        state = self.api("/api/state")[1]
        units = {point["id"]: point["chartUnit"] for point in state["devicePoints"]}
        self.assertEqual(units, {
            flow: "m³/h", flow_target: "°C", slope: "", pump: "switch",
            alarm: None, mode: None, metadata: None,
        })
        recent = self.api("/api/history?hours=6")[1]["samples"][-1]["values"]
        for key in (flow, flow_target, slope, pump):
            self.assertEqual(recent[key], state["values"][key]["v"])
        self.assertNotIn(mode, recent)
        self.assertNotIn(metadata, recent)
        saved = self.api("/api/snapshots", {"name": "Latest complete read"})[1]
        snapshot = self.api("/api/snapshots/" + saved["id"])[1]
        self.assertEqual(set(snapshot["values"]), set(self.app.points))

        self.api("/api/device-values", {"points": [pump], "expectedProfile": target})
        recent = self.api("/api/history?hours=6")[1]["samples"][-1]["values"]
        self.assertNotIn(flow, recent)
        self.api("/api/device-values", {"points": selection, "expectedProfile": target})
        recent = self.api("/api/history?hours=6")[1]["samples"][-1]["values"]
        self.assertEqual(recent[flow], state["values"][flow]["v"])

    def test_chart_filters_legacy_and_new_temperature_spikes(self):
        active = "heating.flow.target"
        sensor = "sensor.vf1"
        now = time.time() - 180
        with self.app.db:
            self.app.db.execute(
                "INSERT INTO samples VALUES (?,?,?)",
                ("demo", now, json.dumps({active: 3276.7, sensor: 37.5})),
            )
            self.app._record(active, 3276.7, now)
        self.assertIsNone(self.api("/api/state")[1]["values"][active]["v"])

        self.execute("/api/read")
        point = self.app.points[active]
        self.app.sim._data[point["kind"]][point["address"]] = 32767
        job = self.execute("/api/read")
        self.assertEqual(job["status"], "done")
        self.assertIsNone(self.api("/api/state")[1]["values"][active]["v"])
        history = self.api("/api/history?hours=24")[1]
        self.assertEqual(history["excluded"], 1)
        self.assertEqual(history["samples"][0]["values"], {active: None, sensor: 37.5})
        self.assertIsNone(history["samples"][-1]["values"][active])

    def test_firmware_214_profile_identity_and_history_are_separate(self):
        self.execute("/api/read")
        self.assertTrue(self.api("/api/history?hours=24")[1]["samples"])
        old = dict(DEFAULT, controller="5573-214", pollSeconds=0)
        self.assertEqual(self.api("/api/profile", old)[0], 200)
        self.assertEqual(self.api("/api/history?hours=24")[1]["samples"], [])
        self.assertEqual(self.api("/api/state")[1]["controller"]["firmware"], "2.14")
        job = self.execute("/api/read")
        self.assertEqual((job["status"], job["done"]), ("done", 14))
        self.app.sim._data["holding"][2] = 311
        job = self.execute("/api/read")
        self.assertEqual(
            job["error"], "PROFILE_MISMATCH model=5573 system=21 firmware=311"
        )
        self.app.sim._data["holding"][2] = 214
        expected = {
            key: old[key] for key in ("mode", "host", "port", "unit", "controller")
        }
        job = self.execute(
            "/api/write",
            {
                "requestId": "214",
                "changes": [self.change()],
                "expectedProfile": expected,
            },
        )
        self.assertEqual(job["results"][0]["state"], "verified")
        self.assertEqual(self.api("/api/profile", dict(DEFAULT, pollSeconds=0))[0], 200)
        self.assertEqual(len(self.api("/api/history?hours=24")[1]["samples"]), 1)

    def test_live_identity_and_legacy_model_code(self):
        self.execute("/api/read")
        registers = self.app.sim._data["holding"]
        for model in (5573, 55731):
            with self.subTest(model=model):
                registers.update({0: model, 1: 21, 2: 311})
                job = self.execute("/api/read")
                self.assertEqual((job["status"], job["done"]), ("done", 14))

    def test_firmware_series_acceptance(self):
        for controller, first, last, series in (
            ("5573-214", 210, 219, "2.10–2.19"),
            ("5573-1-311", 308, 319, "3.08–3.11"),
        ):
            self.api("/api/profile", dict(DEFAULT, controller=controller, pollSeconds=0))
            self.assertEqual(self.execute("/api/read")["status"], "done")
            for firmware in range(first, last + 1):
                with self.subTest(controller=controller, firmware=firmware):
                    self.app.sim._data["holding"][2] = firmware
                    job = self.execute("/api/read")
                    self.assertEqual((job["status"], job["done"]), ("done", 14))
                    state = self.api("/api/state")[1]
                    self.assertTrue(state["connected"])
                    self.assertEqual(state["controller"]["firmware"], f"{firmware // 100}.{firmware % 100:02d}")
                    self.assertEqual(state["controller"]["firmwareSeries"], series)
                    change = self.change()
                    job = self.execute(
                        "/api/write",
                        dict(requestId=f"{controller}-{firmware}", changes=[change]),
                    )
                    self.assertEqual(job["status"], "done", job)
                    self.assertEqual(
                        self.api("/api/state")[1]["values"][change["id"]]["v"],
                        change["value"],
                    )
            for firmware in (first - 1, last + 1):
                with self.subTest(controller=controller, rejected=firmware):
                    self.app.sim._data["holding"][2] = firmware
                    job = self.execute("/api/read")
                    self.assertEqual(job["status"], "error")
                    self.assertEqual(job["error"], f"PROFILE_MISMATCH model=5573 system=21 firmware={firmware}")
                    self.assertFalse(self.api("/api/state")[1]["connected"])

    def test_profile_mismatch_blocks_writes(self):
        self.execute("/api/read")
        for model, system, firmware in (
            (5573, 21, 307),
            (5573, 20, 311),
            (5578, 21, 311),
        ):
            with self.subTest(identity=(model, system, firmware)):
                self.app.sim._data["holding"].update({0: model, 1: system, 2: firmware})
                job = self.execute(
                    "/api/write",
                    dict(
                        requestId=f"mismatch-{model}-{system}-{firmware}",
                        changes=[self.change()],
                    ),
                )
                self.assertEqual(job["status"], "error")
                self.assertEqual(
                    job["error"],
                    f"PROFILE_MISMATCH model={model} system={system} firmware={firmware}",
                )
                self.assertEqual(job["metrics"]["requests"], 1)
                self.assertEqual(self.app.sim.writes, 0)

    def test_stream_faults_and_following_job(self):
        self.execute("/api/read")
        for fault in ("fragment", "late", "disconnect", "wrong_transaction"):
            with self.subTest(fault=fault):
                self.app.sim.fault_next(fault)
                job = self.execute("/api/read")
                self.assertEqual(job["status"], "done", job)
                self.assertEqual(self.execute("/api/read")["status"], "done")

    def test_profile_isolation_and_persistence(self):
        self.execute("/api/read")
        key = self.api("/api/snapshots", {"name": "Demo"})[1]["id"]
        payload = dict(requestId="stable", changes=[self.change()])
        job = self.execute("/api/write", payload)
        self.app.configure(dict(DEFAULT, mode="proxy", pollSeconds=0))
        state = self.app.state()
        self.assertEqual(
            (state["values"], state["snapshots"], state["jobs"]), ({}, [], [])
        )
        self.assertEqual(self.api("/api/snapshots/" + key)[0], 404)
        self.app.configure(dict(DEFAULT, pollSeconds=0))
        self.app.close()
        self.app = Service(self.temp.name)
        self.server.application = self.app
        self.assertEqual(self.api("/api/write", payload)[1]["id"], job["id"])
        self.assertEqual(self.api("/api/jobs/" + job["id"])[1]["status"], "done")
        self.assertEqual(self.api("/api/snapshots/" + key)[1]["name"], "Demo")

    def test_authenticated_server_mode(self):
        config = server_configuration({
            "TROVIS_USER": "admin", "TROVIS_PASSWORD": "sicher:pässwort",
            "TROVIS_PUBLIC_URL": "https://trovis.example.test/",
        })
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.server = HttpServer(("127.0.0.1", 0), Handler, server_config=config)
        self.server.application = self.app
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        host = {"Host": "trovis.example.test"}
        origin = {**host, "Origin": "https://trovis.example.test"}
        login = {"username": "admin", "password": "sicher:pässwort"}

        def request(path, payload=None, headers=None):
            connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
            try:
                connection.request(
                    "GET" if payload is None else "POST", path,
                    None if payload is None else json.dumps(payload),
                    {"Content-Type": "application/json", **(headers or host)},
                )
                response = connection.getresponse()
                return response.status, dict(response.getheaders()), response.read()
            finally:
                connection.close()

        status, headers, _ = request("/")
        self.assertEqual(status, 303)
        self.assertEqual(headers["Location"], "/login")
        self.assertNotIn("WWW-Authenticate", headers)
        for path in ("/login", "/static/login.js", "/static/app.css", "/static/logo.png"):
            with self.subTest(path=path):
                self.assertEqual(request(path)[0], 200)
        for path in ("/static/app.js", "/api/health", "/api/state", "/api/native-config"):
            self.assertEqual(self.api(path, extra_headers=host)[0], 401)
        self.assertEqual(self.api("/api/write", {}, host)[0], 401)
        self.assertEqual(self.api("/api/login", login, host)[0], 403)
        self.assertEqual(self.api("/api/login", login, {**origin, "Origin": "https://other.test"})[0], 403)
        status, headers, _ = request("/api/login", {**login, "password": "wrong"}, origin)
        self.assertEqual(status, 401)
        self.assertNotIn("Set-Cookie", headers)
        status, headers, _ = request("/api/login", login, origin)
        self.assertEqual(status, 200)
        cookie = headers["Set-Cookie"]
        for flag in ("HttpOnly", "Secure", "SameSite=Strict", "Path=/"):
            self.assertIn(flag, cookie)
        session = {**host, "Cookie": cookie.split(";", 1)[0]}
        self.assertEqual(request("/", headers=session)[0], 200)
        self.assertEqual(request("/login", headers=session)[0], 303)
        self.assertEqual(self.api("/api/state", extra_headers={**session, "Host": "other.test"})[0], 403)
        self.assertEqual(self.api("/api/read", {}, session)[0], 403)
        self.assertEqual(self.api("/api/read", {}, {**session, "Origin": "https://other.test"})[0], 403)
        self.assertTrue(self.api("/api/state", extra_headers=session)[1]["serverMode"])
        status, job = self.api("/api/read", {}, {**session, **origin})
        self.assertEqual(status, 202)
        self.app.q.join()
        self.assertEqual(self.api("/api/jobs/" + job["id"], extra_headers=session)[1]["status"], "done")
        self.assertEqual(self.api("/api/quit", {}, {**session, **origin})[0], 403)
        self.assertFalse(self.app.stop.is_set())
        status, headers, _ = request("/api/logout", {}, {**session, **origin})
        self.assertEqual(status, 200)
        self.assertIn("Max-Age=0", headers["Set-Cookie"])
        self.assertEqual(self.api("/api/state", extra_headers=session)[0], 401)
        credentials = base64.b64encode("admin:sicher:pässwort".encode()).decode()
        self.assertEqual(self.api("/api/health", extra_headers={**host, "Authorization": "Basic " + credentials})[0], 200)

    def test_server_sessions_expire_and_rotate(self):
        store = Sessions()
        with patch("app.time.monotonic", return_value=100):
            token = store.create()
            self.assertTrue(store.valid(token))
            replacement = store.create(token)
            self.assertNotEqual(token, replacement)
            self.assertFalse(store.valid(token))
        with patch("app.time.monotonic", return_value=100 + SESSION_IDLE_TIMEOUT):
            self.assertFalse(store.valid(replacement))
        with patch("app.time.monotonic", return_value=100):
            token = store.create()
        for offset in range(SESSION_IDLE_TIMEOUT - 1, SESSION_LIFETIME, SESSION_IDLE_TIMEOUT - 1):
            with patch("app.time.monotonic", return_value=100 + offset):
                self.assertTrue(store.valid(token))
        with patch("app.time.monotonic", return_value=100 + SESSION_LIFETIME):
            self.assertFalse(store.valid(token))

    def test_server_configuration_requires_credentials(self):
        from pathlib import Path
        env = {"TROVIS_USER": "admin", "TROVIS_PUBLIC_URL": "http://nas.test:8791"}
        with self.assertRaises(ValueError):
            server_configuration(env)
        secret = Path(self.temp.name) / "password"
        secret.write_text("example:password\n")
        config = server_configuration({**env, "TROVIS_PASSWORD_FILE": str(secret)})
        self.assertEqual(config["credentials"], b"admin:example:password")
        self.assertEqual(config["host"], "nas.test:8791")
        with self.assertRaises(ValueError):
            server_configuration({**env, "TROVIS_PASSWORD": "example", "TROVIS_PUBLIC_URL": "https://nas.test/app"})

    def test_local_origin_and_input_validation(self):
        self.assertEqual(
            self.api("/api/read", {}, {"Origin": "https://example.test"})[0], 403
        )
        self.assertEqual(
            self.api("/api/state", extra_headers={"Host": "example.test"})[0], 403
        )
        self.assertEqual(
            self.api("/api/read", {}, {"Content-Type": "text/plain"})[0], 415
        )
        self.execute("/api/read")
        change = self.change()
        wrong = dict(
            requestId="wrong-profile",
            expectedProfile={"mode": "proxy"},
            changes=[change],
        )
        self.assertEqual(self.api("/api/write", wrong)[1]["error"], "PROFILE_CHANGED")
        invalid = dict(change, value=999999)
        self.assertEqual(
            self.api("/api/write", dict(requestId="invalid", changes=[invalid]))[0], 400
        )
        self.assertEqual(self.app.sim.writes, 0)
        self.assertEqual(self.api("/api/history?hours=100")[0], 400)


if __name__ == "__main__":
    unittest.main()

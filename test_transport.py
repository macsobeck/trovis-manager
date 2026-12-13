import unittest

from modbus import ModbusClient, ModbusConnectionError, ModbusException, ModbusTimeout
from simulator import Simulator


def fixture_point(kind, address, raw, writable):
    return {
        "id": f"{kind}.{address}",
        "de": "Test",
        "en": "Test",
        "address": address,
        "kind": kind,
        "write": writable,
        "unit": "",
        "scale": 1,
        "group": "settings",
        "demoRaw": raw,
    }


class WireTests(unittest.TestCase):
    def setUp(self):
        profile = {
            "identity": {"model": {"address": 0, "raw": 5573}},
            "points": [
                fixture_point("holding", 10, 123, True),
                fixture_point("holding", 11, 65436, False),
            ]
            + [fixture_point("coil", n, n % 2, True) for n in range(10)],
        }
        self.sim = Simulator(profile, delay=1).start()
        self.addCleanup(self.sim.close)
        self.client = ModbusClient("127.0.0.1", self.sim.port, 1, 0.35)
        self.addCleanup(self.client.close)

    def test_100_complete_wire_reads(self):
        for _ in range(100):
            self.assertEqual(self.client.read("holding", 0, 1), [5573])
            self.assertEqual(self.client.read("holding", 10, 2), [123, 65436])
            self.assertEqual(self.client.read("coil", 0, 10), [0, 1] * 5)
        self.assertEqual(self.sim.requests, 300)
        self.assertEqual(self.client.connects, 1)

    def test_write_and_readback_both_types(self):
        for kind, address, target in [("holding", 10, 65000), ("coil", 8, 1)]:
            old = self.client.read(kind, address, 1)[0]
            self.client.write(kind, address, target)
            self.assertEqual(self.client.read(kind, address, 1), [target])
            self.client.write(kind, address, old)
            self.assertEqual(self.client.read(kind, address, 1), [old])
        self.assertEqual(self.sim.writes, 4)

    def test_fragmented_header_and_payload(self):
        self.sim.fault_next("fragment")
        self.assertEqual(self.client.read("holding", 10, 2), [123, 65436])

    def test_recover_after_late_reply(self):
        self.sim.fault_next("late")
        with self.assertRaises(ModbusTimeout):
            self.client.read("holding", 10, 1)
        self.assertEqual(self.client.read("holding", 11, 1), [65436])
        self.assertEqual(self.client.connects, 2)

    def test_recover_after_disconnect_or_mismatched_response(self):
        for fault in ("disconnect", "wrong_transaction"):
            self.sim.fault_next(fault)
            with self.assertRaises(ModbusConnectionError):
                self.client.read("holding", 10, 1)
            self.assertEqual(self.client.read("holding", 0, 1), [5573])

    def test_lost_write_echo_requires_readback(self):
        self.sim.fault_next("lost_write_ack")
        self.client.read("holding", 10, 1)
        with self.assertRaises(ModbusConnectionError):
            self.client.write("holding", 10, 812)
        self.assertEqual(self.client.read("holding", 10, 1), [812])
        self.assertEqual(self.sim.writes, 1)

    def test_read_only_register_and_missing_block(self):
        with self.assertRaises(ModbusException) as ctx:
            self.client.write("holding", 0, 1)
        self.assertEqual((ctx.exception.function, ctx.exception.code), (6, 2))
        with self.assertRaises(ModbusException):
            self.client.read("holding", 1, 1)
        self.assertEqual(self.client.read("holding", 0, 1), [5573])
        self.assertEqual(self.client.connects, 1)

    def test_request_ranges_rejected_before_io(self):
        for kind, address, count in (
            ("coil", 65535, 2),
            ("holding", 0, 126),
            ("holding", -1, 1),
            ("coil", 0, 0),
        ):
            with self.assertRaises(ValueError):
                self.client.read(kind, address, count)
        with self.assertRaises(ValueError):
            self.client.write("coil", 8, 2)
        self.assertEqual(self.client.connects, 0)


if __name__ == "__main__":
    unittest.main()

import socketserver
import time
import unittest

from modbus import (
    ModbusClient, ModbusConnectionError, ModbusException, ModbusTimeout,
    RtuOverTcpClient, crc16,
)
from simulator import Simulator, _read_exact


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


class RtuPeer(socketserver.BaseRequestHandler):
    def handle(self):
        device = self.server.sim
        with device._lock:
            device.connections += 1
            device._peers.add(self.request)
        try:
            while header := _read_exact(self.request, 6):
                unit, function = header[:2]
                if function == 16:
                    count = _read_exact(self.request, 1)
                    if count is None:
                        return
                    data = _read_exact(self.request, count[0])
                    if data is None:
                        return
                    header.extend(count + data)
                checksum = _read_exact(self.request, 2)
                if checksum is None or crc16(header) != int.from_bytes(checksum, "little"):
                    return

                with device._lock:
                    device.requests += 1
                    fault = device._take_fault(function)
                    if fault == "disconnect":
                        return
                    if unit != device.unit or time.monotonic() < device._boot_until:
                        response = bytes((function | 0x80, 11))
                    else:
                        response = device._respond(header[1:])
                if fault == "lost_write_ack":
                    return
                if fault == "late" and device._closed.wait(device.delay):
                    return
                if fault == "wrong_transaction":
                    unit ^= 1
                packet = bytes((unit,)) + response
                checksum = crc16(packet) ^ (1 if fault == "bad_crc" else 0)
                packet += checksum.to_bytes(2, "little")
                if fault == "fragment":
                    for part in (packet[:1], packet[1:3], packet[3:-1], packet[-1:]):
                        self.request.sendall(part)
                        time.sleep(0.005)
                else:
                    self.request.sendall(packet * (2 if fault == "extra_frame" else 1))
        except OSError:
            return
        finally:
            with device._lock:
                device._peers.discard(self.request)


class RtuSimulator(Simulator):
    request_handler = RtuPeer

    def fault_next(self, name):
        if name in ("bad_crc", "extra_frame"):
            with self._lock:
                self._faults.append(name)
        else:
            super().fault_next(name)


class WireTests(unittest.TestCase):
    simulator_type = Simulator
    client_type = ModbusClient

    def setUp(self):
        profile = {
            "identity": {"model": {"address": 0, "raw": 5573}},
            "points": [
                fixture_point("holding", 10, 123, True),
                fixture_point("holding", 11, 65436, False),
                fixture_point("holding", 12, 0, True),
                fixture_point("holding", 13, 0, True),
            ]
            + [fixture_point("coil", n, n % 2, True) for n in range(10)],
        }
        self.sim = self.simulator_type(profile, delay=1).start()
        self.addCleanup(self.sim.close)
        self.client = self.client_type("127.0.0.1", self.sim.port, 1, 0.35)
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


class RtuWireTests(WireTests):
    simulator_type = RtuSimulator
    client_type = RtuOverTcpClient

    def test_known_crc_and_group_write(self):
        self.assertEqual(crc16(bytes.fromhex("01030000000a")), 0xCDC5)
        self.client.write_words(12, [12, 34])
        self.assertEqual(self.client.read("holding", 12, 2), [12, 34])
        self.assertEqual(self.sim.writes, 1)

    def test_invalid_crc_drops_connection(self):
        self.sim.fault_next("bad_crc")
        with self.assertRaisesRegex(ModbusConnectionError, "CRC"):
            self.client.read("holding", 10, 1)
        self.assertEqual(self.client.read("holding", 11, 1), [65436])
        self.assertEqual(self.client.connects, 2)

    def test_unsolicited_duplicate_is_discarded_before_next_read(self):
        self.sim.fault_next("extra_frame")
        self.assertEqual(self.client.read("holding", 10, 1), [123])
        self.assertEqual(self.client.read("holding", 11, 1), [65436])
        self.assertEqual(self.client.connects, 2)


if __name__ == "__main__":
    unittest.main()

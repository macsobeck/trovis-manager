"""Loopback-only Modbus TCP simulator for the configured device profile."""

import collections
import math
import socket
import socketserver
import struct
import threading
import time

from controllers import RESTART_ARM, RESTART_COMMAND, SPECIAL_FUNCTIONS, STATION_ADDRESS


def _read_exact(sock, length):
    buffer = bytearray()
    while len(buffer) < length:
        part = sock.recv(length - len(buffer))
        if not part:
            return None
        buffer.extend(part)
    return buffer


def _seed(point):
    if "demoRaw" in point:
        return int(point["demoRaw"]) & 0xFFFF
    if point["kind"] == "coil":
        return 0
    label = (point["id"] + " " + point["de"]).lower()
    value = 0
    if point["unit"] in ("°C", "K"):
        value = 20
        for token, typical in (
            ("außen", 6),
            ("aussen", 6),
            ("outdoor", 6),
            ("vorlauf", 43),
            ("rücklauf", 34),
            ("speicher", 54),
        ):
            if token in label:
                value = typical
                break
    value = max(point.get("min", value), value)
    value = min(point.get("max", value), value)
    return round(value / point["scale"]) & 0xFFFF


class _Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


class _Handler(socketserver.BaseRequestHandler):
    def handle(self):
        sim = self.server.sim
        self.request.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        with sim._lock:
            sim.connections += 1
            sim._peers.add(self.request)
        try:
            while True:
                header = _read_exact(self.request, 7)
                if header is None:
                    return
                tx, protocol, length, unit = struct.unpack(">HHHB", header)
                if protocol or not 2 <= length <= 254:
                    return
                pdu = _read_exact(self.request, length - 1)
                if pdu is None:
                    return
                with sim._lock:
                    sim.requests += 1
                    fault = sim._take_fault(pdu[0])
                    if fault == "disconnect":
                        return
                    if unit != sim.unit or time.monotonic() < sim._boot_until:
                        reply = bytes((pdu[0] | 0x80, 11))
                    else:
                        reply = sim._respond(pdu)
                if fault == "lost_write_ack":
                    return
                if fault == "late" and sim._closed.wait(sim.delay):
                    return
                if fault == "wrong_transaction":
                    tx ^= 1
                packet = struct.pack(">HHHB", tx, 0, len(reply) + 1, unit) + reply
                if fault == "fragment":
                    # Deliberately split both the MBAP header and the PDU.
                    self.request.sendall(packet[:3])
                    time.sleep(0.005)
                    self.request.sendall(packet[3:8])
                    time.sleep(0.005)
                    self.request.sendall(packet[8:])
                else:
                    self.request.sendall(packet)
        except OSError:
            return
        finally:
            with sim._lock:
                sim._peers.discard(self.request)


class Simulator:
    """Call start() and close(). fault_next(name) affects the next matching request.

    Faults: fragment, late (delay seconds), disconnect, wrong_transaction,
    lost_write_ack (apply the next write, then close without its echo).
    requests and writes count actual wire requests and successful mutations.
    """

    def __init__(self, profile, unit=1, delay=1.0):
        self.unit, self.delay = unit, delay
        self.port = None
        self.requests = self.writes = self.connections = self.restarts = 0
        self._boot_until = 0
        self._restart_armed = False
        self._mode_commands = {}
        self._mode_owners = {}
        self._data = {"holding": {}, "coil": {}}
        self._writable = set()
        self._moving = {}
        self._created = time.monotonic()
        for point in profile["points"]:
            key = point["kind"], point["address"]
            self._data[key[0]][key[1]] = _seed(point)
            if "ownership" in point:
                command, owner = point["command"], point["ownership"]
                self._mode_commands[command] = (key[1], owner)
                self._mode_owners[owner] = key[1]
                self._data["holding"][command] = 1
                self._data["coil"][owner] = 1
                self._writable.update({("holding", command), ("coil", owner)})
            if point["write"]:
                self._writable.add(key)
            elif (
                key[0] == "holding"
                and point["unit"] == "°C"
                and point["group"] in ("heating", "hotwater")
            ):
                self._moving[key] = point["scale"]
        for field in profile["identity"].values():
            raw = field["raw"]
            address = field["address"]
            self._data["holding"][address] = int(
                raw[0] if isinstance(raw, list) else raw
            )
            self._moving.pop(("holding", address), None)
            self._writable.discard(("holding", address))
        if STATION_ADDRESS in self._data["holding"]:
            self._data["holding"][STATION_ADDRESS] = unit
            self._data["holding"][SPECIAL_FUNCTIONS] = 0
            self._writable.add(("holding", SPECIAL_FUNCTIONS))
        self._lock = threading.Lock()
        self._faults = collections.deque()
        self._closed = threading.Event()
        self._peers = set()
        self._server = self._thread = None

    request_handler = _Handler

    def start(self):
        if self._server is None:
            self._closed.clear()
            self._server = _Server(("127.0.0.1", 0), self.request_handler)
            self._server.sim = self
            self.port = self._server.server_address[1]
            self._thread = threading.Thread(
                target=self._server.serve_forever,
                kwargs={"poll_interval": 0.04},
                daemon=True,
            )
            self._thread.start()
        return self

    def close(self):
        if self._server is None:
            return
        self._closed.set()
        self._server.shutdown()
        with self._lock:
            peers = list(self._peers)
        for sock in peers:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        self._server.server_close()
        self._thread.join()
        self._server = None

    def change_unit(self, unit):
        with self._lock:
            self.unit = unit
            self._data["holding"][STATION_ADDRESS] = unit

    def fault_next(self, name):
        if name not in (
            "fragment",
            "late",
            "disconnect",
            "lost_write_ack",
            "wrong_transaction",
        ):
            raise ValueError(f"Unknown simulator fault: {name}")
        with self._lock:
            self._faults.append(name)

    def _take_fault(self, function):
        if self._faults and (
            self._faults[0] != "lost_write_ack" or function in (5, 6, 16)
        ):
            return self._faults.popleft()
        return None

    def _value(self, kind, address):
        raw = self._data[kind][address]
        scale = self._moving.get((kind, address))
        if scale:
            # Start at the seed, then vary according to the simulated thermal cycle.
            raw += round(
                0.8 * math.sin((time.monotonic() - self._created) / 55) / scale
            )
        return raw & 0xFFFF

    def _respond(self, pdu):
        fc = pdu[0]
        if fc == 16:
            if len(pdu) < 6:
                return bytes((0x90, 3))
            _, start, count, byte_count = struct.unpack_from(">BHHB", pdu)
            if (
                not 1 <= count <= 123
                or len(pdu) != 6 + byte_count
                or byte_count != 2 * count
            ):
                return bytes((0x90, 3))
            addresses = range(start, start + count)
            if any(("holding", address) not in self._writable for address in addresses):
                return bytes((0x90, 2))
            self._data["holding"].update(
                zip(addresses, struct.unpack_from(f">{count}H", pdu, 6))
            )
            self.writes += 1
            return pdu[:5]
        if fc not in (1, 3, 5, 6):
            return bytes((fc | 0x80, 1))
        if len(pdu) != 5:
            return bytes((fc | 0x80, 3))
        _, address, operand = struct.unpack(">BHH", pdu)
        kind = "coil" if fc in (1, 5) else "holding"
        if fc in (5, 6):
            if (kind, address) not in self._writable:
                return bytes((fc | 0x80, 2))
            if fc == 5 and operand not in (0, 0xFF00):
                return bytes((fc | 0x80, 3))
            if fc == 6 and address == SPECIAL_FUNCTIONS:
                if operand == RESTART_ARM:
                    self._restart_armed = True
                elif operand == RESTART_COMMAND and self._restart_armed:
                    self._restart_armed = False
                    self.restarts += 1
                    self._boot_until = time.monotonic() + 0.9
                else:
                    return bytes((0x86, 3))
            if fc == 6 and address in self._mode_commands:
                if operand not in (2, 4, 5):
                    return bytes((0x86, 3))
                effective, owner = self._mode_commands[address]
                self._data["holding"][effective] = operand
                self._data["coil"][owner] = 0
            if fc == 5 and address in self._mode_owners and operand:
                self._data["holding"][self._mode_owners[address]] = 1
            self._data[kind][address] = int(operand > 0) if fc == 5 else operand
            self.writes += 1
            return pdu
        if not 1 <= operand <= (125 if fc == 3 else 2000):
            return bytes((fc | 0x80, 3))
        addresses = range(address, address + operand)
        if any(addr not in self._data[kind] for addr in addresses):
            return bytes((fc | 0x80, 2))
        if fc == 3:
            payload = struct.pack(
                f">{operand}H", *(self._value(kind, addr) for addr in addresses)
            )
        else:
            payload = bytearray((operand + 7) // 8)
            for bit, addr in enumerate(addresses):
                payload[bit // 8] |= self._data[kind][addr] << (bit % 8)
        return bytes((fc, len(payload))) + payload

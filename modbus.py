"""Synchronous Modbus TCP client. All addresses are zero-based PDU addresses."""

import math
import socket
import struct
import threading
import time


class ModbusError(Exception):
    """Base class for transport and device errors."""


class ModbusTimeout(ModbusError):
    """The peer did not complete the exchange before its deadline."""


class ModbusConnectionError(ModbusError):
    """Connection or framing failed. The stream can no longer be reused."""


class ModbusException(ModbusError):
    """A complete, matching Modbus exception response from the device."""

    def __init__(self, function, code):
        self.function = function
        self.code = code
        names = {
            1: "illegal function",
            2: "illegal address",
            3: "illegal value",
            4: "device failure",
            5: "acknowledge",
            6: "device busy",
            10: "gateway path unavailable",
            11: "target did not respond",
        }
        super().__init__(
            f"FC{function:02d}: {names.get(code, 'device exception')} (0x{code:02X})"
        )


def _integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{label} must be an integer in {low}..{high}")


class ModbusClient:
    """Owns one connection. No operation, especially a write, is retried here."""

    def __init__(self, host, port, unit, timeout):
        if not isinstance(host, str) or not host.strip():
            raise ValueError("Host is required")
        _integer(port, 1, 65535, "Port")
        _integer(unit, 1, 255, "Unit")
        if (
            not isinstance(timeout, (int, float))
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ValueError("Timeout must be finite and positive")
        self.host, self.port, self.unit, self.timeout = host, port, unit, timeout
        self.connects = 0
        self._socket = None
        self._transaction = 0
        self._lock = threading.Lock()

    def close(self):
        with self._lock:
            self._disconnect()

    def _disconnect(self):
        if self._socket is not None:
            self._socket.close()
            self._socket = None

    @staticmethod
    def _remaining(deadline):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise ModbusTimeout("Modbus request timed out")
        return remaining

    def _receive(self, size, deadline):
        data = bytearray()
        while len(data) < size:
            self._socket.settimeout(self._remaining(deadline))
            part = self._socket.recv(size - len(data))
            if not part:
                raise ModbusConnectionError(
                    "Connection closed before the response was complete"
                )
            data.extend(part)
        return data

    def _exchange(self, pdu, validate):
        # Validation is part of the locked exchange. A malformed response must
        # dispose of its socket before another caller can use that socket.
        with self._lock:
            deadline = time.monotonic() + self.timeout
            try:
                if self._socket is None:
                    self._socket = socket.create_connection(
                        (self.host, self.port), self.timeout
                    )
                    self._socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    self.connects += 1
                self._transaction = (self._transaction + 1) & 0xFFFF
                header = struct.pack(
                    ">HHHB", self._transaction, 0, len(pdu) + 1, self.unit
                )
                self._socket.settimeout(self._remaining(deadline))
                self._socket.sendall(header + pdu)
                tx, protocol, length, unit = struct.unpack(
                    ">HHHB", self._receive(7, deadline)
                )
                if (tx, protocol, unit) != (self._transaction, 0, self.unit):
                    raise ModbusConnectionError(
                        "Unexpected transaction, protocol or unit identifier"
                    )
                if not 2 <= length <= 254:
                    raise ModbusConnectionError("Invalid MBAP length")
                reply = self._receive(length - 1, deadline)
                if reply[0] == (pdu[0] | 0x80) and len(reply) == 2:
                    raise ModbusException(pdu[0], reply[1])
                if reply[0] != pdu[0]:
                    raise ModbusConnectionError("Unexpected response function")
                return validate(reply)
            except (socket.timeout, ModbusTimeout) as exc:
                self._disconnect()
                raise ModbusTimeout("Modbus request timed out") from exc
            except OSError as exc:
                self._disconnect()
                raise ModbusConnectionError(str(exc)) from exc
            except ModbusConnectionError:
                self._disconnect()
                raise

    def read(self, kind, address, count):
        if kind not in ("holding", "coil"):
            raise ValueError("Unsupported register type")
        _integer(address, 0, 65535, "Address")
        _integer(
            count, 1, min(65536 - address, 125 if kind == "holding" else 2000), "Count"
        )
        function = 3 if kind == "holding" else 1
        size = count * 2 if kind == "holding" else (count + 7) // 8

        def decode(reply):
            if len(reply) != size + 2 or reply[1] != size:
                raise ModbusConnectionError(
                    "Response byte count does not match the requested block"
                )
            if kind == "holding":
                return list(struct.unpack_from(f">{count}H", reply, 2))
            return [(reply[2 + bit // 8] >> (bit % 8)) & 1 for bit in range(count)]

        return self._exchange(struct.pack(">BHH", function, address, count), decode)

    def write(self, kind, address, raw):
        _integer(address, 0, 65535, "Address")
        if kind == "coil":
            _integer(raw, 0, 1, "Coil value")
            function, word = 5, 0xFF00 if raw else 0
        elif kind == "holding":
            _integer(raw, 0, 65535, "Raw register value")
            function, word = 6, raw
        else:
            raise ValueError("Unsupported register type")
        pdu = struct.pack(">BHH", function, address, word)

        def validate_echo(reply):
            if reply != pdu:
                raise ModbusConnectionError(
                    "Write echo does not match the requested address and value"
                )

        self._exchange(pdu, validate_echo)

    def write_words(self, address, words):
        """Set a documented consecutive register group with FC16."""
        _integer(address, 0, 65535, "Address")
        count = len(words)
        _integer(count, 1, min(65536 - address, 123), "Count")
        for word in words:
            _integer(word, 0, 65535, "Raw register value")
        echo = struct.pack(">BHH", 16, address, count)
        request = echo + bytes((count * 2,)) + struct.pack(f">{count}H", *words)

        def validate_echo(reply):
            if reply != echo:
                raise ModbusConnectionError(
                    "FC16 did not echo the start address and register count"
                )

        self._exchange(request, validate_echo)

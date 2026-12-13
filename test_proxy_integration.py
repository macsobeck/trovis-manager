"""Optional loopback integration with trovis-proxy 1.2.6.

Use Python 3.12+ with the gateway dependencies installed. Set PYTHONPATH to
the proxy checkout's src directory and run python -m unittest -v test_proxy_integration.
Both listeners, the simulated controller and the temporary config are private to the test.
"""

import asyncio
from http.client import HTTPConnection
import importlib.util
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path

from app import Handler, HttpServer
from service import DEFAULT, Service
from simulator import Simulator


LOCALHOST = "127.0.0.1"
HAS_GATEWAY = importlib.util.find_spec("trovis_gateway") is not None


def crc_bytes(data):
    crc = 65535
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
    return crc.to_bytes(2, "little")


@unittest.skipUnless(
    HAS_GATEWAY, "optional trovis-proxy checkout missing from PYTHONPATH"
)
class ProxyIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def run_chain(self, transport):
        from trovis_gateway.app import GatewayApplication
        from trovis_gateway.config import InfrastructureSettings

        with tempfile.TemporaryDirectory() as directory:
            app = Service(Path(directory) / "app")
            app.configure(dict(DEFAULT, pollSeconds=0))
            sim = Simulator(app.document, unit=247)
            upstream = None
            gateway = None
            http = None
            try:
                if transport == "modbus_tcp":
                    port = sim.start().port
                else:
                    # All request PDUs used by this profile have fixed length 5.
                    # Fragment replies to exercise the proxy's RTU stream reader.
                    async def rtu_client(reader, writer):
                        sim.connections += 1
                        try:
                            while True:
                                frame = await reader.readexactly(8)
                                if (
                                    frame[0] != sim.unit
                                    or crc_bytes(frame[:-2]) != frame[-2:]
                                ):
                                    return
                                sim.requests += 1
                                payload = frame[:1] + sim._respond(frame[1:-2])
                                response = payload + crc_bytes(payload)
                                writer.write(response[:2])
                                await writer.drain()
                                await asyncio.sleep(0.001)
                                writer.write(response[2:])
                                await writer.drain()
                        except (asyncio.IncompleteReadError, ConnectionError):
                            pass
                        finally:
                            writer.close()
                            await writer.wait_closed()

                    upstream = await asyncio.start_server(rtu_client, LOCALHOST, 0)
                    port = upstream.sockets[0].getsockname()[1]

                gateway = GatewayApplication(
                    InfrastructureSettings(
                        listen_host=LOCALHOST,
                        listen_port=0,
                        admin_host=LOCALHOST,
                        admin_port=0,
                        config_path=Path(directory) / "gateway.json",
                    )
                )
                gateway.store.upsert_profile(
                    {
                        "name": "Loopback test controller",
                        "transport": transport,
                        "host": LOCALHOST,
                        "port": port,
                        "upstream_unit_id": 247,
                        "timing": {
                            "minimum_request_interval_s": 0.005,
                            "client_burst_idle_s": 0,
                            "connect_settle_delay_s": 0,
                            "max_connection_age_s": 0,
                        },
                    }
                )
                await gateway.start()
                http = HttpServer((LOCALHOST, 0), Handler)
                http.application = app
                thread = threading.Thread(
                    target=http.serve_forever,
                    kwargs={"poll_interval": 0.025},
                    daemon=True,
                )
                thread.start()

                def api(path, body=None):
                    conn = HTTPConnection(LOCALHOST, http.server_port, timeout=5)
                    try:
                        conn.request(
                            "GET" if body is None else "POST",
                            path,
                            json.dumps(body) if body is not None else None,
                            {"Content-Type": "application/json"},
                        )
                        response = conn.getresponse()
                        value = json.load(response)
                        self.assertLess(response.status, 300, value)
                        return value
                    finally:
                        conn.close()

                def job(path, body):
                    result = api(path, body)
                    end = time.monotonic() + 10
                    while time.monotonic() < end:
                        result = api("/api/jobs/" + result["id"])
                        if result["status"] not in ("queued", "running"):
                            self.assertEqual(result["status"], "done", result)
                            return result
                        time.sleep(0.015)
                    self.fail(f"Timeout waiting for {path}")

                def exercise():
                    api(
                        "/api/profile",
                        dict(
                            DEFAULT,
                            mode="proxy",
                            host=LOCALHOST,
                            port=gateway.proxy.bound_port,
                            unit=247,
                            pollSeconds=0,
                        ),
                    )
                    results = []
                    for _ in range(2):
                        before = sim.requests
                        result = job("/api/read", {})
                        self.assertEqual(result["done"], len(app.points))
                        self.assertEqual(
                            sim.requests - before, result["metrics"]["requests"]
                        )
                        self.assertTrue(
                            all(x["state"] == "read" for x in result["results"])
                        )
                        results.append(result["metrics"])
                    pid = "rk1.room.day"
                    state = api("/api/state")
                    start = state["values"][pid]["v"]
                    for key, old, target in [
                        ("change", start, start + 0.5),
                        ("restore", start + 0.5, start),
                    ]:
                        result = job(
                            "/api/write",
                            {
                                "requestId": key,
                                "changes": [{"id": pid, "old": old, "value": target}],
                            },
                        )
                        self.assertEqual(result["results"][0]["state"], "verified")
                        self.assertEqual(api("/api/state")["values"][pid]["v"], target)
                    return results

                started = time.monotonic()
                results = await asyncio.to_thread(exercise)
                elapsed = time.monotonic() - started
                self.assertEqual(sim.writes, 2)
                self.assertEqual(sim.connections, 1)
                metrics = gateway.metrics.snapshot()
                self.assertEqual(metrics["requests"], sim.requests)
                self.assertEqual((metrics["timeouts"], metrics["retries"]), (0, 0))
                print(
                    f"{transport}: full reads {results}, {sim.requests} wire requests, "
                    f"{sim.writes} writes, {sim.connections} upstream connection, {elapsed:.3f}s"
                )
            finally:
                if http:
                    http.shutdown()
                    http.server_close()
                    thread.join()
                await asyncio.to_thread(app.close)
                if gateway:
                    await gateway.close()
                if upstream:
                    upstream.close()
                    await upstream.wait_closed()
                sim.close()

    async def test_native_modbus_tcp(self):
        await self.run_chain("modbus_tcp")

    async def test_rtu_over_tcp(self):
        await self.run_chain("rtu_over_tcp")

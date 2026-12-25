"""Local TROVIS web application. Python 3.9 or later, standard library only."""

import argparse
import base64
import binascii
import hmac
import http.client
import json
import os
import secrets
import signal
import sys
import threading
import time
import webbrowser
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import native_config
from service import BASE, Service


RELEASE = "1.1.3"
APP_ID = "trovis-web-5573"
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/static/app.css": ("app.css", "text/css; charset=utf-8"),
    "/static/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/static/native-config.js": ("native-config.js", "text/javascript; charset=utf-8"),
    "/static/logo.png": ("logo.png", "image/png"),
}


LOGIN_FILES = {
    "/login": ("login.html", "text/html; charset=utf-8"),
    "/static/login.js": ("login.js", "text/javascript; charset=utf-8"),
}
LOGIN_PUBLIC_PATHS = set(LOGIN_FILES) | {"/static/app.css", "/static/logo.png"}
SESSION_COOKIE = "trovis_session"
SESSION_LIFETIME = 12 * 60 * 60
SESSION_IDLE_TIMEOUT = 30 * 60
MAX_SESSIONS = 128


class Sessions:
    """In-memory sessions belonging to the configured server account."""

    def __init__(self):
        self.lock = threading.Lock()
        self.entries = {}

    @staticmethod
    def expired(entry, now):
        created, last_seen = entry
        return now - created >= SESSION_LIFETIME or now - last_seen >= SESSION_IDLE_TIMEOUT

    def create(self, previous=None):
        now = time.monotonic()
        with self.lock:
            self.entries = {
                token: entry for token, entry in self.entries.items()
                if token != previous and not self.expired(entry, now)
            }
            if len(self.entries) >= MAX_SESSIONS:
                self.entries.pop(next(iter(self.entries)))
            token = secrets.token_urlsafe(32)
            self.entries[token] = (now, now)
            return token

    def valid(self, token):
        if token is None:
            return False
        now = time.monotonic()
        with self.lock:
            entry = self.entries.get(token)
            if entry is None:
                return False
            if self.expired(entry, now):
                del self.entries[token]
                return False
            self.entries[token] = (entry[0], now)
            return True

    def revoke(self, token):
        with self.lock:
            self.entries.pop(token, None)


class HttpServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = sys.platform != "win32"

    def __init__(self, address, handler, *, server_config=None):
        self.server_config = server_config
        self.sessions = Sessions()
        files = {**STATIC_FILES, **LOGIN_FILES} if server_config else STATIC_FILES
        self.assets = {
            url: ((BASE / "static" / filename).read_bytes(), mime)
            for url, (filename, mime) in files.items()
        }
        super().__init__(address, handler)


class Handler(BaseHTTPRequestHandler):
    server_version = "TROVIS-local/1"

    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    def log_message(self, fmt, *args):
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)

    def send_body(self, status, body, mime, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; img-src 'self' data:",
        )
        self.end_headers()
        self.wfile.write(body)

    def reply(self, status, data, extra_headers=None):
        self.send_body(
            status,
            json.dumps(data, ensure_ascii=False, allow_nan=False).encode(),
            "application/json; charset=utf-8",
            extra_headers,
        )

    def session_token(self):
        cookies = SimpleCookie()
        try:
            cookies.load(self.headers.get("Cookie", ""))
        except CookieError:
            return None
        value = cookies.get(SESSION_COOKIE)
        return value.value if value is not None else None

    def session_cookie(self, token, lifetime=SESSION_LIFETIME):
        cookie = f"{SESSION_COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={lifetime}"
        if self.server.server_config["origin"].startswith("https://"):
            cookie += "; Secure"
        return cookie

    def asset(self, path):
        body, mime = self.server.assets[path]
        return self.send_body(200, body, mime)

    def dispatch(self, post):
        port = self.server.server_port
        host = self.headers.get("Host", "").lower()
        origin = self.headers.get("Origin")
        config = self.server.server_config
        if config is None:
            permitted = {f"127.0.0.1:{port}", f"localhost:{port}"}
            if port == 80:
                permitted.update(["127.0.0.1", "localhost"])
            if host not in permitted or (origin and origin != "http://" + host):
                return self.reply(403, {"error": "LOCAL_ORIGIN_REQUIRED"})
        else:
            if host != config["host"] or (origin and origin != config["origin"]):
                return self.reply(403, {"error": "SERVER_ORIGIN_REQUIRED"})
            path = urlsplit(self.path)
            token = self.session_token()
            session = self.server.sessions.valid(token)
            basic = valid_credentials(self.headers.get("Authorization", ""), config["credentials"])
            login_action = post and path.path in ("/api/login", "/api/logout")
            if not post and path.path in LOGIN_PUBLIC_PATHS:
                if path.path == "/login" and session:
                    return self.reply(303, {"ok": True}, {"Location": "/"})
                return self.asset(path.path)
            if not post and path.path == "/" and not session:
                return self.reply(303, {"error": "AUTHENTICATION_REQUIRED"}, {"Location": "/login"})
            if not login_action and not session and not basic:
                return self.reply(401, {"error": "AUTHENTICATION_REQUIRED"})
            if post and (login_action or session) and origin != config["origin"]:
                return self.reply(403, {"error": "SERVER_ORIGIN_REQUIRED"})
        path = urlsplit(self.path)
        app = self.server.application
        if path.path == native_config.PREFIX or path.path.startswith(
            native_config.PREFIX + "/"
        ):
            return native_config.handle(self, app, path, post)
        if post:
            if self.headers.get_content_type() != "application/json":
                return self.reply(415, {"error": "JSON_REQUIRED"})
            length = int(self.headers.get("Content-Length", "0"))
            limit = 4 * 1024 * 1024 if path.path == "/api/config/preview" else 65536
            if not 0 < length <= limit:
                return self.reply(400, {"error": "INVALID_BODY"})
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("JSON_OBJECT_REQUIRED")
            if config is not None and path.path == "/api/login":
                user, password = payload.get("username"), payload.get("password")
                if (not isinstance(user, str) or not isinstance(password, str) or ":" in user
                        or not hmac.compare_digest((user + ":" + password).encode("utf-8"), config["credentials"])):
                    return self.reply(401, {"error": "INVALID_LOGIN"})
                token = self.server.sessions.create(token)
                return self.reply(200, {"ok": True}, {"Set-Cookie": self.session_cookie(token)})
            if config is not None and path.path == "/api/logout":
                self.server.sessions.revoke(token)
                return self.reply(200, {"ok": True}, {"Set-Cookie": self.session_cookie("", 0)})
            if path.path in ("/api/read", "/api/write"):
                return self.reply(202, app.submit(path.path.rsplit("/", 1)[1], payload))
            if path.path == "/api/parameters/read":
                return self.reply(202, app.submit("parameters-read", payload))
            if path.path == "/api/jobs/clear":
                app.clear_job_list(payload)
                return self.reply(200, {"ok": True})
            if path.path in ("/api/config/files/comment", "/api/config/files/delete"):
                action = path.path.rsplit("/", 1)[1]
                return self.reply(200, app.update_config_file(action, payload))
            if path.path in (
                "/api/config/backup",
                "/api/config/preview",
                "/api/config/restore",
            ):
                return self.reply(
                    202, app.submit("config-" + path.path.rsplit("/", 1)[1], payload)
                )
            if path.path == "/api/quit":
                if config is not None:
                    return self.reply(403, {"error": "SERVER_MANAGED"})
                app.request_shutdown()
                try:
                    return self.reply(200, {"ok": True})
                finally:
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
            if path.path == "/api/data/reset":
                reset = app.reset_local_data(
                    payload.get("scope"), payload.get("confirmed")
                )
                return self.reply(200, reset)
            if path.path == "/api/device-values":
                return self.reply(200, app.set_device_selection(payload))
            if path.path == "/api/curve-style":
                return self.reply(200, app.set_curve_style(payload))
            if path.path == "/api/curve-visibility":
                return self.reply(200, app.set_curve_visibility(payload))
            actions = {
                "/api/calendars/read": "calendar-read",
                "/api/station/prepare": "station-prepare",
                "/api/station/adopt": "station-adopt",
                "/api/controller/restart": "controller-restart",
            }
            if path.path in actions:
                return self.reply(202, app.submit(actions[path.path], payload))
            if path.path == "/api/profile":
                app.configure(payload)
                return self.reply(200, {"ok": True})
            if path.path == "/api/snapshots":
                return self.reply(201, app.snapshot(payload.get("name")))
            if path.path == "/api/snapshots/delete":
                return self.reply(200, app.delete_snapshot(payload))
        else:
            if path.path == "/api/health":
                return self.reply(
                    200, {"app": APP_ID, "version": 1, "release": RELEASE}
                )
            if path.path == "/api/state":
                flags = parse_qs(path.query)
                state = app.state(
                    include_parameters=flags.get("parameters") == ["1"],
                    include_device_options=flags.get("deviceOptions") == ["1"],
                )
                state["serverMode"] = config is not None
                return self.reply(200, state)
            if path.path.startswith("/api/jobs/"):
                return self.reply(200, app.job(path.path.split("/")[-1]))
            if path.path.startswith("/api/config/files/"):
                with app.lock:
                    item = app.configuration.file(path.path.rsplit("/", 1)[1])
                stamp = item["capturedAt"][:19].replace(":", "-")
                raw = item["identity"]["firmware"]
                firmware = f"{raw // 100}.{raw % 100:02d}"
                filename = f"trovis-{item['model']}_fw{firmware}_{stamp}_{item['sourceMode']}.trovis-config.json"
                return self.send_body(
                    200,
                    json.dumps(item, indent=2, ensure_ascii=False).encode(),
                    "application/json; charset=utf-8",
                    {"Content-Disposition": f'attachment; filename="{filename}"'},
                )
            if path.path.startswith("/api/config/previews/"):
                with app.lock:
                    data = app.configuration.get_preview(path.path.rsplit("/", 1)[1])[
                        "result"
                    ]
                return self.reply(200, data)
            if path.path == "/api/history":
                hours = int(parse_qs(path.query).get("hours", ["24"])[0])
                return self.reply(200, app.history(hours))
            if path.path.startswith("/api/snapshots/"):
                return self.reply(200, app.get_snapshot(path.path.split("/")[-1]))
            if path.path in self.server.assets:
                return self.asset(path.path)
        self.reply(404, {"error": "NOT_FOUND"})

    def handle_api(self, post):
        try:
            self.dispatch(post)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        except (ValueError, TypeError) as exc:
            self.reply(400, {"error": str(exc)})
        except KeyError:
            self.reply(404, {"error": "NOT_FOUND"})
        except Exception:
            import traceback

            traceback.print_exc()
            self.reply(500, {"error": "SERVER_ERROR"})

    def do_GET(self):
        self.handle_api(False)

    def do_POST(self):
        self.handle_api(True)


def default_directory():
    if sys.platform == "win32":
        return (
            Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
            / "TrovisWeb"
        )
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "TrovisWeb"
    return (
        Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        / "trovis-web"
    )


def running_instance(port):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("GET", "/api/health")
        response = conn.getresponse()
        health = json.loads(response.read(1024)) if response.status == 200 else {}
        return health if health.get("app") == APP_ID else None
    except (OSError, ValueError, AttributeError, http.client.HTTPException):
        return None
    finally:
        conn.close()


def server_configuration(environment):
    """Require explicit credentials and a browser-visible HTTP(S) origin."""
    user = environment.get("TROVIS_USER", "")
    password = environment.get("TROVIS_PASSWORD", "")
    password_file = environment.get("TROVIS_PASSWORD_FILE")
    if password_file:
        if password:
            raise ValueError("Set only one password source")
        password = Path(password_file).read_text(encoding="utf-8").rstrip("\r\n")
    if not user or not password or ":" in user or any(ord(char) < 32 or ord(char) == 127 for char in user + password):
        raise ValueError("Set a valid TROVIS_USER and TROVIS_PASSWORD or TROVIS_PASSWORD_FILE")
    url = urlsplit(environment.get("TROVIS_PUBLIC_URL", ""))
    if (url.scheme not in ("http", "https") or not url.hostname or url.username is not None
            or url.path not in ("", "/") or url.query or url.fragment
            or any(char.isspace() for char in url.netloc)):
        raise ValueError("Set TROVIS_PUBLIC_URL to the browser-visible http(s) URL without a path")
    host = url.hostname.lower()
    if ":" in host:
        host = f"[{host}]"
    if url.port is not None and url.port != (443 if url.scheme == "https" else 80):
        host += f":{url.port}"
    return {"host": host, "origin": f"{url.scheme}://{host}",
            "credentials": (user + ":" + password).encode("utf-8")}


def valid_credentials(header, expected):
    scheme, _, encoded = header.partition(" ")
    if scheme.lower() != "basic":
        return False
    try:
        supplied = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        return False
    return hmac.compare_digest(supplied, expected)


def main():
    parser = argparse.ArgumentParser(description="TROVIS 5573-1 web monitor")
    parser.add_argument("--port", type=int, default=8791)
    parser.add_argument("--data-dir", type=Path, default=default_directory())
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--server", action="store_true", help="Run an authenticated network service")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    config = None
    if args.server:
        try:
            config = server_configuration(os.environ)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        args.no_browser = True
    url = f"http://127.0.0.1:{args.port}/"
    try:
        server = HttpServer(("0.0.0.0" if config else "127.0.0.1", args.port), Handler, server_config=config)
    except OSError:
        instance = None if config else running_instance(args.port)
        if not instance:
            parser.exit(
                1, f"Cannot open local port {args.port}. Select another with --port.\n"
            )
        if instance.get("release") != RELEASE:
            parser.exit(
                1,
                "Another version of TROVIS Web is running. Stop its local service and launch this version again.\n",
            )
        if not args.no_browser:
            webbrowser.open(url)
        print(url)
        return
    with server:
        app = server.application = Service(args.data_dir)
        app.initialize_demo_history()
        server.verbose = args.verbose
        url = config["origin"] + "/" if config else f"http://127.0.0.1:{server.server_port}/"
        if config:
            signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown, daemon=True).start())
        print(url, flush=True)
        if not args.no_browser:
            threading.Timer(0.25, lambda: webbrowser.open(url)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            app.close()


if __name__ == "__main__":
    main()

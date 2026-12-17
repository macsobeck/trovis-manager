"""Install the Linux shortcut or run the desktop window and its local service."""

import argparse
import json
import locale
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlsplit

from app import Handler, HttpServer, default_directory
from service import Service


APP_ID = "local.trovis.manager"
TITLE = "TROVIS MANAGER"
ROOT = Path(__file__).resolve().parent


def desktop_value(value):
    return value.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")


def write_entry(target, entry):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=target.parent, delete=False
    ) as file:
        staging = Path(file.name)
        file.write(entry)
    try:
        staging.chmod(0o755)
        staging.replace(target)
    finally:
        staging.unlink(missing_ok=True)


def install_icon():
    launcher = str(ROOT / "Start.sh")
    quoted_launcher = "".join("\\" + char if char in '\\$"' + chr(96) else char for char in launcher)
    command = '/bin/sh "' + desktop_value(quoted_launcher.replace("%", "%%")) + '" --desktop'
    icon = desktop_value(str(ROOT / "static" / "logo.png"))
    entry = (
        "[Desktop Entry]\n"
        "Type=Application\n"
        f"Name={TITLE}\n"
        "Comment=Monitor and configure the TROVIS heating controller\n"
        "Comment[de]=TROVIS-Heizungsregler überwachen und konfigurieren\n"
        f"Exec={command}\n"
        f"Icon={icon}\n"
        "Terminal=false\n"
        "Categories=Utility;\n"
        f"StartupWMClass={APP_ID}\n"
    )
    home = Path.home()
    data_home = Path(os.environ.get("XDG_DATA_HOME") or home / ".local" / "share")
    locations = [data_home / "applications"]
    try:
        desktop = Path(subprocess.check_output(
            ["xdg-user-dir", "DESKTOP"], text=True
        ).strip())
    except (OSError, subprocess.SubprocessError):
        desktop = home / "Desktop"
    if desktop.is_absolute() and desktop != home and desktop.is_dir():
        locations.append(desktop)

    targets = []
    for folder in dict.fromkeys(locations):
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{APP_ID}.desktop"
        write_entry(target, entry)
        targets.append(target)

    # Keep the portable entry relocatable and give it the extracted logo's path.
    portable = ROOT / f"{APP_ID}.desktop"
    if portable.is_file():
        try:
            original = portable.read_text(encoding="utf-8")
            lines = [f"Icon={icon}" if line.startswith("Icon=") else line
                     for line in original.splitlines()]
            updated = "\n".join(lines) + "\n"
            if updated != original:
                write_entry(portable, updated)
            targets.append(portable)
        except OSError:
            pass  # The application directory may be read-only.

    if shutil.which("gio"):
        for target in targets:
            if target.parent in (desktop, ROOT):
                subprocess.run(
                    ["gio", "set", str(target), "metadata::trusted", "true"],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
                )
        # File managers supporting per-file icons can also decorate Start.sh.
        subprocess.run(
            ["gio", "set", launcher, "metadata::custom-icon",
             (ROOT / "static" / "logo.png").as_uri()],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        )
    return targets


def run_desktop(args):
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("WebKit2", "4.1")
    from gi.repository import Gio, GLib, Gtk, WebKit2

    class TrovisApplication(Gtk.Application):
        def __init__(self):
            super().__init__(application_id=APP_ID)
            self.window = None
            self.server = None
            self.service = None
            self.url = None
            self.stopping = False
            self.exit_status = 0
            self.german = (locale.getlocale()[0] or "").startswith("de")
            quit_action = Gio.SimpleAction.new("quit", None)
            quit_action.connect("activate", lambda *_: self.stop_service())
            self.add_action(quit_action)
            self.set_accels_for_action("app.quit", ["<Primary>q", "<Primary>w"])

        def local(self, german, english):
            return german if self.german else english

        def do_activate(self):
            if self.window:
                self.window.present()
                return
            try:
                self.server = HttpServer(("127.0.0.1", args.port), Handler)
                self.service = self.server.application = Service(args.data_dir)
                self.service.initialize_demo_history()
                self.url = f"http://127.0.0.1:{self.server.server_port}/"
                self.create_window()
            except Exception as error:
                if self.service:
                    self.service.close()
                if self.server:
                    self.server.server_close()
                self.exit_status = 1
                dialog = Gtk.MessageDialog(
                    transient_for=self.window, modal=True,
                    message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.CLOSE,
                    text=self.local("TROVIS MANAGER konnte nicht starten.", "TROVIS MANAGER could not start."),
                )
                dialog.format_secondary_text(str(error))
                dialog.run()
                dialog.destroy()
                self.quit()
                return

            threading.Thread(target=self.serve, name="trovis-http").start()
            for signum in (signal.SIGINT, signal.SIGTERM):
                GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signum, self.stop_from_signal)
            print(self.url, flush=True)
            self.window.show_all()
            self.web.load_uri(self.url)

        def create_window(self):
            messages = WebKit2.UserContentManager()
            messages.connect("script-message-received::trovisWindow", self.window_message)
            messages.register_script_message_handler("trovisWindow")
            self.web = WebKit2.WebView.new_with_user_content_manager(messages)
            self.web.connect("decide-policy", self.decide_policy)
            self.web.connect("notify::title", self.update_title)
            self.web.get_context().connect("download-started", self.download_started)
            self.window = Gtk.ApplicationWindow(application=self, title=TITLE)
            self.window.set_default_size(1190, 820)
            self.window.set_icon_from_file(str(ROOT / "static" / "logo.png"))
            self.window.connect("delete-event", self.stop_service)
            self.window.add(self.web)

        def update_title(self, view, *_):
            if not self.stopping:
                self.window.set_title(view.get_title() or TITLE)

        def decide_policy(self, _view, decision, kind):
            if kind in (WebKit2.PolicyDecisionType.NAVIGATION_ACTION, WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION):
                address = urlsplit(decision.get_navigation_action().get_request().get_uri())
                if address.scheme != "http" or address.netloc != urlsplit(self.url).netloc:
                    decision.ignore()
                    return True
            return False

        def window_message(self, _manager, result):
            try:
                message = json.loads(result.get_js_value().to_json(0))
            except (TypeError, ValueError):
                return
            if isinstance(message, dict):
                self.german = message.get("language") == "de"
                if message.get("action") == "close":
                    self.stop_service()

        def download_started(self, _context, download):
            download.connect("decide-destination", self.save_download)

        def save_download(self, download, suggested_name):
            dialog = Gtk.FileChooserNative.new(
                self.local("Sicherung speichern", "Save backup"), self.window,
                Gtk.FileChooserAction.SAVE, self.local("Speichern", "Save"), None,
            )
            dialog.set_current_name(Path(suggested_name).name)
            dialog.set_do_overwrite_confirmation(True)
            if dialog.run() == Gtk.ResponseType.ACCEPT:
                download.set_allow_overwrite(True)
                download.set_destination(Path(dialog.get_filename()).as_uri())
            else:
                download.cancel()
            dialog.destroy()
            return True

        def serve(self):
            try:
                self.server.serve_forever(poll_interval=0.1)
            finally:
                self.server.server_close()
                self.service.close()
                GLib.idle_add(self.quit)

        def stop_from_signal(self):
            self.stop_service()
            return GLib.SOURCE_REMOVE

        def stop_service(self, *_):
            if self.service and not self.stopping:
                self.stopping = True
                status = self.local("Dienst wird beendet …", "Stopping service …")
                self.window.set_title(f"{TITLE} · {status}")
                self.web.destroy()
                message = Gtk.Label(label=status)
                self.window.add(message)
                message.show()
                self.service.request_shutdown(finish_current=True)
                threading.Thread(target=self.server.shutdown, name="trovis-shutdown").start()
            # Hold the window until the server and any in-flight device job are finished.
            return True

    GLib.set_prgname(APP_ID)
    application = TrovisApplication()
    status = application.run([TITLE])
    return application.exit_status or status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--install-icon", action="store_true")
    mode.add_argument("--desktop", action="store_true")
    parser.add_argument("--port", type=int, default=8791)
    parser.add_argument("--data-dir", type=Path, default=default_directory())
    args = parser.parse_args()
    if args.install_icon:
        for target in install_icon():
            print(target)
        return 0
    try:
        try:
            install_icon()
        except OSError as error:
            print(f"TROVIS MANAGER: {error}", file=sys.stderr)
        return run_desktop(args)
    except (ImportError, ValueError) as error:
        print(
            "Desktopstart erfordert PyGObject, GTK 3 und WebKitGTK 4.1.\n"
            "Linux desktop mode requires PyGObject, GTK 3 and WebKitGTK 4.1.\n"
            f"{error}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())

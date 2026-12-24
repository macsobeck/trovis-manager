"""Build a portable Linux archive that uses the system Python."""

import argparse
from gzip import GzipFile
from io import BytesIO
from pathlib import Path
from tarfile import TarInfo, open as tar_open

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent
APP_FILES = (
    "app.py", "service.py", "modbus.py", "simulator.py", "controllers.py",
    "profile.json", "profile_214.json", "read_twice.py", "registers.py",
    "configuration.py", "config_catalog.json", "config_catalog_214.json",
    "schedule_rules.py", "native_config.py", "README.md", "README.de.md", "COVERAGE.md",
    "PROFILE.md", "TESTS.md", "LICENSE",
    "docs/images/overview-de-v1.1.2.png", "docs/images/overview-en-v1.1.2.png",
    "docs/images/parameters-de.png", "docs/images/parameters-en.png",
    "docs/images/connection-en.png", "docs/images/connection-de.png",
    "static/app.css", "static/app.js", "static/index.html", "static/login.html", "static/login.js", "static/logo.png",
    "static/native-config.js",
)


def build():
    files = {name: SOURCE / name for name in APP_FILES}
    files["Start.sh"] = HERE / "Start.sh"
    files["desktop.py"] = HERE / "desktop.py"
    files["local.trovis.manager.desktop"] = HERE / "local.trovis.manager.desktop"
    result = BytesIO()
    with GzipFile(filename="", fileobj=result, mode="wb", mtime=0) as compressed:
        with tar_open(fileobj=compressed, mode="w") as archive:
            for name, path in sorted(files.items()):
                data = path.read_bytes()
                entry = TarInfo("TROVIS-Web/" + name)
                entry.mode = 0o755 if name == "Start.sh" or name.endswith(".desktop") else 0o644
                entry.size = len(data)
                archive.addfile(entry, BytesIO(data))
    return result.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("TROVIS-Web-Linux.tar.gz"))
    args = parser.parse_args()
    args.output.write_bytes(build())


if __name__ == "__main__":
    main()

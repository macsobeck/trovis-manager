"""Build a portable Docker distribution from the current source checkout."""

import argparse
from gzip import GzipFile
from io import BytesIO
from pathlib import Path
from tarfile import TarInfo, open as tar_open

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    "Dockerfile", "compose.yaml", ".env.example", ".dockerignore", ".gitignore",
    "app.py", "service.py", "configuration.py", "controllers.py", "modbus.py",
    "native_config.py", "registers.py", "schedule_rules.py", "simulator.py",
    "profile.json", "profile_214.json", "config_catalog.json", "config_catalog_214.json",
    "README.md", "README.de.md", "PROFILE.md", "COVERAGE.md", "TESTS.md", "LICENSE",
    "read_twice.py", "packaging/docker/build.py", "packaging/docker/healthcheck.py",
    "static/app.css", "static/app.js", "static/index.html", "static/login.html", "static/login.js", "static/logo.png", "static/native-config.js",
    "docs/images/overview-de-v1.1.2.png", "docs/images/overview-en-v1.1.2.png",
    "docs/images/parameters-de.png", "docs/images/parameters-en.png",
    "docs/images/connection-en.png", "docs/images/connection-de.png",
)


def build():
    result = BytesIO()
    with GzipFile(filename="", fileobj=result, mode="wb", mtime=0) as compressed:
        with tar_open(fileobj=compressed, mode="w") as archive:
            for name in sorted(FILES):
                data = (ROOT / name).read_bytes()
                member = TarInfo("TROVIS-Web/" + name)
                member.mode = 0o644
                member.size = len(data)
                archive.addfile(member, BytesIO(data))
    return result.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("TROVIS-Web-v1.1.2-Docker.tar.gz"))
    args = parser.parse_args()
    args.output.write_bytes(build())


if __name__ == "__main__":
    main()

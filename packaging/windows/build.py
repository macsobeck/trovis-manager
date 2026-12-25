"""Build a portable Windows AMD64 release from the current source checkout."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent
RUNTIME = "python-3.14.11-embed-amd64.zip"
BASE_URL = "https://www.python.org/ftp/python/3.14.11/"
SBOM = RUNTIME + ".spdx.json"
NOTICES = "PYTHON-LICENSE-AND-THIRD-PARTY.rst"
INPUTS = {
    RUNTIME: (BASE_URL + RUNTIME,
              "52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964"),
    SBOM: (BASE_URL + SBOM,
           "7183fc1df472e219e802993ea8d0bd71349e9abda58e4af4cee200f8d4c5b40a"),
    NOTICES: ("https://raw.githubusercontent.com/python/cpython/v3.14.11/Doc/license.rst",
              "8a7329b25131f64b2bea284155f0824876b1af9f4a2f970e6335751d97dfa6dd"),
}
APP = (
    "app.py", "modbus.py", "profile.json", "PROFILE.md", "read_twice.py",
    "service.py", "simulator.py", "static/app.css", "static/app.js", "static/index.html", "static/login.html", "static/login.js",
    "registers.py", "configuration.py", "config_catalog.json", "schedule_rules.py",
    "controllers.py", "profile_214.json", "config_catalog_214.json", "native_config.py",
    "static/native-config.js", "static/logo.png", "COVERAGE.md", "README.md", "README.de.md",
    "TESTS.md", "LICENSE",
    "docs/images/overview-de-v1.1.2.png", "docs/images/overview-en-v1.1.2.png",
    "docs/images/parameters-de.png", "docs/images/parameters-en.png",
    "docs/images/connection-en.png", "docs/images/connection-de.png",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def get_inputs(cache, offline):
    files = {}
    cache.mkdir(parents=True, exist_ok=True)
    for name, (url, digest) in INPUTS.items():
        path = cache / name
        if path.is_file():
            data = path.read_bytes()
        else:
            require(not offline, "Missing from offline cache: " + name)
            with urlopen(url, timeout=90) as response:
                data = response.read()
        require(sha256(data).hexdigest() == digest, "SHA-256 mismatch: " + name)
        if not path.exists():
            path.write_bytes(data)
        files[name] = data
    cpython = next(p for p in json.loads(files[SBOM])["packages"] if p["name"] == "CPython")
    require(any(c["algorithm"] == "SHA256" and c["checksumValue"] == INPUTS[RUNTIME][1]
                for c in cpython["checksums"]), "SPDX runtime digest mismatch")
    return files


def windows_text(filename, encoding):
    return (HERE / filename).read_text(encoding="utf-8").replace("\n", "\r\n").encode(encoding)


def collect(files):
    entries = {"app/" + name: (SOURCE / name).read_bytes() for name in APP}
    entries["Start.cmd"] = windows_text("Start.cmd", "ascii")
    launcher = (HERE / "Launcher.exe").read_bytes()
    offset = struct.unpack_from("<I", launcher, 0x3c)[0]
    require(launcher[:2] == b"MZ" and launcher[offset:offset+4] == b"PE\0\0" and
            struct.unpack_from("<H", launcher, offset + 4)[0] == 0x8664 and
            b".rsrc\0" in launcher, "Invalid icon launcher")
    entries["TROVIS MANAGER.exe"] = launcher
    entries["README.txt"] = windows_text("README.txt", "utf-8-sig")
    for name in [SBOM, NOTICES]:
        entries["licenses/" + name] = files[name]
    with ZipFile(BytesIO(files[RUNTIME])) as official:
        require(official.testzip() is None, "Damaged official runtime archive")
        for name in official.namelist():
            data = official.read(name)
            if name == "python314._pth":
                data = data.replace(b".\r\n", b".\r\n..\\app\r\n", 1)
                paths = [p for p in data.decode().splitlines() if p and not p.startswith("#")]
                require(paths == ["python314.zip", ".", "..\\app"], "Unexpected embedded import paths")
            elif name.lower().endswith((".exe", ".dll", ".pyd")):
                off = struct.unpack_from("<I", data, 0x3c)[0]
                require(data[:2] == b"MZ" and data[off:off+4] == b"PE\0\0" and
                        struct.unpack_from("<H", data, off+4)[0] == 0x8664 and
                        struct.unpack_from("<H", data, off+24)[0] == 0x20b,
                        "Unexpected binary architecture: " + name)
            entries["runtime/" + name] = data
    with ZipFile(BytesIO(entries["runtime/python314.zip"])) as lib:
        wrappers = {"sqlite3/__init__.pyc", "sqlite3/dbapi2.pyc", "http/server.pyc", "webbrowser.pyc"}
        require(lib.testzip() is None and wrappers.issubset(lib.namelist()), "Invalid embedded stdlib")
    require(b"sqlite3.dll" in entries["runtime/_sqlite3.pyd"].lower() and
            bool(entries["runtime/sqlite3.dll"]), "Missing SQLite dependency")
    require(b'"%~dp0runtime\\python.exe" -B "%~dp0app\\app.py"' in entries["Start.cmd"],
            "Launcher does not use bundled runtime")
    return entries


def build(entries):
    result = BytesIO()
    with ZipFile(result, "w") as archive:
        for name, payload in sorted(entries.items()):
            item = ZipInfo("TROVIS-Web/" + name, date_time=(2026, 12, 8, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            item.compress_type = ZIP_DEFLATED
            archive.writestr(item, payload)
    with ZipFile(result) as check:
        require(check.testzip() is None, "Damaged output ZIP")
        for name, payload in entries.items():
            require(check.read("TROVIS-Web/" + name) == payload, "Output mismatch: " + name)
    return result.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("windows-build-cache"))
    parser.add_argument("--output", type=Path, default=Path("TROVIS-Web-v1.1.3-Windows-x64.zip"))
    parser.add_argument("--offline", action="store_true", help="Use verified local inputs only")
    args = parser.parse_args()
    data = build(collect(get_inputs(args.cache, args.offline)))
    args.output.write_bytes(data)
    print(sha256(data).hexdigest(), args.output)


if __name__ == "__main__":
    main()

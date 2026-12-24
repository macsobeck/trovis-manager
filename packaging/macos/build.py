"""Build a relocatable universal2 .app using the verified official CPython macOS package.

Requires macOS, Xcode Command Line Tools and Python 3.9+ on the build machine.
Download https://www.python.org/ftp/python/3.14.11/python-3.14.11-macos11.pkg
Run: python3 packaging/macos/build.py python-3.14.11-macos11.pkg TROVIS-Web-v1.1.2-macOS.zip
The installer is unpacked as data. It is never executed or installed.
"""
import argparse
import hashlib
import plistlib
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SHA256 = "ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9"
PY_PREFIX = "/Library/Frameworks/Python.framework/Versions/3.14/"
ARCH = ["-arch", "arm64", "-arch", "x86_64", "-mmacosx-version-min=11.0"]
EXTENSIONS = set("""
    _bisect _blake2 _bz2 _codecs_cn _codecs_hk _codecs_iso2022 _codecs_jp _codecs_kr
    _codecs_tw _csv _ctypes _decimal _hashlib _heapq _hmac _json _lzma _md5
    _multibytecodec _opcode _pickle _posixsubprocess _queue _random _scproxy _sha1
    _sha2 _sha3 _socket _sqlite3 _ssl _struct _uuid _zoneinfo array binascii fcntl
    grp math mmap pyexpat select termios unicodedata zlib
""".split())


def run(*args):
    subprocess.run(args, check=True)


def sign(path):
    run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)


def library(source, destination, install_name=None):
    shutil.copyfile(source, destination)
    deps = subprocess.check_output(["otool", "-arch", "arm64", "-L", source], text=True)
    edits = ["-id", "@rpath/" + install_name] if install_name else []
    for line in deps.splitlines()[1:]:
        name = line.strip().split(" (compatibility", 1)[0]
        if name.startswith(PY_PREFIX) and name.split("/")[-1] != source.name:
            edits.extend(["-change", name, "@loader_path/" + Path(name).name])
        elif not name.startswith((PY_PREFIX, "/usr/lib/", "/System/Library/")):
            raise RuntimeError(f"Unresolved dependency in {source.name}: {name}")
    if edits:
        run("install_name_tool", *edits, destination)
    run("lipo", destination, "-verify_arch", "arm64", "x86_64")
    sign(destination)


def build(package, output, directory):
    if hashlib.sha256(package.read_bytes()).hexdigest() != SHA256:
        raise ValueError("The package checksum does not match the official Python 3.14.11 release")
    expanded = directory / "expanded"
    run("/usr/sbin/pkgutil", "--expand-full", package, expanded)
    python = expanded / "Python_Framework.pkg/Payload/Versions/3.14"
    stdlib = python / "lib/python3.14"
    bundle = directory / "TROVIS Web.app"
    contents = bundle / "Contents"
    resources = contents / "Resources"
    frameworks = contents / "Frameworks"
    helpers = contents / "Helpers"
    macos = contents / "MacOS"
    app = resources / "app"
    notices = resources / "Licenses"
    for folder in (macos, helpers, frameworks, app, notices):
        folder.mkdir(parents=True)

    shutil.copy2(ROOT / "LICENSE", notices / "TROVIS-MANAGER.txt")
    shutil.copy2(stdlib / "LICENSE.txt", notices / "Python.txt")
    shutil.copy2(expanded / "Resources/License.rtf", notices / "Python-distribution.rtf")
    shutil.copy2(expanded / "Python_Documentation.pkg/Payload/license.html", notices / "Third-party.html")
    for name in ("app.py", "service.py", "modbus.py", "simulator.py", "controllers.py",
                 "profile.json", "profile_214.json", "PROFILE.md", "registers.py", "configuration.py",
                 "config_catalog.json", "config_catalog_214.json", "schedule_rules.py", "native_config.py",
                 "COVERAGE.md", "README.md", "README.de.md", "TESTS.md", "LICENSE"):
        shutil.copy2(ROOT / name, app / name)
    shutil.copytree(ROOT / "static", app / "static")
    shutil.copytree(ROOT / "docs" / "images", app / "docs" / "images")
    iconset = directory / "Trovis.iconset"
    iconset.mkdir()
    for edge in (16, 32, 128, 256, 512):
        for density in (1, 2):
            suffix = "@2x" if density == 2 else ""
            path = iconset / f"icon_{edge}x{edge}{suffix}.png"
            pixels = str(edge * density)
            run("/usr/bin/sips", "-z", pixels, pixels, ROOT / "static/logo.png", "--out", path)
    run("/usr/bin/iconutil", "-c", "icns", iconset, "-o", resources / "Trovis.icns")
    exclude = {"test", "tests", "__pycache__", "ensurepip", "tkinter", "idlelib", "unittest",
               "site-packages", "turtledemo", "venv", "lib2to3"}
    # Stored members allow the interpreter to start before loading the zlib extension.
    with zipfile.ZipFile(resources / "python314.zip", "w", zipfile.ZIP_STORED) as archive:
        for path in sorted(stdlib.rglob("*.py")):
            relative = path.relative_to(stdlib)
            if not exclude.intersection(relative.parts):
                archive.write(path, relative.as_posix())
    library(python / "Python", frameworks / "libpython3.14.dylib", "libpython3.14.dylib")
    for name in ("libssl.3.dylib", "libcrypto.3.dylib"):
        library(python / "lib" / name, frameworks / name, name)
    for so in sorted((stdlib / "lib-dynload").glob("*.so")):
        if so.name.split(".")[0] in EXTENSIONS:
            library(so, frameworks / so.name)
    backend = helpers / "TrovisService"
    run("clang", *ARCH, "-I", python / "include/python3.14", HERE / "Service.c",
        "-L", frameworks, "-lpython3.14", "-Wl,-rpath,@executable_path/../Frameworks", "-o", backend)
    sign(backend)
    run("clang", *ARCH, "-fobjc-arc", "-framework", "AppKit", "-framework", "WebKit",
        HERE / "Launcher.m", "-o", macos / "TROVIS Web")
    plist = {"CFBundleName": "TROVIS Web", "CFBundleDisplayName": "TROVIS Web",
             "CFBundleIdentifier": "local.trovis.webmonitor", "CFBundleExecutable": "TROVIS Web",
             "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.1.2", "CFBundleVersion": "27",
             "CFBundleIconFile": "Trovis.icns",
             "LSMinimumSystemVersion": "11.0", "NSHighResolutionCapable": True}
    (contents / "Info.plist").write_bytes(plistlib.dumps(plist))
    sign(bundle)
    run("codesign", "--verify", "--deep", "--strict", bundle)
    run("/usr/bin/ditto", "-c", "-k", "--norsrc", "--keepParent", bundle, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scratch", type=Path, help="Parent for disposable build files")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=args.scratch) as tmp:
        build(args.package.resolve(), args.output.resolve(), Path(tmp))

# Portable Windows x64 build

From the project root, run the following command using Python 3.9 or later.

```sh
python3 packaging/windows/build.py
```

On Windows, use `py -3` in place of `python3`. The output is `TROVIS-Web-v1.0.4-Windows-x64.zip` in the current directory. The first run downloads the official CPython 3.14.11 embedded AMD64 runtime, the corresponding python.org SPDX manifest and the tagged CPython third-party notices. Their pinned HTTPS URLs and SHA-256 digests are recorded in `build.py`. With a populated cache the build works offline.

```sh
python3 packaging/windows/build.py --cache windows-build-cache --offline --output TROVIS-Web-v1.0.4-Windows-x64.zip
```

The archive includes the icon-bearing native starter `TROVIS MANAGER.exe`, which opens the bundled `Start.cmd` using the Windows Shell. The prebuilt `Launcher.exe` is included with its C source and icon resource in this directory. To regenerate it with MinGW-w64, run the following commands from `packaging/windows`.

```sh
x86_64-w64-mingw32-windres Launcher.rc -O coff -o Launcher.res
x86_64-w64-mingw32-gcc -O2 -s -municode -mwindows -Wl,--no-insert-timestamp Launcher.c Launcher.res -o Launcher.exe -lshell32 -luser32
```

`Trovis.ico` contains six PNG sizes of the project's `static/logo.png`. The archive uses sorted paths, fixed timestamps and fixed permissions. The same source bytes, cached inputs, Python and zlib produce the same archive bytes. For a repeatable checkout, preserve the line endings of the application source. The build normalizes `Start.cmd` and the user instructions to Windows line endings.

The runtime comes from [the official Python 3.14.11 release](https://www.python.org/downloads/release/python-31411/). Its SHA-256 digest is `52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964`. The embedded Python configuration `runtime/python314._pth` retains `python314.zip` and the DLL directory and adds `..\app` for local imports. The entry point in `Start.cmd` calls `"%~dp0runtime\python.exe" -B "%~dp0app\app.py"` relative to the launcher. No installation or package manager is required on the target machine.

The builder checks input hashes, the SPDX runtime hash, AMD64 PE headers, SQLite and standard-library components, the launcher and ZIP integrity. Native Windows execution requires a Windows test host.

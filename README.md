# TROVIS MANAGER – Modbus software for SAMSON TROVIS 5573 and 5573-1 · v1.1.2

English | [Deutsch](README.de.md)

**[TROVIS MANAGER project website](https://macsobeck.github.io/trovis-manager/)**

TROVIS MANAGER is a substitute for the MS Windows application TROVIS-VIEW. It is a local, open-source application (GPLv3) for monitoring and configuring SAMSON TROVIS heating and district heating controllers via Modbus. It supports **SAMSON TROVIS 5573-1 with firmware 3.08–3.11** and **TROVIS 5573 with firmware 2.10–2.19**, both with system code **2.1**. The browser-based interface is available in English and German. TROVIS MANAGER is distributed as desktop applications for macOS, Windows and Linux and as an **authenticated Docker image for ARM64 and AMD64 with username and password protection**.

Use of TROVIS MANAGER is at your own discretion.

[Download TROVIS MANAGER for macOS, Windows, Linux or Docker](https://github.com/macsobeck/trovis-manager/tree/main/dist)

> **What’s new in 1.1.2**
>
> - Collapse the device readings panel to the right to give the charts more room.
> - Tap a chart on touchscreens to display readings at the selected time.
> - A secondary chart with one visible series uses the series name as its title. The German labels consistently use Verstärkungsfaktor Kp.
> - The HC1 control output (HR40107) is displayed in percent and selected by default.
> - Delayed outdoor temperature compensation (HR40118) uses 0.2–6.0 K/h in 0.1 K/h steps on firmware 3.08–3.11. The CO1 F02 description explains weather compensation.

## Key features

- Local graphical interface and browser access on macOS, Windows and Linux.
- Authenticated Docker service for ARM64 and AMD64 with persistent data and Docker Compose.
- Controller access via Modbus TCP through a TROVIS Modbus Proxy, direct RTU-over-TCP through a transparent TCP-to-RS485 adapter, or an internal simulator.
- Configurable overview with live readings, register references, temperature and measurement histories, and individual chart colors and line patterns.
- Read and edit supported controller parameters, weekly programs, public holidays and vacation periods, operating modes and thermal disinfection settings.
- Configuration backups in JSON, restore previews with readback verification, and archiving of original TROVIS-VIEW configuration files.
- Persistent connection profiles, local SQLite measurement history, reading snapshots for comparison, and device job diagnostics.
- Verified repeated reads, safe recovery after transport failures, and queued device access.

## Why TROVIS MANAGER?

The project originated from the need to manage a SAMSON TROVIS heating controller on macOS and to improve the reliability of repeated Modbus reads. In the original setup, TROVIS-VIEW on Windows could complete a first read, while subsequent reads could fail until the application was restarted.

For the supported controller profiles, TROVIS MANAGER offers a cross-platform alternative to TROVIS-VIEW for live monitoring, parameter editing and configuration backups. Its compact, bilingual interface uses a local Modbus service. It can connect through the [TROVIS Modbus Proxy](https://github.com/macsobeck/trovis-proxy) ([project website](https://macsobeck.github.io/trovis-proxy/)) or directly through a transparent RTU-over-TCP adapter. Configuration, monitoring and maintenance are available from the same interface.

### Plant overview

![TROVIS MANAGER dashboard with live readings, temperature history, fine grid lines and chart tooltip](docs/images/overview-en.png)

*Overview of a live TROVIS 5573-1 installation using Modbus TCP, with a 48-hour measurement history, fine grid lines, chart tooltip, device readings and collapsible device jobs panel.*

### Controller parameters

![TROVIS MANAGER parameter view with function blocks and associated heating circuit Rk1 input fields](docs/images/parameters-en.png)

*Heating circuit Rk1 with collapsible function blocks, associated parameters, register references and input fields.*

### Controller connection

![TROVIS MANAGER Modbus TCP connection profile for a SAMSON TROVIS heating controller](docs/images/connection-en.png)

*Connection profile with an example proxy host. Select the controller model, transport, port, unit ID, timeout and polling interval.*

## Quick start on macOS, Windows and Linux

The macOS, Windows and Linux application packages, the source archive and the Docker distribution are available in the repository's `dist/` directory. The Docker image archive can be imported into Docker, and the source archive contains the files needed to build an image.

1. **macOS** · Extract the Universal 2 package and open **TROVIS Web.app**. It includes the Python runtime for Apple Silicon and Intel and is locally signed. Apple notarization is still pending.
2. **Windows 10/11 x64** · Extract the entire Windows package and double-click **TROVIS MANAGER.exe** with the app icon. The launcher invokes `Start.cmd`.
3. **Linux** · Extract the archive and double-click **TROVIS MANAGER** (`local.trovis.manager.desktop`) or the executable `Start.sh`. The first graphical launch registers the app icon. Use `./Start.sh --browser` to launch in your default browser.
4. **Docker** · Follow the [Docker distribution](#docker-distribution) setup instructions.
5. **From source** · Install Python 3.9 or later with SQLite. Open `Start.cmd` on Windows or `Start.command` on macOS. Alternatively, run `python3 -B app.py` in the project directory (Windows `py -3 -B app.py`). The application uses only Python standard-library modules.

The macOS package and Linux app icon open a dedicated window. On macOS, **Window → Open in Browser** opens the same dashboard in your default browser. Every variant is accessible locally at [127.0.0.1:8791](http://127.0.0.1:8791/). The first launch uses the internal simulator with a labeled 48-hour simulated trend. Subsequent launches load the last saved profile. Choose the interface language in the top-right menu.

## Docker distribution

From version 1.0.7, TROVIS MANAGER is also available as the standalone multi-platform Docker image [`macsobeck/trovis-manager:1.1.2`](https://hub.docker.com/r/macsobeck/trovis-manager) for ARM64 and AMD64. Access to the web interface **requires a username and password**. It uses the same web interface and stores measurement history, configurations and backups in `monitor.sqlite3` in the Compose project directory, which is mounted as `/data`.

1. For a build from source, extract the source archive or clone the repository. For a published image, run `docker pull macsobeck/trovis-manager:1.1.2` or import `TROVIS-MANAGER-v1.1.2.tar` (AMD64) with Docker's image import function or `docker load -i TROVIS-MANAGER-v1.1.2.tar`. Place `compose.yaml` and `.env.example` in the project directory, remove `build: .` for the prepared image, and ensure that its `image:` tag matches the image tag. Copy `.env.example` to `.env`. Set `TROVIS_PUBLIC_URL` to the actual browser URL (e.g. `http://192.168.1.10:8791`). `TROVIS_USER` sets the login name.
2. Set your own strong password in `.env` under `TROVIS_PASSWORD` and protect the file with `chmod 600 .env`. Compose passes the credentials through environment variables for compatibility with NAS installations. The service also supports `TROVIS_PASSWORD_FILE` for installations using a password file.
3. The Compose file runs the container as UID/GID `1000:1000`. Ensure this user can read and write the mounted project directory and its existing database, or adjust the `user:` entry to the appropriate local UID/GID. When migrating from the previous named volume, copy the existing database to the mounted directory with the service stopped.
4. Run `docker compose up -d --build` for a source build or `docker compose up -d` for an imported image. Open the configured address and enter the username and password on the bilingual TROVIS MANAGER sign-in page.

The service requires an explicit public URL and credentials. Signing in creates a protected server-side session (30-minute inactivity timeout, twelve-hour maximum). The **Sign out** button revokes the session. API clients and the health check can continue using HTTP Basic authentication. For permanent network access use HTTPS through a reverse proxy that preserves the original `Host` header and set `TROVIS_PUBLIC_URL` to the HTTPS URL. HTTP transmits credentials without encryption; expose the direct port only for a trusted local test. The Compose file publishes port 8791 on the host. For a reverse proxy on the Docker host, change the port mapping to `127.0.0.1:8791:8791`.

Under **Connection**, enter the IP address or DNS name of the Modbus Proxy or RTU-over-TCP adapter. To use the proxy container's name, configure both containers to join the same user-defined Docker network. The manager can also connect directly through a transparent adapter. Stop the container with `docker compose stop`; closing the browser leaves the service running.

The Dockerfile can be built for ARM64 and AMD64. The Docker distribution runs without a desktop interface.

## Installation guides

### Linux desktop launcher

The Linux desktop launcher requires Python 3.9 or later with SQLite, PyGObject, GTK 3 and WebKitGTK 4.1. On Debian and Ubuntu the desktop dependencies are available as system packages.

```sh
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1
```

The first graphical launch registers the launcher with its icon in the extracted folder, the application menu and an existing desktop directory. Some file managers require **Allow Launching** on the first double-click. Use `./Start.sh --install-icon` to register the shortcuts separately, for example after moving the folder. `./Start.sh --desktop` opens the application window directly. Closing this window stops the local service once the current device job is complete. `./Start.sh --no-browser` starts the service from a terminal.

To build the Linux package from source, run `python3 packaging/linux/build.py --output TROVIS-Web-Linux.tar.gz`. The launcher uses the [Freedesktop Desktop Entry Specification](https://specifications.freedesktop.org/desktop-entry/latest-single/).

### Connecting to a controller

Under **Connection**, select the correct **Controller profile**. **Modbus TCP - Proxy** uses the proxy host and its Modbus client port. **Modbus RTU over TCP · Direct** uses the host and TCP port of a transparent TCP-to-RS485 adapter. The adapter and controller must use matching serial settings. Enter the controller unit ID and timeout in both modes. The default timeout is 10 seconds. The polling interval can be set to 0 for manual operation, or to 5–86,400 seconds. **Start reading** reads the controller identity, the 14 default data points and any additionally selected device readings.

Direct mode transfers RTU frames with CRC checks. Following a connection failure, a subsequent read attempt reopens the TCP connection when necessary. Writes still use current-value checks and readback verification. Measurement history and selected readings are stored per connection, including the transport mode. See the [Modbus Serial Line Specification](https://www.modbus.org/file/secure/modbusoverseriallegacy.pdf#page=13).

## Safety model

- The controller identity and profile are verified before configuration operations. Only supported parameters with applicable write permissions can be changed.
- The review shows the previous and proposed values. Before each write the service reads the current value and checks relevant operating limits. The stored value is read back after transmission.
- If a write acknowledgment is lost, the service determines the outcome by reading the controller. If the connection remains unavailable, the unresolved result is stored locally and checked during the next job for that controller.
- Configuration previews are checked against the current controller state. The service creates a backup before applying changes. In a partially completed job, completed and skipped parameters are individually identifiable.
- The backend serializes device access from all tabs and background polling. The desktop web service listens exclusively on IPv4 loopback. The Docker distribution checks the configured credentials and allowed URL.

See the [controller profile](PROFILE.md) and [configuration coverage](COVERAGE.md) for register evidence, write permissions and profile limits (in German). Two consecutive reads were verified on the physical controller. Hardware write verification remains pending.

## Frequently asked questions

### Which heating controllers are supported?

TROVIS 5573-1 with firmware 3.08–3.11 and TROVIS 5573 with firmware 2.10–2.19, both with system code 2.1. The register catalogs are based on firmware 3.11 and 2.14. For 3.08, 3.09 and 3.10, the manufacturer parameter assignments were compared with the 3.11 catalog and the existing functionality was tested in the simulator. The internal simulator supports both profiles.

### How do I customize the overview and charts?

Under **Overview → Device readings → Choose**, select which readings are displayed. Under **Readings above the chart**, choose and arrange four selected readings. The selection and order are stored for the connection. Each value displays its register reference, and writable parameters can be edited directly. The HC1 control output (HR40107) is selected by default and recorded as a percentage. Use the arrow next to **Choose** to collapse the readings panel. Select the **Device readings** rail to open it again.

The overview normally includes outdoor, flow, return, room and cylinder temperatures, setpoints, pump outputs and a collective alarm. The chart provides 6-, 24- and 48-hour windows. Use the legend to activate selected measured values, setpoints and pump outputs. Different units have their own scales, and pumps appear as On/Off tracks. New series begin when data collection starts. Temperatures below −60 °C or above 160 °C create gaps in the history.

Under **Overview → Curve styles**, choose a color and line pattern for each plotted series. **Default** restores the standard style of the chosen series. The settings are stored for the current connection. The chart displays fine grid lines adapted to the axis scales. Hovering over the plot shows the time and recorded values of the visible curves at the nearest measurement point. On touchscreens, tap the plot to show these readings and tap outside it to dismiss them.

### How do I read and edit controller parameters?

**Parameters → Read controller parameters** loads the system 2.1 parameter tree. Each reading shows the date and time of the last read next to its register number. Under **Configuration**, the function blocks CO1, CO4, CO5, CO6 and CO8 group their corresponding supported registers into collapsible sections. Selecting **On** immediately displays the associated parameters. Selecting **Off** hides inactive settings, while pending parameter edits remain visible for review. CO1 F12 switches between the two-point and three-point controller parameters, and CO1 F11 controls the visibility of the four-point heating curve in the heating circuit parameter branch. On TROVIS 5573-1, CO6 F10 displays the settings for WMZ1–WMZ6, including the combined WMZ1 readout mode and tariff switching selection. Changes are sent to the controller after review and confirmation. On wide displays the parameters appear in two columns. **Writable parameters only** filters to available editors.

Under **Time programs**, edit the daily schedules for heating circuit Rk1, the domestic hot water circuit and the circulation pump. Each day can contain up to three periods in 15-minute increments. **Stage change** adds the entries to the shared write review.

Under **Sensors → Operation**, choose **Auto**, **Standby**, **Day** and **Night** for heating and domestic hot water. **Auto** returns control to the controller. Under **Configuration → Domestic hot water circuit → CO4 F14**, enable or disable thermal disinfection and select its weekday, start, end, temperature and holding time.

### How do I edit public holidays and vacation periods?

Open **Parameters → System-wide settings → Public holidays** or **Vacation periods** and select **Edit**. The calendar is read directly from the controller. Up to 20 public holidays and ten vacation periods can be added, changed or deleted, with a comment such as “Christmas” or “Winter vacation”. The controller stores recurring dates as day and month.

**Preview** shows the existing and proposed entries with their dates, comments and assigned circuits. **Back** returns to editing. **Save to controller** confirms the displayed change, and the dialog shows the readback result. Comments remain associated with the dates or periods in the local app. Use **Save comments** when editing comments alone.

### How do I change the station address or restart the controller?

Under **Maintenance → Controller → Change station address**, the app first reads the current controller. Set the physical controller address through **PA6 → P01**. If the proxy uses a fixed controller address, update it there too. **Verify and apply address** checks the identity and address before applying the new address to the connection profile. The simulator changes its address during verification.

**Restart controller** submits a restart after confirmation. The service checks that the identified controller becomes reachable again. A missing write acknowledgment is shown in the device job.

### How do I back up and restore configurations?

1. **Configuration → Read configuration and create backup** reads the Modbus catalog of the selected profile from the controller and saves the device selection, the four headline readings in their chosen order, curve colors and line patterns. Once complete, choose **Download JSON** to save the `.trovis-config.json` file.
2. Under **Restore configuration**, select the JSON file and compare it with the current settings. The preview also shows whether the overview settings will be restored. After confirmation the app backs up the current state, writes eligible controller parameters and verifies them by reading them back. If only the overview differs, choose **Restore overview**. Older compatible JSON files can still be used for controller settings.
3. Under **TROVIS-VIEW configuration files**, archive original `.tro_55xx` files and download them unchanged. The app can compare the mapped settings with the controller. The complete manufacturer configuration image can be restored using the original file and TROVIS-VIEW.

The [configuration coverage document](COVERAGE.md) describes the data the app reads, directly restores and archives.

### Can I compare readings and inspect device jobs?

Under **Maintenance → Measurement comparisons**, save the last complete read as a reading snapshot. Select a **Baseline** and a **Comparison** to compare individual values. Saved snapshots can be deleted individually.

**Overview → Device jobs** lists the 50 latest jobs in a collapsible panel with a scrollable list. **Clear list** remains available when the panel is collapsed. It removes completed jobs from the display for the active connection. Ongoing jobs and write records needed for readback verification remain available.

### Where are my data stored and how can I reset them?

Measurement history, configurations, write jobs and connection profiles are stored in a local SQLite database. Simulator data and controller data are isolated by endpoint, unit ID, transport and controller profile. The rolling measurement history covers three days, with chart windows of up to 48 hours.

- macOS · `~/Library/Application Support/TrovisWeb/monitor.sqlite3`
- Windows · `%LOCALAPPDATA%\TrovisWeb\monitor.sqlite3`
- Linux · `$XDG_DATA_HOME/trovis-web/monitor.sqlite3`, by default `~/.local/share/trovis-web/monitor.sqlite3`
- Custom data directory and port · `python3 app.py --data-dir <directory> --port 8792`

Under **Maintenance → Local data (measurement history and/or configuration) → Reset data**, you may delete measurement history or all local data, including archived configurations, backups and connection settings. Both actions require confirmation. A full reset returns the service to the simulator.

### How do I stop the local service?

When launched via the Linux app icon, the window and service belong to the same application. Closing the window stops the service. When closing the macOS window, or using **Maintenance → Local data (measurement history and/or configuration) → Close interface** in a browser tab, choose whether to keep the service running or stop it. Closing a regular browser tab directly leaves the service running.

### How can I verify that consecutive reads are reliable?

Select the correct connection in the running service, then use the following read-only test in the source directory. It uses the same device queue as the browser interface and returns the job ID, point count, duration, errors and retries for each run as JSON.

```sh
python3 read_twice.py --expect-mode proxy
```

On Windows, run `py -3 read_twice.py --expect-mode proxy`. For a direct adapter use `--expect-mode rtu_over_tcp`, and for the simulator use `--expect-mode demo`. Expect two different job IDs, each with `status="done"`, 14 of 14 points with the default selection, and fresh device requests for each run. Before the first physical write test, record the initial value, test a setpoint selected by the operator, read it back and restore the initial value. See the [test report](TESTS.md).

## License

The project includes the [GNU General Public License, version 3](LICENSE) (GPLv3).

## Development assistance

TROVIS MANAGER is developed by macsobeck with assistance from OpenAI Codex for implementation, testing, documentation and release preparation.

## Development

Run the automated application and transport tests from the source directory.

```sh
python3 -B -m unittest -v
```

The optional proxy integration tests require the proxy's Python 3.12+ environment, its dependencies and the path to its `src` directory.

```sh
PYTHONPATH=/path/to/trovis-proxy/src python3 -B -m unittest -v test_proxy_integration
```

The optional browser test uses Node.js, `playwright-core` and an installed test browser.

```sh
node browser_smoke.cjs chromium
node browser_smoke.cjs firefox
node browser_smoke.cjs webkit
```

Tests use isolated simulators. The macOS paths of the original reference material are unnecessary at runtime. See the [test report and reproduction commands](TESTS.md#reproduzieren) for development details and hardware validation status.

## Repository layout

- `app.py`, `service.py` – local HTTP service and application logic.
- `modbus.py`, `registers.py`, `simulator.py` – Modbus transports, register handling and internal simulator.
- `configuration.py`, `controllers.py`, `config_catalog*.json`, `profile*.json` – supported profiles and configuration backup and restore logic.
- `static/` – responsive bilingual web interface.
- `packaging/` – macOS, Windows and Linux launchers and package build scripts.
- `docs/images/` – example application screenshots.
- `dist/` – versioned distribution packages.
- `test_*.py`, `browser_smoke.cjs` – automated tests.
- [PROFILE.md](PROFILE.md), [COVERAGE.md](COVERAGE.md), [TESTS.md](TESTS.md) – documented profiles, configuration coverage and test results.

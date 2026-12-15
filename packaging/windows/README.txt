TROVIS Web v0.9.2 · Windows 10 / 11 x64
5573-1 · FW 3.11 und / and 5573 · FW 2.14 · Anlage / system 2.1

Deutsch

1. Im Explorer „Alle extrahieren“ wählen und den Ordner TROVIS-Web öffnen.
2. Start.cmd doppelklicken. Die mitgelieferte Python-Laufzeit startet die Oberfläche im Standardbrowser. Die Adresse lautet http://127.0.0.1:8791/. Ein erneuter Start öffnet die laufende Instanz.
3. Die erste Sitzung verwendet den Simulator. Unter „Verbindung“ das Reglerprofil auswählen und den Modbus-TCP-Proxy, Port und Geräteadresse eintragen. Unter „Parameter → Reglerwerte auslesen“ die aktuellen Einstellungen laden. Änderungen prüfen, senden und das Rückleseergebnis kontrollieren.
4. Unter „Verbindung → Oberfläche schließen“ auswählen, ob der Dienst weiterlaufen oder beendet werden soll. „Daten zurücksetzen“ löscht nach Bestätigung nur den Messverlauf oder alle lokalen Daten. Messwerte und Konfiguration liegen unter %LOCALAPPDATA%\TrovisWeb.

Zweifach-Lesetest bei laufender Anwendung, in einem Terminal im entpackten TROVIS-Web-Ordner:
runtime\python.exe -B app\read_twice.py --expect-mode demo
Für den bereits ausgewählten und eingerichteten Proxy „demo“ durch „proxy“ ersetzen.

English

1. Choose “Extract All” in File Explorer and open the TROVIS-Web folder.
2. Double-click Start.cmd. The bundled Python runtime starts the service and opens http://127.0.0.1:8791/ in your default browser. Launching again opens the running instance.
3. The first session uses the simulator. Under “Connection”, select the controller profile and enter the Modbus TCP proxy, port and unit ID. Use “Parameters → Read controller parameters” to load the settings. Review and submit your changes, then check the readback result.
4. Under “Connection → Close interface”, choose whether to keep the service running or stop it. “Reset data” can clear measurement history or all local data after confirmation. Settings and history are stored under %LOCALAPPDATA%\TrovisWeb.

To run two fresh reads, open a terminal in the extracted TROVIS-Web folder with the service running:
runtime\python.exe -B app\read_twice.py --expect-mode demo
For an already configured and selected proxy, replace “demo” with “proxy”.

Konfigurationssicherung / Configuration backup

Unter „Parametersätze“ kannst du die Modbus-Konfiguration auslesen und als .trovis-config.json herunterladen. Eine spätere Wiederherstellung beginnt mit dem Vergleich am Regler und einer Bestätigung. TROVIS-VIEW-Originale (.tro_55xx) werden unverändert archiviert. Details stehen in app\COVERAGE.md.

Open “Snapshots” to read and download the Modbus configuration as .trovis-config.json. To restore, compare the file with the controller and confirm the eligible changes. TROVIS-VIEW originals (.tro_55xx) are archived byte for byte. See app\COVERAGE.md.

Laufzeit und Paketprüfung / Runtime and package checks

CPython 3.14.11, Windows embeddable AMD64 distribution:
https://www.python.org/downloads/release/python-31411/
Upstream SHA-256: 52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964

Der Hash stimmt mit python.org und dem offiziellen SPDX-Manifest überein. ZIP-Integrität, x64-Architektur, SQLite-Dateien, Startpfade und die Übereinstimmung der Anwendungsdateien mit dem Quellordner wurden geprüft. Ein Lauf auf einem echten Windows-System steht aus.

The upstream hash matched python.org and the official SPDX manifest. Checks covered ZIP integrity, x64 binaries, SQLite components, launcher and import paths, and byte equality of the packaged application files against the source tree. Execution on a Windows machine is pending.

runtime\LICENSE.txt enthält die mitgelieferten Lizenzhinweise. Unter licenses\ liegen weitere Originalhinweise und die SPDX-Komponentenliste. In runtime\python314._pth ist der lokale Anwendungsordner als Importpfad ergänzt.

The original runtime notices are in runtime\LICENSE.txt. Additional upstream notices and the SPDX component inventory are under licenses\. The runtime configuration in runtime\python314._pth adds the local application folder to the import path.

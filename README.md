# TROVIS Web · 5573-1

Lokale, zweisprachige Bedienoberfläche für **TROVIS 5573-1 · Firmware 3.11 · Anlagenkennziffer 2.1**. Die Oberfläche kann zwischen Deutsch und Englisch umgeschaltet werden.

## Schnellstart

1. **Windows 10/11 x64** · Das Windows-Paket vollständig entpacken und `Start.cmd` doppelklicken.
2. **macOS** · Das Universal-2-Paket entpacken und **TROVIS Web.app** öffnen. Das Paket enthält die Python-Laufzeit für Apple Silicon und Intel und ist lokal signiert. Eine Apple-Notarisierung steht aus.
3. **Aus dem Quellcode** · Python 3.9 oder neuer mit SQLite installieren. Im entpackten Projekt unter Windows `Start.cmd`, auf dem Mac `Start.command` öffnen. Alternativ im Projektordner `python3 -B app.py` ausführen (Windows: `py -3 -B app.py`). Es werden nur Module aus der Python-Standardbibliothek benötigt.

Der Dienst öffnet die Oberfläche unter [127.0.0.1:8791](http://127.0.0.1:8791/) im Standardbrowser. Diese Adresse lässt sich auch in einem zweiten Browser auf demselben Rechner öffnen. Der erste Start verwendet den Simulator mit einem gekennzeichneten synthetischen 48-Stunden-Verlauf. Beim nächsten Start lädt die Anwendung das zuletzt gespeicherte Profil. Über **Verbindung → Lokalen Dienst beenden** lässt sich der Dienst schließen. Das Schließen eines Tabs lässt Geräteaufträge weiterlaufen.

### Mit dem eigenen Proxy verbinden

Unter **Verbindung** den Modus **Modbus TCP · Proxy** auswählen, den Host und den Modbus-Clientport deines laufenden TROVIS-Proxys eintragen und die Geräteadresse prüfen. Voreinstellungen sind Port 7112, Unit-ID 247 und 2 Sekunden Zeitlimit. Verwende die tatsächlich eingerichteten Werte. Das Abfrageintervall kann auf 0 (manuell) oder 5 bis 86.400 Sekunden gesetzt werden. Mit **Vollständig auslesen** werden die drei Identitätswörter geprüft und alle 13 unterstützten Datenpunkte frisch gelesen.

Der Proxy übernimmt die Verbindung zum Regler und kann dahinter auch einen transparenten USR-Adapter über RTU over TCP ansprechen. Die Webanwendung verwendet zum Proxy Modbus TCP. Direktzugriff auf einen transparenten USR-Adapter gehört zur vorgesehenen zweiten Ausbaustufe.

### Lesen, Schreiben und Vergleichen

- Die Übersicht zeigt Außen-, Vorlauf-, Rücklauf-, Raum- und Speichertemperatur, Sollwerte, Pumpenausgänge und Sammelstörung. Die Zeitfenster betragen 6, 24 und 48 Stunden. Fehlende Sensorwerte und veraltete Messungen werden gekennzeichnet.
- Unter **Parameter** lassen sich die HK1-Raumsollwerte für Tag und Nacht ändern (0–40 °C in 0,5-°C-Schritten). Beim Prüfen werden bisheriger und gewünschter Wert gegenübergestellt. Vor jedem Schreibzugriff wird der Ausgangswert nochmals gelesen. Nach der Übertragung wird der gespeicherte Wert zurückgelesen.
- Bei einer verlorenen Schreibbestätigung ermittelt der Dienst den Zustand durch Lesen. Bleibt die Verbindung unterbrochen, behält er den ungeklärten Eintrag lokal und prüft ihn beim nächsten Auftrag an diesem Gerät. Kommt es bei mehreren Änderungen zu einem Konflikt, sind bereits übernommene und übersprungene Parameter einzeln erkennbar.
- Unter **Parametersätze** lässt sich der letzte vollständig gelesene Satz speichern. Nach Änderungen erneut vollständig auslesen, den zweiten Satz speichern und beide vergleichen.
- **Aufträge** zeigt die Dauer, bearbeiteten Werte, Anfragezahl, Wiederholungen, Zeitüberschreitungen und Neuverbindungen. Das Backend serialisiert alle Browser-Tabs und seine Hintergrundabfrage je Geräteverbindung.

Registerbelege, Schreibrechte und Profilgrenzen stehen im [Geräteprofil](PROFILE.md). Der Hardwaretest für die Schreibfreigabe der Anlage steht aus.

### Konfiguration sichern und später einspielen

1. **Parametersätze → Auslesen und Sicherung erstellen** liest den Modbus-Katalog mit 465 Einträgen frisch vom Regler. Nach Abschluss **JSON herunterladen** wählen und die `.trovis-config.json` ablegen.
2. Unter **Konfiguration wiederherstellen** die JSON-Datei auswählen und mit dem aktuellen Stand vergleichen. Die Vorschau zeigt Abweichungen und gesperrte Werte. Nach ausdrücklicher Bestätigung überträgt die App die freigegebenen Änderungen. Vorher speichert sie den aktuellen Stand. Danach liest sie die Werte erneut zur Kontrolle.
3. Unter **TROVIS-VIEW-Originale** kannst du `.tro_55xx` archivieren und unverändert herunterladen. Die App kann die zugeordneten Einstellungen mit dem Regler vergleichen. Das vollständige Herstellerabbild lässt sich aus der Originaldatei mit TROVIS-VIEW wiederherstellen.

Der [Konfigurationsumfang](COVERAGE.md) dokumentiert, welche Daten die App liest, direkt einspielt und als Originaldatei archiviert.

### Zweifachtest am eigenen Gerät

Im laufenden Dienst den richtigen Proxy wählen. Dann im Quellcodeordner den folgenden rein lesenden Test starten. Er nutzt dieselbe Auftragswarteschlange wie die Browseroberfläche und gibt pro Lauf Auftrags-ID, Punktzahl, Dauer, Fehler und Wiederholungen als JSON aus.

```sh
python3 read_twice.py --expect-mode proxy
```

Unter Windows lautet der Aufruf `py -3 read_twice.py --expect-mode proxy`. Für den Simulator `--expect-mode demo` verwenden. Erwartet werden zwei verschiedene Auftrags-IDs, jeweils `status="done"`, 13 von 13 Punkten und neue Geräteanfragen in jedem Durchlauf. Vor dem ersten physischen Schreibtest den Ausgangswert notieren, einen vom Betreiber gewählten Sollwert testen, zurücklesen und den Ausgangswert wiederherstellen.

### Lokale Daten

Messhistorie, Parametersätze, Schreibaufträge und Verbindungsprofil liegen in einer lokalen SQLite-Datei. Der Proxy-Datenbestand ist vom Simulator getrennt und pro Endpunkt und Unit-ID zugeordnet. Die rollende Messhistorie umfasst drei Tage, verfügbare Diagrammfenster bis zu 48 Stunden. Gespeicherte Parametersätze bleiben erhalten.

- macOS · `~/Library/Application Support/TrovisWeb/monitor.sqlite3`
- Windows · `%LOCALAPPDATA%\TrovisWeb\monitor.sqlite3`
- Abweichende Pfade und Ports · `python3 app.py --data-dir <Verzeichnis> --port 8792`

Der Webdienst lauscht ausschließlich auf IPv4-Loopback. Die macOS-Pfade der ursprünglichen Referenzmaterialien werden zur Laufzeit nicht benötigt.

## English quick start

TROVIS Web monitors a **5573-1, firmware 3.11, system configuration 2.1**. Extract the complete Windows x64 package and run `Start.cmd`, or extract and open the macOS application. For the source distribution, install Python 3.9+ with SQLite and run `python3 -B app.py` (Windows: `py -3 -B app.py`). The default browser opens at [127.0.0.1:8791](http://127.0.0.1:8791/). Select **English** in the top-right menu.

1. The first launch uses the simulator with a labeled 48-hour simulated trend. Open **Connection**, select **Modbus TCP · Proxy** and enter your actual proxy host, Modbus port, unit ID and timeout. The defaults are 7112, 247 and 2 seconds. Set polling to zero for manual operation, or to at least 5 seconds for background reads. Subsequent launches use your saved profile.
2. Select **Read all parameters** to identify the controller and read the complete set of 13 supported points. The proxy handles any downstream RTU-over-TCP connection. Direct access to a transparent USR adapter is planned separately.
3. Open **Parameters** to edit the day or night room setpoint for heating circuit 1. Review the old and new values and submit the changes. The service checks for conflicting edits and verifies each write using a fresh read. A lost write acknowledgement triggers readback and reconciliation. The original write is never silently replayed.
4. Save the last complete read under **Snapshots**. After a change, perform another full read, save a second snapshot and compare both. Jobs continue after closing a tab. Use **Connection → Quit local service** to stop the backend.
5. For a read-only two-run check against your selected proxy, run `python3 read_twice.py --expect-mode proxy` from the source directory. Use `--expect-mode demo` for the simulator. Each successful job has a new ID, a nonzero request count and 13 results.

Open **Snapshots** to read and download the configuration as JSON. Later, choose the file, review the differences and confirm the eligible changes. The service saves the current settings before applying changes and verifies the result. The same section archives original `.tro_55xx` files and previews their mapped Modbus settings. A complete manufacturer image remains available via the original file and TROVIS-VIEW. See [configuration coverage](COVERAGE.md).

Two consecutive full reads passed on the physical controller. Hardware write verification remains open. Use an operator-selected parameter for the first hardware write and restore its previous value afterward. See [test results and reproduction commands](TESTS.md).

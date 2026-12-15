# TROVIS MANAGER · v0.9.6

Lokale, zweisprachige Bedienoberfläche für **TROVIS 5573-1 mit FW 3.11** und **TROVIS 5573 mit FW 2.14**, jeweils mit Anlagenkennziffer **2.1**. Die Oberfläche kann zwischen Deutsch und Englisch umgeschaltet werden.

## Schnellstart

1. **Windows 10/11 x64** · Das Windows-Paket vollständig entpacken und `Start.cmd` doppelklicken.
2. **macOS** · Das Universal-2-Paket entpacken und **TROVIS Web.app** öffnen. Das Paket enthält die Python-Laufzeit für Apple Silicon und Intel und ist lokal signiert. Eine Apple-Notarisierung steht aus.
3. **Linux** · Das Linux-Archiv entpacken und im entpackten Ordner `./Start.sh` ausführen. Das Paket verwendet Python 3.9 oder neuer mit SQLite aus dem System.
4. **Aus dem Quellcode** · Python 3.9 oder neuer mit SQLite installieren. Im entpackten Projekt unter Windows `Start.cmd`, auf dem Mac `Start.command` öffnen. Alternativ im Projektordner `python3 -B app.py` ausführen (Windows: `py -3 -B app.py`). Es werden nur Module aus der Python-Standardbibliothek benötigt.

Das macOS-Paket öffnet ein eigenes Fenster. Über **Fenster → Im Browser öffnen** lässt sich die Oberfläche auch im Standardbrowser öffnen. Windows, Linux und die Quellversion öffnen den Standardbrowser direkt. Jede Variante ist im lokalen Browser unter [127.0.0.1:8791](http://127.0.0.1:8791/) erreichbar. Der erste Start verwendet den Simulator mit einem gekennzeichneten synthetischen 48-Stunden-Verlauf. Beim nächsten Start lädt die Anwendung das zuletzt gespeicherte Profil.

Das portable Linux-Paket lässt sich mit `python3 packaging/linux/build.py --output TROVIS-Web-Linux.tar.gz` aus dem Quellcode bauen. Ein Start ohne Browser ist mit `./Start.sh --no-browser` möglich.

### Mit dem eigenen Proxy verbinden

Unter **Verbindung** das passende **Reglerprofil** und den Modus **Modbus TCP - Proxy** auswählen, dann den Host und den Modbus-Clientport des TROVIS-Proxys eintragen und die Geräteadresse prüfen. Bestehende Profile ohne Firmwareauswahl verwenden weiterhin FW 3.11. Voreinstellungen sind Port 7112, Unit-ID 247 und 2 Sekunden Zeitlimit. Verwende die tatsächlich eingerichteten Werte. Das Abfrageintervall kann auf 0 (manuell) oder 5 bis 86.400 Sekunden gesetzt werden. Mit **Vollständig auslesen** werden die drei Identitätswörter, die 13 Standarddatenpunkte und zusätzlich ausgewählte Gerätewerte frisch gelesen.

Der Proxy übernimmt die Verbindung zum Regler und kann dahinter auch einen transparenten USR-Adapter über RTU over TCP ansprechen. Die Webanwendung verwendet zum Proxy Modbus TCP. Direktzugriff auf einen transparenten USR-Adapter gehört zur vorgesehenen zweiten Ausbaustufe.

### Lesen, Schreiben und Vergleichen

- **Gerätewerte → Gerätewerte auswählen** konfiguriert die Anzeige in der Übersicht. Die Auswahl wird für die Verbindung gespeichert. Schreibbare Werte lassen sich direkt aus der Anzeige bearbeiten.
- Die Übersicht zeigt standardmäßig Außen-, Vorlauf-, Rücklauf-, Raum- und Speichertemperatur, Sollwerte, Pumpenausgänge und Sammelstörung. Die Zeitfenster betragen 6, 24 und 48 Stunden. Jede Temperaturreihe hat eine feste Farbe und ein Linienmuster. Messwerte unter −60 °C oder über 160 °C bilden Lücken im Verlauf. Das gilt auch für vorhandene Verlaufswerte.
- **Parameter → Reglerwerte auslesen** lädt die Werte für den Parameterbaum der Anlage 2.1. **Konfiguration → Heizkreis Rk1** enthält die Funktionsblöcke einschließlich CO1‑F01, CO1‑F02 und CO1‑F03. Unter **Parameter → Anlagenübergreifend** stehen die Kalender für bis zu 20 Feiertage und zehn Ferienzeiträume. Auf breiten Fenstern erscheinen die Werte zweispaltig. **Nur schreibbare Parameter** filtert auf verfügbare Editoren.
- Unter **Zeitprogramme** sind die Tagesprogramme von Heizkreis Rk1, Trinkwasserkreis und Zirkulationspumpe bearbeitbar. Pro Tag sind bis zu drei Nutzungszeiten in 15‑Minuten‑Schritten möglich. **Änderung vormerken** übernimmt die Eingaben in die gemeinsame Schreibvorschau.
- In den Zweigen **Heizkreis Rk1** und **Trinkwasserkreis** stehen **Auto**, **Standby**, **Day** und **Night** zur Auswahl. **Auto** gibt die Betriebsart an den Regler zurück. Unter **Trinkwasserkreis** sind Wochentag, Start, Ende, Temperatur und Haltezeit der thermischen Desinfektion einstellbar. Der Funktionsblock **CO4 F14** schaltet die Desinfektion ein oder aus.
- Beim Prüfen werden bisheriger und gewünschter Wert gegenübergestellt. Vor jedem Schreibzugriff werden der Ausgangswert und erforderliche Betriebsgrenzen gelesen. Nach der Übertragung wird der gespeicherte Wert zurückgelesen.
- Bei einer verlorenen Schreibbestätigung ermittelt der Dienst den Zustand durch Lesen. Bleibt die Verbindung unterbrochen, behält er den ungeklärten Eintrag lokal und prüft ihn beim nächsten Auftrag an diesem Gerät. Kommt es bei mehreren Änderungen zu einem Konflikt, sind bereits übernommene und übersprungene Parameter einzeln erkennbar.
- Unter **Wartung → Messvergleiche** lässt sich die letzte vollständige Abfrage als Messstand speichern. Wähle **Ausgangsstand** und **Vergleichsstand**, um die Einzelwerte gegenüberzustellen. Gespeicherte Messstände kannst du einzeln löschen.
- Unter **Überwachung → Geräteaufträge** stehen die letzten zehn Aufträge in einer aufklappbaren Box mit scrollbarer Liste. **Liste leeren** blendet abgeschlossene Aufträge für die gewählte Verbindung aus. Laufende Aufträge und Schreibbelege für die Rückleseprüfung bleiben verfügbar. Das Backend serialisiert Gerätezugriffe aus allen Tabs und der Hintergrundabfrage.

### Feiertage und Ferien

Öffne **Parameter → Anlagenübergreifend → Feiertage** oder **Ferien** und wähle **Bearbeiten**. Der Dialog liest den Kalender direkt vom Regler. Du kannst einen Feiertag oder Ferienzeitraum eintragen, ändern oder löschen und einen Kommentar wie „Weihnachten“ oder „Winterurlaub“ ergänzen. Der Regler speichert wiederkehrende Daten aus Tag und Monat.

**Vorschau** zeigt die bisherigen und die geplanten Einträge mit Datum, Kommentar und den gewählten Regelkreisen. Über **Zurück** kannst du weiter bearbeiten. **Am Regler speichern** bestätigt die angezeigte Änderung. Der Dialog zeigt anschließend das Rückleseergebnis. Kommentare bleiben je Datum oder Zeitraum in der lokalen App gespeichert. Bei einer reinen Kommentaränderung heißt die Bestätigung **Kommentare speichern**.

### Stationsadresse und Reglerneustart

Unter **Wartung → Regler → Stationsadresse ändern** liest die App zunächst den aktuellen Regler. Die Adresse am physischen Regler wird über **PA6 → P01** eingestellt. Bei einem Proxy mit fester Regleradresse wird auch dort die neue Adresse eingetragen. **Adresse prüfen und übernehmen** kontrolliert Gerätekennung und Stationsadresse. Danach übernimmt die App die neue Adresse in das Verbindungsprofil. Der Test im Simulator übernimmt den ersten Schritt automatisch.

**Regler neu starten** sendet nach Bestätigung einen Neustartauftrag. Der Dienst prüft anschließend, ob der identifizierte Regler wieder erreichbar ist. Eine fehlende Schreibbestätigung erscheint im Geräteauftrag.

Registerbelege, Schreibrechte und Profilgrenzen stehen im [Geräteprofil](PROFILE.md). Der Hardwaretest für die Schreibfreigabe der Anlage steht aus.

### Konfiguration sichern und später einspielen

1. **Konfiguration → Auslesen und Sicherung erstellen** liest den Modbus-Katalog des gewählten Profils frisch vom Regler. Nach Abschluss **JSON herunterladen** wählen und die `.trovis-config.json` ablegen.
2. Unter **Konfiguration wiederherstellen** die JSON-Datei auswählen und mit dem aktuellen Stand vergleichen. Die Vorschau zeigt Dateiangaben, Ziel und Anzahl der Änderungen in eigenen Zeilen. Die Tabellen führen abweichende und gesperrte Werte auf. Nach ausdrücklicher Bestätigung überträgt die App die freigegebenen Änderungen. Vorher speichert sie den aktuellen Stand. Danach liest sie die Werte erneut zur Kontrolle.
3. Unter **TROVIS-VIEW Konfigurationsdateien** kannst du `.tro_55xx` archivieren und unverändert herunterladen. Die App kann die zugeordneten Einstellungen mit dem Regler vergleichen. Das vollständige Herstellerabbild lässt sich aus der Originaldatei mit TROVIS-VIEW wiederherstellen.

Der [Konfigurationsumfang](COVERAGE.md) dokumentiert, welche Daten die App liest, direkt einspielt und als Originaldatei archiviert.

### Zweifachtest am eigenen Gerät

Im laufenden Dienst den richtigen Proxy wählen. Dann im Quellcodeordner den folgenden rein lesenden Test starten. Er nutzt dieselbe Auftragswarteschlange wie die Browseroberfläche und gibt pro Lauf Auftrags-ID, Punktzahl, Dauer, Fehler und Wiederholungen als JSON aus.

```sh
python3 read_twice.py --expect-mode proxy
```

Unter Windows lautet der Aufruf `py -3 read_twice.py --expect-mode proxy`. Für den Simulator `--expect-mode demo` verwenden. Erwartet werden zwei verschiedene Auftrags-IDs, jeweils `status="done"`, 13 von 13 Punkten bei Standardauswahl und neue Geräteanfragen in jedem Durchlauf. Vor dem ersten physischen Schreibtest den Ausgangswert notieren, einen vom Betreiber gewählten Sollwert testen, zurücklesen und den Ausgangswert wiederherstellen.

### Lokale Daten

Messhistorie, Parametersätze, Schreibaufträge und Verbindungsprofil liegen in einer lokalen SQLite-Datei. Der Proxy-Datenbestand ist vom Simulator getrennt und nach Endpunkt, Unit-ID und Reglerprofil zugeordnet. Die rollende Messhistorie umfasst drei Tage, verfügbare Diagrammfenster bis zu 48 Stunden.

Unter **Wartung → Lokale Daten → Daten zurücksetzen** kannst du den Messverlauf löschen oder den gesamten lokalen Datenbestand einschließlich archivierter Konfigurationen, Sicherungen und Verbindungseinstellungen zurücksetzen. Beides erfordert eine Bestätigung. Beim vollständigen Reset startet der Dienst wieder im Simulator.

Beim Schließen des macOS-Fensters fragt die App, ob der lokale Dienst weiter messen oder ebenfalls beendet werden soll. In einem Browser-Tab findest du dieselbe Auswahl unter **Wartung → Lokale Daten → Oberfläche schließen**. Das Schließen über die Schaltfläche des Browsers lässt den Dienst weiterlaufen.

- macOS · `~/Library/Application Support/TrovisWeb/monitor.sqlite3`
- Windows · `%LOCALAPPDATA%\TrovisWeb\monitor.sqlite3`
- Linux · `$XDG_DATA_HOME/trovis-web/monitor.sqlite3`, standardmäßig `~/.local/share/trovis-web/monitor.sqlite3`
- Abweichende Pfade und Ports · `python3 app.py --data-dir <Verzeichnis> --port 8792`

Der Webdienst lauscht ausschließlich auf IPv4-Loopback. Die macOS-Pfade der ursprünglichen Referenzmaterialien werden zur Laufzeit nicht benötigt.

## English quick start

TROVIS Web supports the **5573-1 with FW 3.11** and the **5573 with FW 2.14**, both with system configuration **2.1**. Extract the complete Windows x64 package and run `Start.cmd`, or extract and open the macOS application. On macOS, **Window → Open in Browser** opens the same dashboard in your default browser. On Linux, extract the portable archive and run `./Start.sh` with Python 3.9 or later and SQLite support installed. For the source distribution, use Python 3.9+ with SQLite and run `python3 -B app.py` (Windows `py -3 -B app.py`). The browser address is [127.0.0.1:8791](http://127.0.0.1:8791/). Select **English** in the top-right menu.

1. The first launch uses the simulator with a labeled 48-hour simulated trend. Open **Connection**, select your controller profile and **Modbus TCP - Proxy**, then enter your proxy host, Modbus port, unit ID and timeout. The defaults are 7112, 247 and 2 seconds. Set polling to zero for manual operation, or to at least 5 seconds for background reads. Subsequent launches use your saved profile.
2. Select **Read all parameters** to identify the controller and read the 13 default points plus any additional selected device readings. The proxy handles any downstream RTU-over-TCP connection. Direct access to a transparent USR adapter is planned separately.
3. Select **Parameters → Read controller parameters** to load the system 2.1 tree. Open **Configuration → Heating circuit Rk1** for function blocks and **Time programs** for the three weekly programs. Review the old and new values before submitting changes. The service checks current values and applicable limits and verifies each write by reading it back. A lost write acknowledgement triggers readback and reconciliation.
4. Open **Maintenance → Measurement comparisons** to save the last complete read. Choose a **Baseline** and a **Comparison** to see how individual readings differ. Saved reading snapshots can be deleted individually. The macOS window prompts you to keep the service running or stop it when you close. From a regular browser tab, use **Maintenance → Local data → Close interface** for the same choice. Closing the tab directly leaves the service running.
5. For a read-only two-run check against your selected proxy, run `python3 read_twice.py --expect-mode proxy` from the source directory. Use `--expect-mode demo` for the simulator. Each successful job has a new ID and a nonzero request count. The default selection returns 13 results.

Use **Device readings → Choose device readings** to select readings and edit writable parameters in the dashboard. The heating and domestic hot water circuits offer **Auto**, **Standby**, **Day** and **Night**. **Auto** releases remote control to the controller. **Parameters** also contains the thermal-disinfection settings. Open **System-wide settings → Public holidays** or **Vacation periods** and select **Edit** to read the current calendar. Add a comment per entry, review the dates and assigned circuits in **Preview**, then select **Save to controller**. Comments are stored in the local app.

In **Maintenance**, **Change station address** verifies the same controller at the new address before updating the profile. Set PA6 → P01 at the physical controller first after opening the dialog and adjust the proxy if its upstream address is fixed. **Restart controller** asks for confirmation, then checks whether the controller returns.

Open **Configuration** to read and download the configuration as JSON. Later, choose the file, review the differences and confirm the eligible changes. The service saves the current settings before applying changes and verifies the result. The same section archives original `.tro_55xx` files and previews their mapped Modbus settings. A complete manufacturer image remains available via the original file and TROVIS-VIEW. See [configuration coverage](COVERAGE.md).

**Maintenance → Local data → Reset data** offers a confirmed measurement-only reset or a full local reset. The full reset also clears saved backups, snapshots and connection settings, and returns to the simulator. The chart uses consistent colors and line patterns. Readings below −60 °C or above 160 °C appear as gaps, including in saved history.

**Monitoring → Device jobs** shows the ten latest jobs in a collapsible panel with a scrollable list. **Clear list** removes completed entries from the display for the active connection and keeps active jobs visible.

Two consecutive full reads passed on the physical controller. Hardware write verification remains open. Use an operator-selected parameter for the first hardware write and restore its previous value afterward. See [test results and reproduction commands](TESTS.md).

# TROVIS MANAGER – Modbus-Software für SAMSON TROVIS 5573 und 5573-1 · v1.1.2

[English](README.md) | Deutsch

**[TROVIS MANAGER – Projektwebsite](https://macsobeck.github.io/trovis-manager/)**

TROVIS MANAGER ist ein Ersatz für die MS-Windows-Anwendung TROVIS-VIEW. Die lokale Open-Source-Software (GPLv3) dient zum Auslesen, Überwachen und Konfigurieren von SAMSON-Heizungs- und Fernheizungsreglern über Modbus. Unterstützt werden **SAMSON TROVIS 5573-1 mit Firmware 3.08–3.11** und **TROVIS 5573 mit Firmware 2.10–2.19**, jeweils mit Anlagenkennziffer **2.1**. Die browserbasierte Bedienoberfläche ist in Deutsch und Englisch verfügbar. TROVIS MANAGER wird als Desktop-Anwendung für macOS, Windows und Linux sowie als **Docker-Image für ARM64 und AMD64 mit Benutzername- und Passwortschutz** bereitgestellt.

Die Nutzung von TROVIS MANAGER erfolgt nach eigenem Ermessen.

[TROVIS MANAGER für macOS, Windows, Linux oder Docker herunterladen](https://github.com/macsobeck/trovis-manager/tree/main/dist)

> **Neu in 1.1.2**
>
> - Die Gerätewerte lassen sich nach rechts einklappen, damit die Diagramme mehr Platz haben.
> - Auf Touchscreens zeigt ein Tipp ins Diagramm die Wertebox am gewählten Messzeitpunkt.
> - Zusatzdiagramme mit einer sichtbaren Kurve tragen den Kurvennamen als Überschrift. Die Kp-Werte heißen einheitlich Verstärkungsfaktor Kp.
> - Stellwert Rk1 (HR40107) in Prozent gehört zur Standardauswahl der Gerätewerte.
> - Die verzögerte Außentemperaturanpassung (HR40118) verwendet bei FW 3.08–3.11 den Bereich 0,2–6,0 K/h in Schritten von 0,1 K/h. Ein Hinweis bei CO1 F02 erläutert die Witterungsführung.

## Hauptvorteile

- Lokale grafische Oberfläche und Browserzugriff auf macOS, Windows und Linux.
- Docker-Dienst für ARM64 und AMD64 mit Benutzer-Authentifizierung, persistenten Daten und Docker Compose.
- Reglerzugriff über Modbus TCP mit einem TROVIS Modbus Proxy, direktes RTU-over-TCP über einen transparenten TCP-zu-RS485-Adapter oder einen internen Simulator.
- Konfigurierbare Übersicht mit aktuellen Messwerten, Registerreferenzen, Temperatur- und Messwertverläufen sowie individuellen Kurvenfarben und Linienmustern.
- Auslesen und Bearbeiten unterstützter Reglerparameter, Wochenprogramme, Feiertage und Ferien, Betriebsarten und Einstellungen der thermischen Desinfektion.
- Konfigurationssicherungen im JSON-Format, Vorschau der Wiederherstellung mit Rückleseprüfung und Archivierung von TROVIS-VIEW-Konfigurationsdateien.
- Gespeicherte Verbindungsprofile, lokale SQLite-Messhistorie, Messstände zum Vergleich und Diagnose der Geräteaufträge.
- Geprüftes wiederholtes Auslesen, kontrollierte Wiederverbindung nach Transportfehlern und geordnete Gerätezugriffe.

## Warum TROVIS MANAGER?

Ausgangspunkt war der Wunsch, einen SAMSON-TROVIS-Heizungsregler unter macOS zu verwalten und die Zuverlässigkeit wiederholter Modbus-Abfragen zu verbessern. Im ursprünglichen Aufbau mit TROVIS-VIEW unter Windows gelang das erste Auslesen, bei späteren Abfragen konnte es bis zum Neustart der Anwendung zu Fehlern kommen.

Für die unterstützten Reglerprofile bietet TROVIS MANAGER eine plattformübergreifende Alternative zu TROVIS-VIEW zum Auslesen von Live-Messwerten, zur Parametrierung und zur Konfigurationssicherung. Die kompakte, zweisprachige Oberfläche verfügt über einen lokalen Modbus-Dienst. Die Verbindung kann über den [TROVIS Modbus Proxy](https://github.com/macsobeck/trovis-proxy) ([Projektwebsite](https://macsobeck.github.io/trovis-proxy/)) oder direkt über einen transparenten RTU-over-TCP-Adapter erfolgen. Konfiguration, Überwachung und Wartung sind über dieselbe Oberfläche zugänglich.

### Anlagenübersicht

![TROVIS MANAGER Anlagenübersicht mit Live-Messwerten, Temperaturverläufen, Rasterlinien und Kurven-Tooltip](docs/images/overview-de-tooltip.png)

*Anlagenübersicht einer realen TROVIS-5573-1-Anlage über Modbus TCP mit 48-Stunden-Messverlauf, Kurven-Tooltip, Gerätewerten und aufklappbaren Geräteaufträgen.*

### Reglerparameter

![TROVIS MANAGER Parameteransicht mit Funktionsblöcken und zugehörigen Eingabefeldern des Heizkreises Rk1](docs/images/parameters-de.png)

*Heizkreis Rk1 mit aufklappbaren Funktionsblöcken, zugehörigen Parametern, Registerreferenzen und Eingabefeldern.*

### Reglerverbindung

![TROVIS MANAGER Modbus-TCP-Verbindungsprofil für einen SAMSON-TROVIS-Heizungsregler](docs/images/connection-de.png)

*Verbindungsprofil mit einem Beispiel-Proxy-Host. Einstellbar sind Reglermodell, Verbindungsart, Port, Geräteadresse, Zeitlimit und Abfrageintervall.*

## Schnellstart mit macOS, Windows und Linux

Die Anwendungspakete für macOS, Windows und Linux, das Quellcodearchiv und die Docker-Distribution liegen im Verzeichnis `dist/` des Repositorys. Das Docker-Image-Archiv kann in Docker importiert werden. Das Quellcodearchiv enthält die Dateien zum Erstellen eines Images.

1. **macOS** · Das Universal-2-Paket entpacken und **TROVIS Web.app** öffnen. Das Paket enthält die Python-Laufzeit für Apple Silicon und Intel und ist lokal signiert. Eine Apple-Notarisierung steht aus.
2. **Windows 10/11 x64** · Das Windows-Paket vollständig entpacken und **TROVIS MANAGER.exe** mit dem App-Icon doppelklicken. Der Starter ruft `Start.cmd` auf.
3. **Linux** · Das Archiv entpacken und **TROVIS MANAGER** (`local.trovis.manager.desktop`) oder die ausführbare `Start.sh` per Doppelklick starten. Der erste Start registriert das App-Icon. Für den Start im Standardbrowser `./Start.sh --browser` verwenden.
4. **Docker** · Den Container wie unter [Docker-Distribution](#docker-distribution-nas-und-linux-server) beschrieben einrichten.
5. **Aus dem Quellcode** · Python 3.9 oder neuer mit SQLite installieren. Im entpackten Projekt unter Windows `Start.cmd`, auf dem Mac `Start.command` öffnen. Alternativ im Projektordner `python3 -B app.py` ausführen (Windows `py -3 -B app.py`). Es werden nur Module aus der Python-Standardbibliothek benötigt.

Das macOS-Paket und das Linux-App-Icon öffnen ein eigenes Fenster. Über **Fenster → Im Browser öffnen** kann das macOS-Paket auch den Standardbrowser öffnen. Jede Variante ist im lokalen Browser unter [127.0.0.1:8791](http://127.0.0.1:8791/) erreichbar. Der erste Start verwendet den Simulator mit einem gekennzeichneten synthetischen 48-Stunden-Verlauf. Beim nächsten Start lädt die Anwendung das zuletzt gespeicherte Profil. Die Sprache der Oberfläche lässt sich rechts oben auswählen.

## Docker-Distribution (NAS und Linux-Server)

Ab Version 1.0.7 ist TROVIS MANAGER auch als eigenständiges Multi-Plattform-Docker-Image [`macsobeck/trovis-manager:1.1.2`](https://hub.docker.com/r/macsobeck/trovis-manager) für ARM64 und AMD64 verfügbar. Für den Zugriff auf die Weboberfläche sind **Benutzername und Passwort erforderlich**. Der Container verwendet die gleiche Weboberfläche und speichert Messhistorie, Konfigurationen und Sicherungen dauerhaft in `monitor.sqlite3` im Compose-Projektordner, der als `/data` eingebunden wird.

1. Zum Erstellen aus dem Quellcode das Quellcodearchiv entpacken oder das Repository klonen. Für ein veröffentlichtes Image `docker pull macsobeck/trovis-manager:1.1.2` ausführen oder `TROVIS-MANAGER-v1.1.2.tar` (AMD64) über den Image-Import in Docker oder `docker load -i TROVIS-MANAGER-v1.1.2.tar` laden. `compose.yaml` und `.env.example` im Projektordner ablegen, für das fertige Image `build: .` aus der Compose-Datei entfernen und den Eintrag `image:` auf den Tag des Images einstellen. `.env.example` nach `.env` kopieren. `TROVIS_PUBLIC_URL` auf die tatsächliche Browseradresse (z. B. `http://192.168.1.10:8791`) einstellen. `TROVIS_USER` legt den Benutzernamen fest.
2. In `.env` unter `TROVIS_PASSWORD` ein eigenes starkes Passwort eintragen. Die Datei mit `chmod 600 .env` schützen. Compose übergibt die Zugangsdaten über Umgebungsvariablen, auch für den Betrieb auf NAS-Systemen. Der Dienst unterstützt weiterhin `TROVIS_PASSWORD_FILE` für Installationen mit Passwortdatei.
3. Der Compose-Container läuft mit UID/GID `1000:1000`. Dieser Benutzer benötigt Lese- und Schreibrechte im eingebundenen Projektordner sowie auf einer vorhandenen Datenbank. Bei Bedarf den Eintrag `user:` an die lokale UID/GID anpassen. Bei einer Migration vom bisherigen benannten Volume die vorhandene Datenbank bei gestopptem Dienst in den eingebundenen Ordner kopieren.
4. Für den Build aus dem Quellcode `docker compose up -d --build` oder für ein importiertes Image `docker compose up -d` ausführen. Die konfigurierte Adresse im Browser öffnen und sich auf der zweisprachigen TROVIS-MANAGER-Anmeldeseite mit Benutzername und Passwort anmelden.

Der Dienst erfordert eine konfigurierte öffentliche URL und Anmeldedaten. Die Anmeldung erstellt eine geschützte serverseitige Sitzung (30 Minuten Inaktivität, maximal zwölf Stunden). Die Schaltfläche **Abmelden** beendet die Sitzung. API-Clients und der Healthcheck können weiterhin HTTP Basic Authentication verwenden. Für dauerhaften Netzwerkbetrieb HTTPS über einen Reverse Proxy nutzen, dabei den ursprünglichen `Host`-Header weiterreichen und `TROVIS_PUBLIC_URL` auf die HTTPS-Adresse setzen. HTTP überträgt die Zugangsdaten ohne Verschlüsselung; den direkten Port nur für einen vertrauenswürdigen lokalen Test freigeben. Die Compose-Datei veröffentlicht Port 8791 auf dem Host. Für einen Reverse Proxy auf dem Docker-Host die Portzuordnung auf `127.0.0.1:8791:8791` ändern.

Unter **Verbindung** die IP-Adresse oder den DNS-Namen des Modbus Proxy oder RTU-over-TCP-Adapters eintragen. Sollen Containernamen verwendet werden, beide Container mit demselben benutzerdefinierten Docker-Netzwerk verbinden. Der Manager kann auch unabhängig vom Proxy mit einem transparenten Adapter kommunizieren. Der Container wird mit `docker compose stop` beendet; das Schließen des Browsers lässt den Dienst weiterlaufen.

Das Image lässt sich auch für ARM64 und AMD64 aus dem Dockerfile bauen. Die Docker-Distribution benötigt keine Desktop-Oberfläche.

## Installationsanleitungen

### Linux-Desktopstart

Der Desktopstart verwendet Python 3.9 oder neuer mit SQLite, PyGObject, GTK 3 und WebKitGTK 4.1. Auf Debian und Ubuntu stehen die Desktop-Abhängigkeiten als Systempakete zur Verfügung.

```sh
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1
```

Der erste grafische Start registriert den Starter mit Logo im entpackten Ordner, im Anwendungsmenü und auf einem vorhandenen Schreibtisch. Einige Dateimanager verlangen beim ersten Doppelklick **Start erlauben**. `./Start.sh --install-icon` registriert die Verknüpfungen auch separat, beispielsweise nach dem Verschieben des Ordners. `./Start.sh --desktop` öffnet das App-Fenster direkt. Beim Schließen beendet das Fenster seinen lokalen Dienst nach dem laufenden Geräteauftrag. Der Start im Terminal über `./Start.sh --no-browser` stellt nur den Dienst bereit.

Das Linux-Paket lässt sich mit `python3 packaging/linux/build.py --output TROVIS-Web-Linux.tar.gz` aus dem Quellcode bauen. Der Starter verwendet einen Desktop-Eintrag nach dem [Freedesktop-Standard](https://specifications.freedesktop.org/desktop-entry/latest-single/).

### Mit dem Regler verbinden

Unter **Verbindung** das passende **Reglerprofil** wählen. **Modbus TCP - Proxy** verwendet Host und Modbus-Clientport des TROVIS-Proxys. **Modbus RTU over TCP · Direkt** verwendet Host und TCP-Port eines transparenten TCP-zu-RS485-Adapters. Adapter und Regler müssen dieselben seriellen Einstellungen verwenden. Bei beiden Modi die Geräteadresse des Reglers und das konfigurierte Zeitlimit eintragen. Das voreingestellte Zeitlimit beträgt 10 Sekunden. Das Abfrageintervall kann auf 0 (manuell) oder 5 bis 86.400 Sekunden gesetzt werden. Mit **Auslesen starten** werden die Identitätswörter, die 14 Standarddatenpunkte und zusätzlich ausgewählte Gerätewerte frisch gelesen.

Der Direktmodus überträgt RTU-Rahmen mit CRC. Nach einem Verbindungsfehler öffnet ein erneuter Leseversuch die TCP-Verbindung bei Bedarf neu. Schreibvorgänge verwenden weiterhin die Prüfung des bisherigen Werts und das Rücklesen. Messverlauf und gespeicherte Geräteauswahl sind pro Verbindung einschließlich des Transportmodus hinterlegt. Siehe die [Modbus Serial Line Specification](https://www.modbus.org/file/secure/modbusoverseriallegacy.pdf#page=13).

## Sicherheitsmodell

- Regleridentität und Reglerprofil werden vor Konfigurationsaufträgen geprüft. Änderungen sind nur für unterstützte Parameter mit passender Schreibfreigabe möglich.
- Beim Prüfen werden bisheriger und gewünschter Wert gegenübergestellt. Vor jedem Schreibzugriff werden der Ausgangswert und erforderliche Betriebsgrenzen gelesen. Nach der Übertragung wird der gespeicherte Wert zurückgelesen.
- Bei einer verlorenen Schreibbestätigung ermittelt der Dienst den Zustand durch Lesen. Bleibt die Verbindung unterbrochen, behält er den ungeklärten Eintrag lokal und prüft ihn beim nächsten Auftrag an diesem Gerät.
- Konfigurationsvorschauen werden gegen den aktuellen Reglerstand geprüft. Vor der Wiederherstellung speichert der Dienst eine Sicherung. Kommt es bei mehreren Änderungen zu einem Konflikt, sind bereits übernommene und übersprungene Parameter einzeln erkennbar.
- Das Backend serialisiert Gerätezugriffe aus allen Tabs und der Hintergrundabfrage. Der Desktop-Webdienst lauscht ausschließlich auf IPv4-Loopback. Die Docker-Distribution prüft zusätzlich die konfigurierten Zugangsdaten und die zulässige URL.

Registerbelege, Schreibrechte und Profilgrenzen stehen im [Geräteprofil](PROFILE.md) und im [Konfigurationsumfang](COVERAGE.md). Zwei aufeinanderfolgende vollständige Lesevorgänge am physischen Regler wurden erfolgreich geprüft. Der Hardwaretest für die Schreibfreigabe der Anlage steht aus.

## Häufig gestellte Fragen

### Welche Heizungsregler werden unterstützt?

TROVIS 5573-1 mit Firmware 3.08–3.11 und TROVIS 5573 mit Firmware 2.10–2.19, jeweils mit Anlagenkennziffer 2.1. Die Registerkataloge basieren auf den Firmwareversionen 3.11 und 2.14. Für 3.08, 3.09 und 3.10 wurden die Hersteller-Parameterzuordnungen mit dem 3.11-Katalog verglichen und die bestehende Funktionalität im Simulator geprüft. Der interne Simulator unterstützt beide Profile.

### Wie passe ich die Übersicht und die Diagramme an?

Unter **Übersicht → Gerätewerte → Auswählen** legst du fest, welche Werte angezeigt werden. Unter **Werte oberhalb des Diagramms** kannst du vier ausgewählte Werte frei anordnen. Die Auswahl und Reihenfolge werden für die Verbindung gespeichert. Alle angezeigten Werte führen ihre Registerreferenz. Schreibbare Werte lassen sich direkt aus der Anzeige bearbeiten. Der Stellwert Rk1 (HR40107) ist standardmäßig als Gerätewert ausgewählt und wird in Prozent aufgezeichnet. Mit dem Pfeil neben **Auswählen** klappst du die Gerätewerte nach rechts ein. Über die verbleibende Leiste **Gerätewerte** öffnest du sie wieder.

Die Übersicht zeigt standardmäßig Außen-, Vorlauf-, Rücklauf-, Raum- und Speichertemperatur, Sollwerte, Pumpenausgänge und Sammelstörung. Die Zeitfenster betragen 6, 24 und 48 Stunden. Über die Legende aktivierst du ausgewählte Mess- und Sollwerte sowie Pumpenausgänge. Unterschiedliche Einheiten haben eigene Skalen. Pumpen erscheinen als Ein/Aus-Spuren. Der Verlauf neuer Messreihen beginnt mit der Erfassung. Temperaturwerte unter −60 °C oder über 160 °C bilden Lücken im Verlauf.

Unter **Übersicht → Kurvenstile** kannst du je Messreihe eine Farbe und ein Linienmuster wählen. **Standard** setzt die gewählte Kurve auf ihren Standardstil zurück. Änderungen werden für die aktuelle Verbindung gespeichert. Feine Rasterlinien passen sich der Achsenskalierung an. Beim Überfahren des Diagramms mit dem Mauszeiger erscheinen Zeitpunkt und gespeicherte Werte der sichtbaren Kurven am nächstgelegenen Messpunkt. Auf Touchscreens öffnet ein Tipp ins Diagramm die Wertebox. Ein Tipp außerhalb schließt sie.

### Wie lese und bearbeite ich Reglerparameter?

**Parameter → Reglerwerte auslesen** lädt die Werte für den Parameterbaum der Anlage 2.1. Bei jedem gelesenen Wert stehen Datum und Uhrzeit der letzten Abfrage neben der Registernummer. Unter **Konfiguration** bündeln die Funktionsblöcke CO1, CO4, CO5, CO6 und CO8 die zugehörigen unterstützten Register in aufklappbaren Abschnitten. Bei Auswahl von **Ein** werden die zugehörigen Parameter sofort eingeblendet. Bei **Aus** werden inaktive Einstellungen ausgeblendet. Bereits vorgemerkte Parameteränderungen bleiben zur Prüfung sichtbar. CO1 F12 schaltet zwischen den Parametern der Zwei- und Dreipunktregelung um, CO1 F11 steuert die Anzeige der 4-Punkte-Kennlinie im Parameterzweig des Heizkreises. Beim TROVIS 5573-1 zeigt CO6 F10 die Einstellungen für WMZ1–WMZ6 einschließlich der gemeinsamen Auswahl für Auslesemodus und Tarifumschaltung von WMZ1 an. Die Änderungen werden nach Prüfung und Bestätigung an den Regler übertragen. Auf breiten Fenstern erscheinen die Werte zweispaltig. **Nur schreibbare Parameter** filtert auf verfügbare Editoren.

Unter **Zeitprogramme** sind die Tagesprogramme von Heizkreis Rk1, Trinkwasserkreis und Zirkulationspumpe bearbeitbar. Pro Tag sind bis zu drei Nutzungszeiten in 15-Minuten-Schritten möglich. **Änderung vormerken** übernimmt die Eingaben in die gemeinsame Schreibvorschau.

Unter **Sensoren → Betrieb** stehen für Heizung und Trinkwasser **Auto**, **Standby**, **Day** und **Night** zur Auswahl. **Auto** gibt die Betriebsart an den Regler zurück. Unter **Konfiguration → Trinkwasserkreis → CO4 F14** lässt sich die thermische Desinfektion ein- oder ausschalten. Wochentag, Start, Ende, Temperatur und Haltezeit sind dort ebenfalls einstellbar.

### Wie bearbeite ich Feiertage und Ferien?

Öffne **Parameter → Anlagenübergreifend → Feiertage** oder **Ferien** und wähle **Bearbeiten**. Der Dialog liest den Kalender direkt vom Regler. Bis zu 20 Feiertage und zehn Ferienzeiträume können eingetragen, geändert oder gelöscht und mit einem Kommentar wie „Weihnachten“ oder „Winterurlaub“ versehen werden. Der Regler speichert wiederkehrende Daten aus Tag und Monat.

**Vorschau** zeigt die bisherigen und die geplanten Einträge mit Datum, Kommentar und den gewählten Regelkreisen. Über **Zurück** kannst du weiter bearbeiten. **Am Regler speichern** bestätigt die angezeigte Änderung. Der Dialog zeigt anschließend das Rückleseergebnis. Kommentare bleiben je Datum oder Zeitraum in der lokalen App gespeichert. Bei einer reinen Kommentaränderung heißt die Bestätigung **Kommentare speichern**.

### Wie ändere ich die Stationsadresse oder starte den Regler neu?

Unter **Wartung → Regler → Stationsadresse ändern** liest die App zunächst den aktuellen Regler. Die Adresse am physischen Regler wird über **PA6 → P01** eingestellt. Bei einem Proxy mit fester Regleradresse wird auch dort die neue Adresse eingetragen. **Adresse prüfen und übernehmen** kontrolliert Gerätekennung und Stationsadresse. Danach übernimmt die App die neue Adresse in das Verbindungsprofil. Der Simulator stellt die neue Adresse beim Prüfen selbst ein.

**Regler neu starten** sendet nach Bestätigung einen Neustartauftrag. Der Dienst prüft anschließend, ob der identifizierte Regler wieder erreichbar ist. Eine fehlende Schreibbestätigung erscheint im Geräteauftrag.

### Wie sichere ich Konfigurationen und stelle sie wieder her?

1. **Konfiguration → Auslesen und Sicherung erstellen** liest den Modbus-Katalog des gewählten Profils frisch vom Regler und sichert die Geräteauswahl, die vier Kopfzeilenwerte mit ihrer Reihenfolge, Kurvenfarben und Linienmuster. Nach Abschluss **JSON herunterladen** wählen und die `.trovis-config.json` ablegen.
2. Unter **Konfiguration wiederherstellen** die JSON-Datei auswählen und mit dem aktuellen Stand vergleichen. Die Vorschau zeigt auch, ob die Einstellungen der Übersicht aus der Datei übernommen werden. Nach Bestätigung speichert die App den aktuellen Stand, schreibt freigegebene Reglerwerte und liest sie zur Kontrolle zurück. Weicht allein die Übersicht ab, kannst du sie mit **Übersicht wiederherstellen** übernehmen. Ältere kompatible JSON-Dateien können weiterhin für die Reglerwerte verwendet werden.
3. Unter **TROVIS-VIEW Konfigurationsdateien** kannst du `.tro_55xx` archivieren und unverändert herunterladen. Die App kann die zugeordneten Einstellungen mit dem Regler vergleichen. Das vollständige Herstellerabbild lässt sich aus der Originaldatei mit TROVIS-VIEW wiederherstellen.

Der [Konfigurationsumfang](COVERAGE.md) dokumentiert, welche Daten die App liest, direkt einspielt und als Originaldatei archiviert.

### Kann ich Messstände vergleichen und Geräteaufträge einsehen?

Unter **Wartung → Messvergleiche** lässt sich die letzte vollständige Abfrage als Messstand speichern. Wähle **Ausgangsstand** und **Vergleichsstand**, um die Einzelwerte gegenüberzustellen. Gespeicherte Messstände kannst du einzeln löschen.

Unter **Übersicht → Geräteaufträge** stehen die letzten 50 Aufträge in einer aufklappbaren Box mit scrollbarer Liste. **Liste leeren** ist auch bei eingeklappter Box sichtbar und blendet abgeschlossene Aufträge für die gewählte Verbindung aus. Laufende Aufträge und Schreibbelege für die Rückleseprüfung bleiben verfügbar.

### Wo werden meine Daten gespeichert und wie kann ich sie zurücksetzen?

Messhistorie, Parametersätze, Schreibaufträge und Verbindungsprofil liegen in einer lokalen SQLite-Datei. Der Regler-Datenbestand ist vom Simulator getrennt und nach Endpunkt, Unit-ID, Transport und Reglerprofil zugeordnet. Die rollende Messhistorie umfasst drei Tage, verfügbare Diagrammfenster bis zu 48 Stunden.

- macOS · `~/Library/Application Support/TrovisWeb/monitor.sqlite3`
- Windows · `%LOCALAPPDATA%\TrovisWeb\monitor.sqlite3`
- Linux · `$XDG_DATA_HOME/trovis-web/monitor.sqlite3`, standardmäßig `~/.local/share/trovis-web/monitor.sqlite3`
- Abweichende Pfade und Ports · `python3 app.py --data-dir <Verzeichnis> --port 8792`

Unter **Wartung → Lokale Daten (Messverlauf und/oder Konfiguration) → Daten zurücksetzen** kannst du den Messverlauf löschen oder den gesamten lokalen Datenbestand einschließlich archivierter Konfigurationen, Sicherungen und Verbindungseinstellungen zurücksetzen. Beides erfordert eine Bestätigung. Beim vollständigen Reset startet der Dienst wieder im Simulator.

### Wie beende ich den lokalen Dienst?

Über das Linux-App-Icon gehören Fenster und Dienst zur selben Anwendung. Beim Schließen beendet die App den Dienst. Beim Schließen des macOS-Fensters oder über **Wartung → Lokale Daten (Messverlauf und/oder Konfiguration) → Oberfläche schließen** in einem Browser-Tab kannst du zwischen Weiterlaufen und Beenden wählen. Beim direkten Schließen eines normalen Browser-Tabs läuft der Dienst weiter.

### Wie prüfe ich die Zuverlässigkeit wiederholter Lesevorgänge?

Im laufenden Dienst die richtige Verbindung wählen. Dann im Quellcodeordner den folgenden rein lesenden Test starten. Er nutzt dieselbe Auftragswarteschlange wie die Browseroberfläche und gibt pro Lauf Auftrags-ID, Punktzahl, Dauer, Fehler und Wiederholungen als JSON aus.

```sh
python3 read_twice.py --expect-mode proxy
```

Unter Windows lautet der Aufruf `py -3 read_twice.py --expect-mode proxy`. Für den direkten Adapter `--expect-mode rtu_over_tcp` und für den Simulator `--expect-mode demo` verwenden. Erwartet werden zwei verschiedene Auftrags-IDs, jeweils `status="done"`, 14 von 14 Punkten bei Standardauswahl und neue Geräteanfragen in jedem Durchlauf. Vor dem ersten physischen Schreibtest den Ausgangswert notieren, einen vom Betreiber gewählten Sollwert testen, zurücklesen und den Ausgangswert wiederherstellen. Siehe das [Testprotokoll](TESTS.md).

## Lizenz

Das Projekt enthält die [GNU General Public License, Version 3](LICENSE) (GPLv3).

## Entwicklungsunterstützung

TROVIS MANAGER wird von macsobeck mit Unterstützung von OpenAI Codex bei Implementierung, Tests, Dokumentation und Release-Vorbereitung entwickelt.

## Entwicklung

Die automatisierten Anwendungs- und Transporttests werden aus dem Quellcodeordner gestartet.

```sh
python3 -B -m unittest -v
```

Der optionale Proxy-Integrationstest benötigt die Python-Umgebung des Proxys (Python 3.12 oder neuer), dessen Abhängigkeiten und den Pfad zum Proxy-Quellcode.

```sh
PYTHONPATH=/pfad/trovis-proxy/src python3 -B -m unittest -v test_proxy_integration
```

Der optionale Browsertest benötigt Node.js, `playwright-core` und einen installierten Testbrowser.

```sh
node browser_smoke.cjs chromium
node browser_smoke.cjs firefox
node browser_smoke.cjs webkit
```

Die Tests verwenden isolierte Simulatoren. Die macOS-Pfade der ursprünglichen Referenzmaterialien werden zur Laufzeit nicht benötigt. Details zur Testumgebung und zum Stand der Hardwareprüfung stehen im [Testprotokoll mit Reproduktionsanleitungen](TESTS.md#reproduzieren).

## Repository-Struktur

- `app.py`, `service.py` – lokaler HTTP-Dienst und Anwendungslogik.
- `modbus.py`, `registers.py`, `simulator.py` – Modbus-Transporte, Registerverarbeitung und interner Simulator.
- `configuration.py`, `controllers.py`, `config_catalog*.json`, `profile*.json` – unterstützte Reglerprofile, Konfigurationssicherung und Wiederherstellung.
- `static/` – responsive zweisprachige Weboberfläche.
- `packaging/` – Starter und Paket-Build-Skripte für macOS, Windows und Linux.
- `docs/images/` – Beispielansichten der Anwendung.
- `dist/` – versionierte Anwendungspakete.
- `test_*.py`, `browser_smoke.cjs` – automatisierte Tests.
- [PROFILE.md](PROFILE.md), [COVERAGE.md](COVERAGE.md), [TESTS.md](TESTS.md) – Geräteprofil, Konfigurationsumfang und Testprotokoll.

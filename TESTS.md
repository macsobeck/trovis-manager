# Testprotokoll

## Version 1.1.3 · 25. Dezember 2026

- Alle 71 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden. Die Tests prüften auch das Speichern von Kommentaren, das einzelne Löschen von Sicherungen und Archiven sowie die pro Verbindungsprofil gespeicherte Kurvenauswahl nach einem Neustart.
- Der vollständige Chrome-Simulatortest bestand. Zusätzlich wurden das Auf- und Zuklappen des Reglervergleichs, TROVIS-VIEW-Archive bei 390 Pixeln und die Kurvenauswahl beim Abmelden und erneuten Einloggen geprüft.

## Version 1.1.2 · 24. Dezember 2026

- 26 gezielte Python-Tests prüften das Auslesen der Gerätewerte in beiden Profilen, die Umrechnung und das Schreiben von HR40118 am Simulator sowie die Modbus-Transporte einschließlich beider Proxy-Integrationen.
- Der gezielte Chrome-Test prüfte die Version, die Standardanzeige von HR40107, die Wertebox mit Maus und emulierter Tablet-Toucheingabe, die lokalisierte Kp-Überschrift und den Hinweis bei CO1 F02. Das Ein- und Ausklappen der Gerätewerte wurde mit Haupt- und Zusatzdiagramm, Tastaturfokus, Sprachwechsel sowie schmalem und breitem Browserfenster geprüft.
- Das lokale Docker-Image für Linux AMD64 meldete Version 1.1.2. Authentifizierung, Healthcheck, das Auslesen von 14 Gerätewerten und 406 Reglerparametern sowie das TAR-Archiv wurden geprüft.

## Version 1.1.1 · 23. Dezember 2026

- Alle 67 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden.
- Der Chrome-Browsertest prüfte das Tooltip mit Zeitstempel und Werten der sichtbaren Kurven, das Ein- und Ausblenden von Messreihen, zusätzliche Pumpendiagramme, Messlücken, Raster-Zwischenlinien und die Versionsanzeige 1.1.1.
- Die tatsächliche Darstellung des Tooltips mit den farbigen Markierungen wurde im Simulator geprüft, einschließlich einer Bildschirmbreite von 390 Pixeln und der Positionierung am rechten Diagrammrand.

## Version 1.1 · 23. Dezember 2026

- Alle 67 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden.
- Der Chrome-Browsertest prüfte den aktualisierten Parameterbaum beider Reglerprofile, die Zuordnung zu den Funktionsblöcken, die Reihenfolge der Heizkreis- und Trinkwasserparameter und das dynamische Ein- und Ausblenden anhand der Reglerwerte und vorgemerkten Dropdown-Änderungen. Filterung, Sprachwechsel, zweispaltige Darstellung, einspaltige Ansicht bei 390 Pixeln und Versionsanzeige 1.1 wurden ebenfalls geprüft.
- Die neu ergänzten 18 Zählerbusregister wurden im Simulator gelesen. Die Aktivierung von CO6 F10 und die Änderung von Zählerbusadresse, Typenschlüssel und kombiniertem Auslesemodus mit Tarifumschaltung wurden einschließlich Rücklesen und Ablehnung eines ungültigen Werts geprüft. Die Konfigurationssicherung des 5573-1 umfasst 519 Registerwerte.
- Die Modbus-Zuordnung der neu ergänzten Zählerbusparameter wurde mit der Hersteller-Registerliste und den TROVIS-VIEW-Gerätetabellen für FW 3.08–3.11 abgeglichen. Der Zugriff auf diese Register am physischen Regler steht zur Prüfung aus.

## Release v1.0.9 · 20. Dezember 2026

- Alle 66 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden.
- Der im Geräteauftrag beobachtete Sonntagssollwert (Register 3040, 1023 auf 255) wurde im Simulator per FC06 geschrieben und der gesamte Tag zurückgelesen. Bei einem simulierten Schreibfehler wird nur der tatsächlich abweichende Registerwert als fehlgeschlagen angezeigt.
- Bei einem simulierten FC16-Fehler 0x0B oder 0x01 wurde nach Rücklesen des unveränderten Tagesblocks eine gültige Einzelregisterfolge ausgeführt. Eine bereits übernommene FC16-Änderung wurde nicht wiederholt. Ein fehlgeschlagener Einzelzugriff führte zum Abbruch weiterer Änderungen.
- Der vollständige Chrome-Browsertest einschließlich Zeitprogrammeditor und der Firmwareanzeige 3.08–3.11 in Deutsch und Englisch bestand.
- Die Auftragsliste zeigt nach mehr als 50 Geräteaufträgen die neuesten 50 in zeitlich absteigender Reihenfolge. Aufklappen, Scrollen, Leeren und der Zugriff auf frühere Schreibbelege wurden geprüft.
- Die lokal gebauten Docker-Images für AMD64 und ARM64 mit Versionsanzeige 1.0.9 wurden einschließlich Anmeldung, Zugriffsschutz, 10-Sekunden-Zeitlimit, Firmwareanzeige, Zeitprogrammänderung, 50 Geräteaufträgen und Healthcheck im Simulator geprüft. Der Anwender hat die Funktion des bereitgestellten AMD64-Images bestätigt. Das identische AMD64-Archiv wird im Release verwendet.

## Release v1.0.8 · 20. Dezember 2026

- Alle 64 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden.
- Im Simulator wurden die Firmwarewerte 308–319 und 210–219 durch Auslesen und Schreiben mit Rückleseprüfung getestet. Abweichende Modell-, Anlagen- und Firmwarekennungen wurden abgewiesen.
- Für FW 3.08, 3.09 und 3.10 wurden Konfigurationssicherungen mit 501 Werten sowie die Wiederherstellung im Simulator geprüft.
- Synthetische TROVIS-VIEW-Dateien der drei Firmwarestände wurden archiviert, bytegenau heruntergeladen und zur Wiederherstellung geprüft. Bei abweichender Reglerfirmware blieben Schreibzugriffe gesperrt.
- Der vollständige Chrome-Browsertest einschließlich aktualisierter Profilauswahl bestand.
- Beide lokal gebauten Docker-Architekturen (AMD64 und ARM64) bestanden die Anmeldung, Zugriffsschutz, Auslesen im Simulator, Prüfung des Firmwarebereichs und des Standard-Zeitlimits von 10 Sekunden sowie den Healthcheck.
- Die Registerkompatibilität am physischen Regler und reale TROVIS-VIEW-Dateien der zusätzlichen Firmwarestände stehen zur Prüfung aus.

## Release v1.0.7 · 18. Dezember 2026

- Alle 63 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden. Die neue Formularanmeldung wurde einschließlich Sitzungsablauf, Zugriffsschutz und Abmeldung geprüft.
- Der vollständige Chrome-Browsertest des Desktop-Modus prüfte die Version 1.0.7, Auslesen, Schreiben mit Rückleseprüfung, Sicherung und Wiederherstellung sowie die zweisprachige Oberfläche.
- Das Docker-Image `macsobeck/trovis-manager:1.0.7` wurde für ARM64 und AMD64 gebaut. Auf beiden Architekturen wurden Benutzername/Passwort-Authentifizierung, Host- und Origin-Prüfung, 13 Messwerte im Simulator, Konfigurationssicherung, persistente Daten nach Neustart und Healthcheck mit Docker Compose geprüft.
- Die zweisprachige Anmeldeseite im GUI-Design wurde unter Chrome auf ARM64 und AMD64 geprüft. Falsche Zugangsdaten, Sprachauswahl, Anmeldung, Neuladen und Abmeldung verhielten sich wie erwartet. Das Layout wurde auch bei mobiler Bildschirmbreite geprüft.
- Der Zugriff am realen NAS und die Registerkompatibilität weiterer Firmwareversionen am physischen Regler stehen noch zur Prüfung aus.

## Docker-Distribution v1.0.6 · 18. Dezember 2026

- Alle 62 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden. Die neue Authentifizierung prüft Zugangsdaten, Host und Origin für Weboberfläche und API; ein Beenden des Containerdienstes über die Oberfläche ist gesperrt.
- Das Docker-Image wurde für Linux ARM64 und AMD64 gebaut. ARM64 wurde mit Docker Compose und Passwort-Secret geprüft: Auslesen, Konfigurationssicherung, persistente Daten nach Neustart und Healthcheck waren erfolgreich. AMD64 wurde unter Docker Desktop mit authentifiziertem Chrome-Browser, Simulatorabfrage und Schließen/Wiederöffnen der Oberfläche geprüft.
- Der vollständige Chrome-Browsertest des lokalen Desktop-Modus bestand. Ein Test der Docker-Distribution auf einem realen NAS und am physischen Regler steht aus.

## Release v1.0.6 · 17. Dezember 2026

- Alle 60 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden.
- Im Simulator wurden sämtliche 20 Firmwarewerte der Reihen 2.1x und 3.1x akzeptiert. Die jeweils angrenzenden Versionen wurden abgewiesen. Sicherung und Wiederherstellung mit einer weiteren Firmwareversion wurden geprüft, einschließlich des Versionsabgleichs bei der Wiederherstellung.
- Der vollständige Chrome-Browsertest prüfte die Anzeige von Version 1.0.6, die beiden Firmware-Reihen in der Profilauswahl sowie die Anzeige der tatsächlich gelesenen Firmware.
- Die Registerkompatibilität der weiteren Firmwareversionen wurde noch nicht am realen Regler geprüft.

## Release v1.0.5 · 17. Dezember 2026

- Alle 58 Python-Tests einschließlich der beiden Modbus-Proxy-Integrationen bestanden. Die Integrationen prüften wiederholtes Auslesen, Schreiben und Rücklesen im Simulator ohne Zeitüberschreitungen, Wiederholungen oder Neuaufbauten.
- Der vollständige Chrome-Browsertest prüfte die vier Linienmuster bei dicht liegenden Messwerten, die freie Anordnung der Kopfzeilenwerte, das Sichern und Wiederherstellen der Übersicht, das Leeren der eingeklappten Auftragsliste und die Versionsanzeige. Die Übersicht und der Auswahldialog wurden auch visuell geprüft.
- Die drei installierbaren Archive wurden mit den Quelldateien abgeglichen. Der signierte macOS-Dienst meldete 1.0.5 sowohl unter ARM64 als auch unter x86-64, las im Simulator jeweils 13 Werte und ließ sich beenden. Native Starts der aktuellen Windows- und Linux-Pakete stehen aus.

## Release v1.0.4 · 17. Dezember 2026

- Der Linux-Desktopstarter wurde unter Debian ARM64 über die grafische Dateiverwaltung geprüft. Icon-Registrierung, Start nach dem Verschieben des entpackten Ordners, Start.sh und das Beenden des lokalen Dienstes funktionierten.
- Das Windows-x64-Archiv enthält den neuen nativen Starter mit sechs eingebetteten Icon-Größen. ZIP-Integrität, Quelldateien und Ressourcen wurden abgeglichen. Der native Start unter Windows steht aus.
- Alle 58 Python-Tests einschließlich der Proxy-Integration und der vollständige Chrome-Browsertest bestanden.
- Die Dienste der Release-Pakete meldeten 1.0.4 auf macOS unter ARM64 und x86-64 sowie unter Linux ARM64. Lesen im Simulator und das Beenden des Dienstes wurden geprüft.

## Release v1.0.3 · 16. Dezember 2026

- Der vollständige Chrome-Browsertest prüfte die Versionsanzeige und den Text der grünen Auftragsmeldung nach dem Auslesen und Schreiben in Deutsch und Englisch.
- Alle 58 Python-Tests einschließlich der Modbus-TCP- und RTU-over-TCP-Proxy-Integration bestanden.
- Die Pakete starteten auf macOS unter ARM64 und x86-64 sowie unter Linux ARM64. Die Archive enthalten die Lizenz aus dem GitHub-Repository. Das Windows-x64-Archiv wurde auf Integrität und Übereinstimmung mit den Quelldateien geprüft.

## Release v1.0.2 · 16. Dezember 2026

- Der vollständige Chrome-Browsertest prüfte die Anzeige von Version 1.0.2 und die ausgeblendete Auftragsmeldung nach dem Auslesen und Schreiben in der Übersicht.
- Alle 58 Python-Tests einschließlich der Modbus-TCP- und RTU-over-TCP-Proxy-Integration bestanden.
- Die Pakete meldeten Version 1.0.2 auf macOS unter ARM64 und x86-64 sowie unter Linux ARM64. Die Dienste ließen sich nach dem Auslesen im Simulator beenden. Das Windows-x64-Archiv wurde auf Integrität und Übereinstimmung mit den Quelldateien geprüft.

## Release v1.0.1 · 16. Dezember 2026

- Alle 58 Python-Tests bestanden. Sie decken den direkten RTU-over-TCP-Transport, die Wiederverbindung nach Fehlern, das verifizierte Schreiben und die beiden Proxy-Transporte ab.
- Der vollständige Chrome-Browsertest prüfte die Versionsanzeige, die Zeitstempel an den Registern, die Auswahl des Direktmodus und die Sicherung und Wiederherstellung der Übersichtseinstellungen.
- Das Linux-Paket startete unter ARM64 und x86-64. App-Icon, natives Fenster und das Beenden des Dienstes bei einem laufenden Geräteauftrag wurden unter Debian ARM64 geprüft.
- Das signierte macOS-Paket startete auf Apple Silicon und unter x86-64 via Rosetta. Auf beiden Architekturen wurden Auslesen, Schreiben mit Rücklesen, Konfigurationssicherung und Beenden am Simulator geprüft.
- Das Windows-x64-Archiv wurde auf Integrität und Übereinstimmung mit den Quelldateien geprüft. Ein Lauf unter Windows steht aus.

## Release v0.9.6 · 15. Dezember 2026

- Alle 43 Python-Tests bestanden. Die Proxy-Integration prüfte Modbus TCP und RTU over TCP mit lokalen Simulatoren.
- Chrome, Firefox und Opera bestanden den vollständigen Browsertest. Vivaldi und System-WebKit prüften den Reiter Überwachung beziehungsweise Monitoring, die aufklappbaren Geräteaufträge und den Diagrammtitel Temperaturverläufe.
- Das entpackte Linux-Paket startete über Start.sh in ARM64- und x86-64-Linux-Containern. Der XDG-Datenpfad, zwei vollständige Leseaufträge und ein Schreibtest mit Rücklesen wurden je Architektur geprüft.
- Der macOS-Dienst startete auf Apple Silicon und unter x86_64 via Rosetta. Beide Architekturen lasen und schrieben im Simulator. Die Signatur, das Icon und die Paketdateien wurden geprüft. Das Windows-x64-Archiv wurde auf Integrität und Übereinstimmung mit den Quelldateien geprüft. Ein Start unter Windows steht aus.

## Release v0.9.5 · 15. Dezember 2026

- Alle 43 Python-Tests bestanden. Die Proxy-Integration prüfte Modbus TCP und RTU over TCP mit lokalen Simulatoren.
- Chrome, Firefox und Opera bestanden den vollständigen Browsertest. Vivaldi und System-WebKit prüften die modellabhängige Simulatorbezeichnung, den Sprachwechsel und die Versionsnummer in der Fußzeile.
- Der Dienst aus dem macOS-Paket startete auf Apple Silicon und unter x86_64 via Rosetta. Beide Architekturen lasen und schrieben im Simulator mit bestätigtem Rücklesen. Signatur, Icon und Paketdateien wurden geprüft. Das Windows-x64-Archiv wurde auf Integrität und Übereinstimmung mit den Quelldateien geprüft. Ein Start unter Windows steht aus.

## Release v0.9.4 · 15. Dezember 2026

- Alle 43 Python-Tests bestanden. Beim Löschen eines Messstands prüft der Dienst Bestätigung und Verbindungsprofil. Der Test kontrolliert, dass ein Löschauftrag für einen Messstand eines anderen Profils keine Daten entfernt.
- Chrome, Firefox und Opera prüften Titel, Konfiguration und Wartung. Ausgangsstand und Vergleichsstand waren auch ohne gespeicherte Messstände sichtbar. Zwei gespeicherte Stände ließen sich vergleichen und einzeln löschen. Jede Angabe der Wiederherstellungsvorschau stand in einer eigenen Zeile.
- Die macOS-App startete auf arm64 und unter x86_64 via Rosetta. System-WebKit prüfte Titel, Navigation und Wartungsfelder. Die macOS-Signatur und die Windows-ZIP wurden geprüft. Die Modbus-Tests verwendeten Simulatoren.

## Release v0.9.3 · 15. Dezember 2026

- Alle 42 Python-Tests bestanden. Die neue Kalenderprüfung deckt Kommentare nach einem Dienstneustart, nach Umordnung der Einträge und nach erfolgreich nachgeholtem Rücklesen ab. Reine Kommentaränderungen erzeugen keinen Modbus-Schreibzugriff.
- Chrome, Firefox und Opera prüften Feiertage und Ferien mit Datum, Regelkreisen und Kommentar in der Vorschau. Die Vorschau und der Rücksprung zur Eingabe lösten keinen Schreibauftrag aus. Nach bestätigtem Schreiben blieb der Kommentar beim erneuten Öffnen erhalten. Die Vorschau wurde auch bei 390 Pixeln Breite geprüft.
- Die macOS-App startete auf arm64 und unter x86_64 via Rosetta. System-WebKit prüfte die Vorschau vor dem Schreiben. Die Paketdateien, das Finder-Icon und die macOS-Signatur wurden geprüft. Die Schreibtests verwendeten Simulatoren.

## Release v0.9.2 · 15. Dezember 2026

- Alle 39 Python-Tests bestanden. Dazu gehören die Proxy-Tests für Modbus TCP und RTU over TCP mit lokalen Simulatoren. Beide Firmwareprofile wurden mit Anzeigeauswahl, Auto/Standby/Day/Night, Kalenderbearbeitung, Desinfektionsparametern und Wiederherstellung geprüft.
- Der Test zum Stationswechsel verwarf einen Regler mit abweichender Regler-ID. Nach der verifizierten Änderung blieben Messverlauf und Geräteauswahl verfügbar. Eine verlorene Neustartbestätigung führte zu einer erneuten Prüfung der Erreichbarkeit ohne erneuten Neustartauftrag.
- Chrome, Firefox und Opera bestanden die vollständigen Browsertests. Die gepackte macOS-App startete auf arm64 und unter x86_64 via Rosetta. Vivaldi und System-WebKit prüften die Geräteauswahl und den Kalenderdialog. Die Signatur, das Finder-Icon und die Übereinstimmung der Programmdateien in den Paketen wurden geprüft.
- Die Schreib- und Neustarttests verwendeten Simulatoren. Ein Start des Pakets unter Windows und ein Test der neuen Funktionen am physischen Regler stehen aus.

## Release v0.9.1 · 14. Dezember 2026

- Alle 35 Python-Tests bestanden. Für FW 3.11 und FW 2.14 wurden CO1‑F01, CO1‑F02 und CO1‑F03 am Simulator geschrieben und zurückgelesen. Ein Tagesprogramm wurde trotz verlorener Schreibbestätigung genau einmal übertragen. Der Dienst wies ein viertes Zeitintervall, ein ungültiges Sommerdatum und eine unbekannte Datalogging-Quelle zurück.
- Chrome, Firefox und Opera prüften den Baum für Anlage 2.1, Funktionsblöcke, Zeitprogrammeditor, Bestätigung und Rücklesen im Simulator. Die macOS-Paketprüfungen liefen unter arm64 und unter x86_64 via Rosetta. System-WebKit öffnete den korrigierten Baum und beide Editortypen. Signatur, Windows-ZIP und die Übereinstimmung der Programmdateien mit dem Quellcode wurden geprüft.

## Release v0.9 · 14. Dezember 2026

- Alle 33 Python-Tests bestanden. In beiden Firmwareprofilen wurden die Reglerwerte gelesen und eine neu freigegebene Vorlaufgrenze geschrieben und zurückgelesen. Versuche außerhalb der gekoppelten Grenzwerte und der Fußbodenheizungsgrenze wurden abgefangen.
- Die Auftragsliste zeigte zehn Einträge. Nach bestätigtem Leeren erschienen neue Aufträge wieder. Schreibbelege blieben abrufbar, auch nach Neustart. Das Leeren während eines Schreibauftrags ließ den laufenden Auftrag sichtbar.
- Der Browsertest in Chrome, Firefox und Opera prüfte die feste Navigation beim Scrollen, zwei Spalten im Desktopfenster, eine Spalte auf dem schmalen Bildschirm, die aufklappbaren Gruppen, einen geänderten Regelparameter mit Rücklesen, die Fußzeile und das Leeren der Aufträge.
- Die signierte macOS-App las und änderte Reglerwerte am Simulator unter arm64 und unter x86_64 via Rosetta. System-WebKit zeigte die feste Navigation, die Zweispaltenansicht und die Fußzeile. Das Leeren der Aufträge funktionierte auch dort. Das Windows-Archiv wurde auf Integrität und Übereinstimmung mit den Quelldateien geprüft.

## Release v0.8 · 14. Dezember 2026

- Alle 31 Python-Tests bestanden. Sie decken vorhandene und neue Temperatur-Ausreißer, beide Reset-Varianten, getrennte Reglerprofile, Schreibschutz bei Profilabweichung sowie Sicherung und Wiederherstellung am Simulator ab.
- Der Originalexport für FW 2.14 wurde eingelesen, archiviert und in der Vergleichsvorschau geöffnet. Der Download stimmt bytegenau mit der Eingabe überein. Das Profil lieferte im Simulator bei zwei aufeinanderfolgenden Leseläufen 13 Messpunkte und in der Konfigurationssicherung 431 Werte.
- Chrome, Opera und Firefox bestanden den erweiterten Browsertest mit sieben unterscheidbaren Linienfarben, beiden Sprachen, schmaler Ansicht, Profilwechsel, Reset und der Auswahl beim Schließen der Oberfläche.
- Das macOS-Fenster wurde mit System-WebKit geprüft. Abbrechen ließ das Fenster geöffnet, Weiterlaufen ließ den Dienst erreichbar und Dienst beenden schloss den Dienst. Die beiden Architekturvarianten des signierten Pakets liefen auf Apple Silicon, für x86_64 über Rosetta. Das Paket enthält das Finder-Symbol.
- Das Windows-Archiv wurde mit den geprüften Laufzeitdateien erstellt und auf Integrität sowie Übereinstimmung mit dem Quellcode geprüft. Ein Lauf auf Windows und ein Test am physischen Regler mit FW 2.14 stehen aus.

## Konfigurationssicherung · Version 0.2.0 · 13. Dezember 2026

- Der reale 5573-1 mit Firmware 3.11 und Anlage 2.1 lieferte über den vorhandenen Proxy alle 465 Katalogwerte. Der Referenzlauf dauerte 12,13 Sekunden bei 55 Modbus-Anfragen ohne Wiederholung oder Timeout.
- Alle 27 automatisierten Tests bestanden. Die neuen Tests decken persistent herunterladbare Sicherungen, unveränderte TROVIS-VIEW-Originale, eine veraltete Vorschau, die Integritätsprüfung, fehlende und schreibgeschützte Felder, abhängige Sollwertgrenzen und die Rücklesekontrolle für FC16-Tagesprogramme mit verlorener Empfangsbestätigung ab.
- Firefox 153 im Playwright-Testbuild lud die Sicherung nach einem Seitenreload herunter, verglich sie nach einer simulierten Änderung und stellte den Ausgangswert wieder her. Eine abgebrochene Bestätigung löste keinen Schreibauftrag aus.
- Der Schreibtest lief am Simulator. Details zu den erfassten und direkt einspielbaren Einstellungen stehen im [Konfigurationsumfang](COVERAGE.md).

**Umgebung** · macOS 14.8.9 auf Apple Silicon. Die Funktionsprüfungen verwendeten einen lokalen Modbus-Simulator. Alle Schreibzugriffe in diesen Prüfungen betrafen simulierte Werte.

## Hardwareprüfung · Erkennung und zweites Auslesen

Der physische 5573-1 meldete via Modbus TCP auf Port 7113 und Unit-ID 247 die Identitätswörter 5573, 21 und 311. Mit dem korrigierten Profil wurden zweimal unmittelbar hintereinander alle 13 unterstützten Datenpunkte gelesen. Beide Aufträge sendeten je 12 Anfragen über dieselbe Verbindung. Dauer 2,22 und 2,25 Sekunden, je null Retries, Timeouts und Neuverbindungen. Der Hardwaretest war rein lesend.

## Anwendung und Transport

Im gemeinsamen Abschlusslauf mit Python 3.12.16 bestanden alle 21 Tests. Das sind 19 Anwendungs- und Transporttests sowie zwei Integrationstests mit dem tatsächlichen TROVIS-Proxy 1.2.6. Die beiden Proxytests sind in einer Installation ohne dessen Quellcode optional.

| Prüfung | Beobachtung |
|---|---|
| 100 vollständige Auslesevorgänge über die HTTP-API | 13 Profilpunkte pro Auftrag, jeder Lauf sendete frische Modbus-Anfragen. Eine durchgehende Verbindung zum Simulator. |
| Fragmentierung, verspätete Antwort, Verbindungsabbruch und falsche Transaktionsnummer | Passende Antworten wurden geprüft. Ungültige Streams wurden geschlossen. Nachfolgende Aufträge konnten weiterlaufen. |
| Profilprüfung | Ein abweichendes Firmwarewort verhinderte den Schreibzugriff. |
| Schreiben und Wiederherstellen | Vorwertprüfung und Rücklesen erfolgreich. Ein Konflikt mit dem aktuellen Wert führte zum Abbruch. |
| Verlorene Schreibbestätigung | Genau eine Mutation im Simulator. Der Dienst stellte den übernommenen Wert durch Auslesen fest. Bei zunächst unmöglichem Rücklesen konnte der nächste Auftrag den Zustand aufklären. |
| Neuladen und doppelte Bestätigung während eines Schreibvorgangs | Derselbe Auftrag blieb abfragbar. Erneutes Absenden mit derselben Auftragskennung erzeugte keinen zweiten Schreibzugriff. |
| Neustart und Profilwechsel | Schreibbelege und Parametersätze blieben erhalten. Simulatorwerte wurden dem Proxy-Profil nicht zugeordnet. |

### Durch den tatsächlichen Proxy

Die Anwendung lief im **Proxy-Modus**. Die Netzverbindungen blieben auf dem Testrechner. Zwei vollständige Lesevorgänge (je 12 frische Anfragen für Identität und 13 Punkte) und zwei Schreibvorgänge (20,0 → 20,5 → 20,0 °C, jeweils zurückgelesen) verwendeten je Test dieselbe Controllerverbindung. In beiden Durchläufen ergaben sich insgesamt 32 Telegramme und jeweils null Timeouts und null Retries.

| Transport hinter dem Proxy | Dauer der beiden Vollauslesungen im Test |
|---|---|
| Modbus TCP | 0,070 s und 0,068 s |
| RTU over TCP mit fragmentierten Antworten | 0,091 s und 0,089 s |

Die Zeiten stammen aus einer Loopback-Simulation. Die interne Ursache des zweiten fehlgeschlagenen Lesevorgangs in der Windows-Referenzsoftware ist weiterhin offen.

## Browser

| Umgebung auf macOS 14.8.9 | Tatsächlicher Test |
|---|---|
| Google Chrome 158.0.8127.108 | Produkttest. Zweifaches Auslesen, Schreiben mit Rücklesen, Tab neu laden, Parametersätze vergleichen, Deutsch/Englisch und schmale Ansicht bestanden. |
| Vivaldi 8.1.4087.64 | Derselbe Produkttest im Vivaldi-Fenster bestanden. |
| Opera 131.0 | Derselbe Produkttest bestanden. |
| Firefox 153.0 | Playwright-Testbuild. Zweifaches Auslesen, Schreiben, Rücklesen, Neuladen, Sprachwechsel, 48-Stunden-Verlauf und Ansicht mit 390 px bestanden. |
| WebKit von macOS | Isolierte WKWebView. Lesen, Schreiben, Rücklesen, Parametersatzvergleich, beide Sprachen und schmale Ansicht bestanden. |
| Safari 26.6.1 | Im Safari-Produkt nicht automatisiert. Safari-WebDriver war deaktiviert. |
| Windows 10/11 und Intel-Mac | Produkt- und Browserabnahme auf diesen Systemen offen. |

## Startpakete

- **macOS Universal 2** · Archiv entpackt, lokale Ad-hoc-Signatur geprüft, beide Architekturen vorhanden. Je zwei vollständige Lesevorgänge aus dem Paket unter arm64 und unter x86_64 via Rosetta, jeweils ohne Timeout oder Retry. Beide Architekturen schrieben im entpackten Paket den Tagsollwert auf 20,5 °C und zurück auf 20,0 °C, jeweils mit bestätigtem Rücklesen. Ein zweiter Start erreichte dieselbe Instanz. Das Beenden über die lokale API funktionierte. Eine Apple-Notarisierung und ein Lauf auf physischer Intel-Hardware stehen aus.
- **Windows x64** · Python 3.14.11 inklusive SQLite und VC-Laufzeit mitgeliefert. Offizieller Python-Archivhash, PE-Architektur, Start- und Importpfade, ZIP-Integrität und Übereinstimmung der Anwendungsdateien geprüft. Der Offline-Build wurde zweimal byteidentisch erstellt. Ein physischer oder virtueller Windows-Testlauf steht aus.

## Reproduzieren

Aus dem Quellcodeordner heraus:

```sh
python3 -B -m unittest -v
```

Der optionale Proxy-Test benötigt dessen Python-Umgebung, einschließlich Abhängigkeiten, und den Pfad zum Proxy-Quellcode (Python 3.12+):

```sh
PYTHONPATH=/pfad/trovis-proxy/src python3 -B -m unittest -v test_proxy_integration
```

Der optionale Browsertest startet eine neue, isolierte Simulatorinstanz. Er benötigt Node.js, das Entwicklungspaket `playwright-core` und den passenden Testbrowser. In einer vorbereiteten Playwright-Umgebung:

```sh
node browser_smoke.cjs firefox
node browser_smoke.cjs chromium
node browser_smoke.cjs webkit
```

`BROWSER_EXE` kann für einen Chromium-Produkttest auf dessen Programmdatei zeigen, `PYTHON` auf das gewünschte Python. Für den rein lesenden Zweifachtest über den eigenen Proxy siehe [Startanleitung](README.de.md).

## English summary

The application and wire-level tests passed on an Apple Silicon Mac. One hundred consecutive complete reads used fresh requests on one simulated controller connection. Tests through the real proxy passed with both Modbus TCP and fragmented RTU-over-TCP downstream traffic. Simulated writes were verified by readback, including loss of a write acknowledgement.

Chrome, Vivaldi and Opera were tested as products. Firefox was tested using a Playwright build, and the system WebKit engine using WKWebView. Safari product automation was disabled. Two consecutive full reads passed on the physical controller through the proxy. Native Windows and Intel Mac execution and physical controller write permissions remain to be verified.

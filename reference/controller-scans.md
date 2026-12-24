# Register- und Coil-Scans weiterer TROVIS-Regler

Stand 23.12.2026. Grundlage sind die vom Anwender bereitgestellten
[Scanprotokolle](controller-scans-2026-12-23.txt), im Original unter dem Namen
`Trovis Register and Coil scans for different Trovis controllers with diffrent FW versions.txt`.
Aus der [GitHub-Diskussion #99](https://github.com/Tom-Bom-badil/samson_trovis_557x/discussions/99)
wurden zwei zusätzliche vollständige Scans des 5573 mit FW 3.11 in einer
[separaten Referenzdatei](controller-scans-discussion-99.txt) erfasst.
Die Auswertung bezieht sich auf den TROVIS-MANAGER-Quellstand `fbe76c0` (v1.1.1).

## Erfasste Regler und Adressabdeckung

Die Tabelle zählt für jeden Scan die unterschiedlichen ausgelesenen Adressen.
Die beiden letzten Spalten zählen die vom Manager verwendeten unterschiedlichen
Adressen, die innerhalb eines lesbaren Scanbereichs liegen. Es wurden
mehrfach verwendete Adressen jeweils nur einmal gezählt.

| Regler | FW | HW | Anlage | Scan | HR lesbar | CL lesbar | Profil 2.14 (498) | Profil 3.11 (552) |
|---|---|---|---|---|---:|---:|---:|---:|
| 5576 | 2.63 | 6.00 | 2.1 | vollständig | 6902 | 1083 | 498 | 552 |
| 5578 | 2.63 | 1.00 | 6.1 | vollständig | 7529 | 1475 | 498 | 552 |
| 5579 | 2.63 | 6.00 | 5.1 | vollständig | 6955 | 1193 | 498 | 552 |
| 5575 | 1.95 | unbekannt | unbekannt | unvollständig | 6618 | 384 | 498 | 521 |
| 5578 | 3.11 | 32.00 | 4.1 | vollständig | 7652 | 1492 | 498 | 552 |
| 5573 | 2.63 | 69.00 | 4.0 | vollständig | 6963 | 1083 | 498 | 552 |
| 5573 | 2.12 | 129.00 | 1.0 | vollständig | 6632 | 534 | 498 | 521 |
| 5573 | 2.33 | 135.00 | 2.1 | vollständig | 6854 | 537 | 498 | 523 |
| 5573-1004 | 3.11 | 69.00 | 2.1 | vollständig | 7038 | 1083 | 498 | 552 |
| 5573-1003 | 3.11 | 135.00 | 4.1 | vollständig | 7038 | 1083 | 498 | 552 |

Der Abgleich umfasst die Adressen aus `profile*.json`,
`config_catalog*.json` einschließlich Diagnostik, die 260 Wörter der
Wochen- und Kalenderprogramme aus `schedule_rules.py`, Identitätsregister,
die Betriebsartwerte und deren GLT-Coils sowie die in `controllers.py`
definierten Register für Stationsadresse, Regler-ID und Sonderfunktionen.
Auch Adressen aktuell inaktiver Regelkreise aus den Sicherungskatalogen
sind enthalten.

- Alle zehn Scans enthalten sämtliche Adressen der je 13 Dashboard-Messpunkte
  beider Profile, der 260 Zeitprogramm- und Kalenderwörter und des
  vollständigen 2.14-Katalogs mit 207 Einzelwerten.
- Bei den neun vollständigen Scans sind 6632 Holdingregister und 534 Coils
  durchgehend in der gemeinsamen Schnittmenge der lesbaren Adressbereiche.
- Der neuere Konfigurationskatalog verwendet 29 zusätzliche Coil-Adressen
  innerhalb von CL501–525, CL601–620 und CL801–802, die bei 5573 FW 2.12
  (Anlage 1.0) und FW 2.33 (Anlage 2.1) außerhalb der lesbaren Scanbereiche
  liegen. Die 29 Adressen beim 5575 sind durch Kommunikationsfehler ungeklärt.
  Bei 5573 FW 2.12 und 5575 fehlen zudem HR40074 und HR40077 für die
  effektiven Betriebsarten. Bei FW 2.33 sind diese beiden Register lesbar.
- Beim 5575 sind 9616 Coil-Adressen als ungeklärt ausgewiesen. Diese sind
  im Original ausdrücklich von bestätigter Nichtlesbarkeit unterschieden.

## Folgerungen für die Weiterentwicklung

- **5573 FW 2.33, Anlage 2.1** ist der naheliegende nächste Kandidat für
  eine Erweiterung des bestehenden FW-2.14-Profils. Modell und Anlage
  stimmen überein, alle 498 Adressen sind lesbar. Für das neue Profil
  sind die Zuordnung zu den TROVIS-VIEW-Gerätetabellen für FW 2.33, die
  Datentypen, Skalierungen, Wertebereiche, Funktionsabhängigkeiten und
  Schreibberechtigungen zu prüfen. Die effektiven Betriebsarten könnten
  zusätzlich anhand der Register HR40074/HR40077 geprüft werden.
- **5573 FW 2.12, Anlage 1.0** liegt im bereits akzeptierten Firmwarebereich
  2.10–2.19. Die Anlagenkennziffer weicht vom bestehenden Profil 2.1 ab.
  Insbesondere der Umfang von Reglerfunktionen, aktiven Kreisen und
  Zeitprogrammen muss an die Anlage 1.0 angepasst werden.
- **5573 FW 2.63, Anlage 4.0** liefert einen Ausgangspunkt für die Firmwarefamilie
  2.6x. Die bereits vorliegenden Scans für 5576, 5578 und 5579 FW 2.63
  liefern weitere Vergleichsdaten der Gerätegeneration. Die exakten
  Regler- und Anlagenzuordnungen für FW 2.61 und 2.62 bedürfen eigener
  Quellen.
- **5578 FW 3.11, Anlage 4.1** besitzt sämtliche verwendeten Adressen
  des 3.11-Profils. Die Scans für 5578 FW 2.63 Anlage 6.1 zeigen zusätzliche
  Regelkreisbereiche. Ein eigenes Modell- und Anlagenprofil kann auf den
  vorhandenen Implementierungen aufbauen, sobald die konkreten
  Geräteparameter und Schreibfreigaben zugeordnet sind.
- **5576, 5579 und 5575** können ebenfalls auf der gemeinsamen Basis
  weiter untersucht werden. Beim 5575 ist dabei die unvollständige
  Coil-Abdeckung besonders zu berücksichtigen.

Bei Erweiterungen sind Modell, Firmware, Hardwarestand, Anlagenkennziffer
und Regelkreiseinstellungen aus dem Originalscan zu berücksichtigen.
Die Scanbereiche belegen die Adresslesbarkeit. Die Bedeutung, Skalierung
und zulässigen Schreibwerte, die Wirksamkeit von Änderungen und die
Gültigkeit von zusammenhängenden Mehrregister- oder Coil-Lesezugriffen
müssen anhand der gerätespezifischen Dokumentation und geeigneter Tests
untersucht werden. Insbesondere können lesbare Adressen auch inaktive
Funktionen enthalten. Die Modbus-Identitätswörter sind für neue Profile
gesondert zu prüfen.

## Ergänzende Erkenntnisse aus der GitHub-Diskussion

- Der eigene Scan des 5573-1004 (FW 3.11, HW 69, Anlage 2.1) lief
  am 23.11.2026 über TROVIS Proxy und USR-TCP232-E2 vollständig durch.
  Der 5573-1003 (FW 3.11, HW 135, Anlage 4.1) erreichte am 24.11.
  nach zwei unvollständigen Versuchen einen vollständigen Scan,
  nachdem der Anwender den WLAN-Energiesparmodus seines ESP32
  deaktiviert hatte. Beide erfolgreichen Scans enthalten alle 552
  Manager-Adressen des 3.11-Profils. Die vorläufigen Scans der Anlage
  4.1 werden als Kommunikationsdiagnostik betrachtet und sind hier
  durch das vollständige Ergebnis ersetzt. [Beiträge in Diskussion #99](https://github.com/Tom-Bom-badil/samson_trovis_557x/discussions/99)
- Die ältere Firmware vor 2.20 ist laut Entwickler der HA-Integration
  besonders anfällig für abweichende Registerbelegungen und fehlende
  Coil-Bereiche. Auch die unterschiedlichen TROVIS-VIEW-Bestände
  für die Firmwaregenerationen vor und ab 2.20 sind für neue Profile
  zu berücksichtigen. [Diskussion #99](https://github.com/Tom-Bom-badil/samson_trovis_557x/discussions/99)
- Die Firmwareübersicht beschreibt Änderungen und Einschränkungen pro
  Hardwarevariante, darunter die Sonderfälle des 5573-110x und der
  5578-E-Untermodelle. Bei der Übernahme neuer Firmwarebereiche sind
  diese Varianten anhand der passenden Herstellerunterlagen zu prüfen.
  [Firmwarehistorie](https://github.com/Tom-Bom-badil/samson_trovis_557x/wiki/firmwares)
- Für die vorhandenen und zukünftigen Kataloge sind zwei konkrete
  Punkte aus der Referenzbibliothek als Prüfaufgaben festgehalten.
  Ab der Firmwaregeneration 2.5x ändert sich die Bedeutung von COx F02
  zur witterungsgeführten Regelung. CL1026 als Konfigurationsschalter
  und die neueren Status-Coils CL2102/2202/2302 sind getrennt zu
  untersuchen. Für HR40118 nennt die Referenz ab FW 2.51 Schritte von
  0,1 K/h und einen unteren Grenzwert von 0,2 K/h. Der aktuelle
  3.11-Katalog verwendet noch Schritte von 1 K/h und einen unteren
  Grenzwert von 1 K/h. Die korrekte Rohwertskalierung sowie
  Schreibgrenzen sind mit der Modbus-Tabelle und dem Regler abzugleichen.
  Der gemeinsame Handbetriebsstatus CL5 für 5573/5573-1 ist ein weiterer
  Kandidat für die künftige Anzeige. [Modell- und Firmwareabweichungen der Referenzbibliothek](https://github.com/Tom-Bom-badil/trovis-modbus_python-library/blob/main/src/trovis_modbus/configurations/overrides.py)
- Beim OEM-Gerät 5575 mit FW 1.95 wurde die fehlende Aktualisierbarkeit
  mit einer Standard-Firmware berichtet. Ein Firmwarewechsel ist
  daher keine allgemeine Voraussetzung für die Nutzung älterer
  Geräteprofile. [Diskussion #99](https://github.com/Tom-Bom-badil/samson_trovis_557x/discussions/99)

## Abgleich mit SAMSON-Unterlagen am 23.12.2026

### HR40118 – Verzögerte Außentemperaturanpassung

Das SAMSON-Handbuch EB 5573-1 (FW 3.10, S. 11, 117 und 157) bestätigt
die feinere Auflösung ab FW 2.51 und den Einstellbereich 0,2–6,0 K/h
für CO5 F05/F06. [SAMSON-Handbuch](https://leusch.samsongroup.com/document/e55731de_3.10.xx.pdf#page=117)

Die TROVIS-VIEW-4.100-Datei `Trovis5573_1.xml` enthält für die
Parameter 735 und 736 dieselbe interne Position 83. Ihre
versionsabhängige Tabelle bestätigt für FW 3.08, 3.09, 3.10 und 3.11
jeweils den Rohwertbereich 2–60 und den Faktor 0,1. Für den
Firmwarezweig 2.10–2.19 gilt hingegen der Rohwertbereich 1–6
und Faktor 1.

Ein tatsächlicher Modbus-Export des FW-3.11-Reglers (Anlage 2.1)
vom 23.12.2026 enthält für HR40118 den Rohwert 30. Der
TROVIS-VIEW-Originalexport desselben Reglers vom selben Tag
enthält bei den Einträgen 735 und 736 ebenfalls 30 und
die Gerätetabelle ergibt daraus 3,0 K/h. Auch die älteren
Originalexporte mit FW 3.09 und 3.11 enthalten diesen Wert.
Die ältere SAMSON-Registertabelle der Revision 2.54 gibt
für HR40118 noch ganzzahlige Werte 1–6 an. Dieser ältere Eintrag
bildet die aktuelle Auflösung des 3.11-Reglers nicht ab.

**Umsetzung in v1.1.2.** Der 3.11-Katalog verwendet den Faktor 0,1,
den Wertebereich 0,2–6,0 K/h, die Schrittweite 0,1 K/h und den
Simulator-Rohwert 30. CO5 F05/F06 teilen das Register HR40118.
Die Feldbeschreibung mit dem früheren Faktor 1 kann im 3.11-Profil
beim Einlesen einer älteren JSON-Sicherung zugeordnet werden. Der
Rohwert 30 wird als 3,0 K/h interpretiert und für die Wiederherstellung
direkt verwendet. Das 2.14-Profil verwendet ganzzahlige Werte von
1 bis 6 K/h. Beim Zuordnen der TROVIS-VIEW-Originalwerte ist die
gemeinsame Parameterposition unter den beiden Item-IDs zu beachten.

### CO1 F02 – Außensensor / Witterungsführung

Die Firmwarehistorie im SAMSON-Handbuch (FW 3.10, S. 11) bestätigt,
dass F02 ab FW 2.51 die Witterungsführung steuert. In der
Funktionsblockliste auf S. 150 heißt F02 weiterhin "Außensensor".
Die TROVIS-VIEW-4.100-Gerätebäume der FW-3.11-Variante benennen
den Block ebenfalls als Außensensor AF1, `_PARAMETER`-ID 302.
Die Modbus-Tabellen 2.14 und 2.54 weisen CL1026 als
beschreibbaren Konfigurationsschalter aus. Im tatsächlichen
FW-3.11-Export vom 23.12.2026 sind sowohl CL1026 als auch der
TROVIS-VIEW-Eintrag 302 auf 1 gesetzt.
[Handbuch, Funktionsblockliste](https://leusch.samsongroup.com/document/e55731de_3.10.xx.pdf#page=150)

Die bestehende GUI verwendet F02 bereits für die Umschaltung
zwischen Festwert- und witterungsabhängigen Heizkreisparametern.
Seit v1.1.2 erläutert ein Hinweis im 3.11-Profil, dass F02 die
witterungsgeführte Regelung aktiviert. Der Konfigurationsschalter
verwendet CL1026. CL2102/2202 sind
in der älteren Registertabelle separat aufgeführt. Eine
Umstellung auf diese Adressen wäre ohne gerätebezogenen
Funktionsnachweis nicht begründet.

### CL5 – Handbetrieb

Die SAMSON-Coil-Tabellen FW 2.14 und Revision 2.54 weisen CL5 als
lesbaren gemeinsamen Handbetriebsstatus aus (RO=1). Die
vollständigen Scans bestätigen die Lesbarkeit. Eine zusätzliche
Statusanzeige wäre möglich. Der Eintrag ist eine optionale
Erweiterung der Anzeige, keine notwendige Fehlerkorrektur.

## Erneuter Abgleich

Im Repository ausführen:

```bash
python3 -B reference/compare_controller_scans.py
```

Der Abgleich liest die Originalbereiche und die aktuellen Manager-Profile,
ohne eine Verbindung zu einem Regler aufzubauen. Die im Scan angegebenen
Bereiche sind inklusive ihrer Endadressen. Die Scan-HR-Notation entspricht
für die verglichenen Adressen der PDU-Adresse plus 40001, bei Coils gilt
PDU plus 1. Für Scan-HR ab 50000 nennt das Protokoll zusätzlich den
ursprünglichen SAMSON-Adresswert durch Addition von 360000. Diese
Normalisierung ist bei späteren Erweiterungen zu berücksichtigen.

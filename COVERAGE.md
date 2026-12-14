# Konfigurationssicherung · TROVIS Web v0.9

Der Regler wird vor jeder Sicherung, Vorschau und Wiederherstellung anhand seiner Modbus-Kennwörter geprüft. Sicherungen gelten für das jeweilige Reglerprofil.

## TROVIS 5573-1 · Firmware 3.11 · Anlage 2.1

| Bereich | Gesicherte Modbus-Werte | Wiederherstellung in der App |
|---|---:|---|
| Heizkreise 1 und 2, Warmwasser, Funktionsblöcke und Modbus-Adresse | 205 | 124 einzeln freigegebene Werte. Dazu gehören Raum- und Warmwassersollwerte, Heizkennlinien, Temperaturgrenzen und Werte für die Regelung. |
| Wochenprogramme HK1, HK2, Warmwasser und Zirkulation | 168 | 28 Tagesprogramme mit sechs Wörtern je Tag. Maximal drei Nutzungsintervalle je Tag. |
| Wochenprogramm Zählerbus | 42 | Wird gesichert. Änderungen am Zählerbus werden vor Ort geprüft. |
| Feiertage, Ferien und zugehörige Kreiszuordnung | 50 | Werden als Rohwerte gesichert. Die Zuordnung der Ferienregister auf Anlage 2.1 bleibt für Schreibzugriffe offen. |
| **Summe** | **465** | **292 direkt beschreibbare Werte**, vorbehaltlich Schreibfreigabe des Reglers und gültiger Abhängigkeiten. |

Die JSON-Datei enthält die Werte vor der Skalierung, die Registerbelegung, Zeitstempel, Modellkennung, Anlagenkennziffer und Firmware. Bei fehlenden Werten protokolliert die App jedes nicht gelesene Feld. Ältere JSON-Sicherungen mit kompatiblen Felddefinitionen können auch nach einer Katalogerweiterung als Vorschau geöffnet werden.

Vor dem Schreiben liest die App die Konfiguration erneut. Sind Werte seit der Vorschau geändert worden, muss der Vergleich wiederholt werden. Die App speichert eine Sicherung des aktuellen Stands, verifiziert die geschriebenen Werte und prüft das Ergebnis abschließend über den Konfigurationskatalog. Tagesprogramme werden in einem einzigen FC16-Auftrag gesetzt. Die lokale Auftragsliste zeigt die Sicherung vor der Wiederherstellung sowie bestätigte, fehlgeschlagene und übersprungene Einträge.

## TROVIS 5573 · Firmware 2.14 · Anlage 2.1

Der Katalog enthält 431 Modbus-Werte. Davon sind 171 Werte in den Registertabellen für FW 2.14 belegt. Hinzu kommen 260 Wörter der Wochen- und Kalenderprogramme. Die App kann 123 einzeln zugeordnete Felder und 168 Wörter für 28 Tagesprogramme wiederherstellen, sofern der Regler die Schreibzugriffe erlaubt. Die direkte Sicherung und Wiederherstellung wurden für FW 2.14 am Simulator geprüft.

## Direktes Bearbeiten

Die Reglerwerte enthalten die einzeln zugeordneten Werte des gewählten Profils. Für zusätzliche Schreibfreigaben wurde `RO=0` in den Modbus-Tabellen mit den numerischen Einträgen des jeweiligen TROVIS-VIEW-Gerätebaums abgeglichen. Bei zwei Quellen gilt der gemeinsame Wertebereich. Für den Nachlauffaktor der Speicherladepumpe belegt die FW-2.14-Registertabelle den direkten Zugriff über HR41805. Vor dem Schreiben prüft die App gekoppelte Grenzwerte und bei aktiver Fußbodenheizung die Obergrenzen für Vorlauftemperatur und Heizkennliniensteigung. Die Wochenprogramme werden als vollständige Tagesblöcke wiederhergestellt. Einzelne Desinfektionszeiten mit uneindeutiger Kodierung bleiben lesbar. [SAMSON EB 5573-1, Abschnitt 16.2](https://www.samsongroup.com/document/e55731de_3.10.xx.pdf#page=109)

## TROVIS-VIEW-Original

Der Export für FW 3.11 enthält 721 Parametereinträge, der Export für FW 2.14 enthält 652. Beide enthalten ein eingebettetes Konfigurationsabbild mit 4.096 Bytes. Die App kann die Dateien prüfen, archivieren, anzeigen und bytegenau wieder herunterladen. Die Vergleichsvorschau verwendet belegte Zuordnungen zu freigegebenen Modbus-Einstellungen. Sie nennt die Zahl der übrigen Originaleinträge.

Für eine vollständige Wiederherstellung des Herstellerabbilds ist das unveränderte Original für TROVIS-VIEW aufzubewahren. Zu den weiteren Originaleinträgen gehören Funktionsblockparameter ohne belegte Modbus-Adresse sowie gerätespezifische Daten und Einstellungen für den Zugriff. Für die Vollübertragung des Abbilds über die genutzte Modbus-Schnittstelle liegt kein verifizierter Ablauf vor.

## Nachweise

- SAMSON TROVIS-VIEW 4.100, Gerätemodul `Trovis5573_1.zip`, Parameter- und Funktionstabellen für Firmware 311. Interne Item-IDs stammen aus dem XML. Die Modbus-Adresse wird getrennt belegt.
- SAMSON-Registertabellen `STR_HoldingReg.txt` und `STR_Coils.txt` der Revision 2.54 als Adressreferenz. Die ausgewählten Lesezugriffe wurden auf dem 5573-1 mit Firmware 3.11 geprüft. Auslesbare Register und Schreibfreigaben sind eigenständige Eigenschaften.
- SAMSON, *Zugriff auf die Zeitprogramme der Fernheizungsregler der Serie 5500 ohne Modbus-Sonderfunktion*, 16.09.2020, Seiten 1–4. Die Byte- und Bitreihenfolge der Wochenprogramme wurde am Regler und am Originalexport verglichen.
- Produktunterlagen und Firmware. [SAMSON Download-Center](https://www.samsongroup.com/de-de/support-ressourcen/download-center?tx_solr%5Bpage%5D=6)

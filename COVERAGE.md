# Parameter und Konfigurationssicherung · TROVIS Web v0.9.1

Der Regler wird vor jeder Sicherung, Vorschau und Wiederherstellung anhand seiner Modbus-Kennwörter geprüft. Sicherungen gelten für das jeweilige Reglerprofil.

## TROVIS 5573-1 · Firmware 3.11 · Anlage 2.1

| Bereich | Gesicherte Modbus-Werte | Wiederherstellung in der App |
|---|---:|---|
| Einzelne Katalogwerte einschließlich Funktionsblöcken und Datalogging | 241 | 177 einzeln freigegebene Einstellungen für Anlage 2.1 |
| Wochenprogramme Heizkreis Rk1, Trinkwasserkreis und Zirkulationspumpe | 126 | 21 Tagesprogramme mit sechs Wörtern je Tag und bis zu drei Nutzungszeiten je Tag |
| Wochenprogramme Heizkreis Rk2 und Zählerbus | 84 | Register für Sicherung und Vergleich mit früheren Versionen |
| Feiertage, Ferien und zugehörige Kreiszuordnung | 50 | Rohwerte |
| **Summe** | **501** | **303 direkt beschreibbare Registerwerte**, vorbehaltlich Schreibfreigabe des Reglers und gültiger Abhängigkeiten |

Die JSON-Datei enthält die Werte vor der Skalierung, die Registerbelegung, Zeitstempel, Modellkennung, Anlagenkennziffer und Firmware. Bei fehlenden Werten protokolliert die App jedes nicht gelesene Feld. Ältere JSON-Sicherungen mit kompatiblen Felddefinitionen können auch nach einer Katalogerweiterung als Vorschau geöffnet werden.

Vor dem Schreiben liest die App die Konfiguration erneut. Sind Werte seit der Vorschau geändert worden, muss der Vergleich wiederholt werden. Die App speichert eine Sicherung des aktuellen Stands, verifiziert die geschriebenen Werte und prüft das Ergebnis abschließend über den Konfigurationskatalog. Tagesprogramme werden in einem einzigen FC16-Auftrag gesetzt. Die lokale Auftragsliste zeigt die Sicherung vor der Wiederherstellung sowie bestätigte, fehlgeschlagene und übersprungene Einträge.

## TROVIS 5573 · Firmware 2.14 · Anlage 2.1

Der Katalog enthält 467 Modbus-Werte. Davon sind 207 einzelne Katalogwerte und 260 Wörter der Wochen- und Kalenderprogramme. Für Anlage 2.1 stehen 146 einzelne Einstellungen und 21 Tagesprogramme zum direkten Bearbeiten zur Verfügung. Die direkte Sicherung und Wiederherstellung wurden für FW 2.14 am Simulator geprüft.

## Direktes Bearbeiten

Der Baum für Anlage 2.1 folgt den Kategorien Konfiguration, Parameter, Zeitprogramme, Sensoren, Firmwareversion und Seriennummer, Erweiterte Anzeige sowie Datalogging. Die Funktionsblöcke der Gruppen CO1, CO4, CO5, CO6 und CO8 wurden mit dem Modbus-Schreibkennzeichen `RO=0` und dem für die Firmware passenden TROVIS-VIEW-Gerätebaum abgeglichen. Für Anlage 2.1 sind 65 Schalter bei FW 3.11 und 34 bei FW 2.14 freigegeben. CO1‑F01, CO1‑F02 und CO1‑F03 entsprechen CL1025 bis CL1027. Vor jeder Änderung wird der aktuelle Wert gelesen und der neue Wert nach dem Schreiben kontrolliert. Für Wochenprogramme prüft der Dienst den ganzen Tagesblock und schreibt die sechs Wörter zusammen.

Feiertage und Ferien erscheinen als Registerwerte. Für die Eingabe von Kalenderdaten, für Anzeigeplätze des Raumleitgeräts und für Änderungen am Modbus-Verbindungsmodus verwendet man TROVIS-VIEW. CO6‑F01 und CO6‑F02 bleiben im Baum lesbar, weil sie die Verbindung für die anschließende Rückleseprüfung verändern können. Die freigegebenen Datalogging-Felder betreffen die Reglerkonfiguration. Der in der Übersicht gezeigte Messverlauf wird von TROVIS Web aufgezeichnet.

Vor dem Schreiben prüft die App gekoppelte Grenzwerte und bei aktiver Fußbodenheizung die Obergrenzen für Vorlauftemperatur und Heizkennliniensteigung. Die Wochenprogramme bleiben auf maximal drei Nutzungszeiten je Tag begrenzt. [SAMSON EB 5573-1, Abschnitt 16.2](https://www.samsongroup.com/document/e55731de_3.10.xx.pdf#page=109)

## TROVIS-VIEW-Original

Der Export für FW 3.11 enthält 721 Parametereinträge, der Export für FW 2.14 enthält 652. Beide enthalten ein eingebettetes Konfigurationsabbild mit 4.096 Bytes. Die App kann die Dateien prüfen, archivieren, anzeigen und bytegenau wieder herunterladen. Die Vergleichsvorschau verwendet belegte Zuordnungen zu freigegebenen Modbus-Einstellungen. Sie nennt die Zahl der übrigen Originaleinträge.

Für eine vollständige Wiederherstellung des Herstellerabbilds ist das unveränderte Original für TROVIS-VIEW aufzubewahren. Zu den weiteren Originaleinträgen gehören Funktionsblockparameter ohne belegte Modbus-Adresse sowie gerätespezifische Daten und Einstellungen für den Zugriff. Für die Vollübertragung des Abbilds über die genutzte Modbus-Schnittstelle liegt kein verifizierter Ablauf vor.

## Nachweise

- SAMSON TROVIS-VIEW 4.100, Gerätemodul `Trovis5573_1.zip`, Parameter- und Funktionstabellen für Firmware 311. Interne Item-IDs stammen aus dem XML. Die Modbus-Adresse wird getrennt belegt.
- SAMSON-Registertabellen `STR_HoldingReg.txt` und `STR_Coils.txt` der Revision 2.54 als Adressreferenz. Die ausgewählten Lesezugriffe wurden auf dem 5573-1 mit Firmware 3.11 geprüft. Auslesbare Register und Schreibfreigaben sind eigenständige Eigenschaften.
- SAMSON, *Zugriff auf die Zeitprogramme der Fernheizungsregler der Serie 5500 ohne Modbus-Sonderfunktion*, 16.09.2020, Seiten 1–4. Die Byte- und Bitreihenfolge der Wochenprogramme wurde am Regler und am Originalexport verglichen.
- Produktunterlagen und Firmware. [SAMSON Download-Center](https://www.samsongroup.com/de-de/support-ressourcen/download-center?tx_solr%5Bpage%5D=6)

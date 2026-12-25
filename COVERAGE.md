# Parameter und Konfigurationssicherung · TROVIS MANAGER v1.1.3

Der Regler wird vor jeder Sicherung, Vorschau und Wiederherstellung anhand seiner Modbus-Kennwörter geprüft. Sicherungen gelten für das jeweilige Reglerprofil.

## TROVIS 5573-1 · Firmware 3.08–3.11 (Referenz 3.11) · Anlage 2.1

| Bereich | Gesicherte Modbus-Werte | Wiederherstellung in der App |
|---|---:|---|
| Einzelne Katalogwerte einschließlich Funktionsblöcken und Datalogging | 259 | 198 einzeln freigegebene Einstellungen für Anlage 2.1 |
| Wochenprogramme Heizkreis Rk1, Trinkwasserkreis und Zirkulationspumpe | 126 | 21 Tagesprogramme mit sechs Wörtern je Tag und bis zu drei Nutzungszeiten je Tag |
| Wochenprogramme Heizkreis Rk2 und Zählerbus | 84 | Register für Sicherung und Vergleich mit früheren Versionen |
| Feiertage, Ferien und zugehörige Kreiszuordnung | 50 | 20 Feiertage und zehn Ferienzeiträume |
| **Summe** | **519** | **374 direkt beschreibbare Registerwerte**, vorbehaltlich Schreibfreigabe des Reglers und gültiger Abhängigkeiten |

FW 3.08, 3.09 und 3.10 verwenden denselben Katalog. Die 249 mit Hersteller-IDs verknüpften Katalogpunkte besitzen in den jeweiligen TROVIS-VIEW-Gerätetabellen dieselben Zuordnungen und Zugriffskennzeichnungen wie die 3.11-Variante. Auslesen, Parametrierung, Sicherung und Wiederherstellung wurden für diese Versionen im Simulator geprüft. Die Hardwareprüfung steht aus.

Die JSON-Datei enthält die Werte vor der Skalierung, die Registerbelegung, Zeitstempel, Modellkennung, Anlagenkennziffer und Firmware. Der Abschnitt `dashboard` enthält die ausgewählten Gerätewerte, die Anordnung der Kopfzeilenwerte, Kurvenfarben und Linienmuster für die Verbindung. Diese Einstellungen sind Teil der Prüfsumme und werden in der Vorschau berücksichtigt. Bei fehlenden Werten protokolliert die App jedes nicht gelesene Feld. Ältere JSON-Sicherungen mit kompatiblen Felddefinitionen können auch nach einer Katalogerweiterung als Vorschau geöffnet werden.

Vor dem Schreiben liest die App die Konfiguration erneut. Sind Werte seit der Vorschau geändert worden, muss der Vergleich wiederholt werden. Die App speichert eine Sicherung des aktuellen Stands, verifiziert die geschriebenen Werte und prüft das Ergebnis abschließend über den Konfigurationskatalog. Tagesprogramme mit einem geänderten Register werden per FC06 geschrieben. Bei mehreren geänderten Registern verwendet der Dienst FC16 und prüft bei Modbus-Fehler 0x01 oder 0x0B den vollständig zurückgelesenen Tagesblock. Bei unveränderten Ausgangswerten kann der Dienst die geänderten Register einzeln schreiben, sofern jeder Zwischenschritt ein gültiges Tagesprogramm ergibt. Die lokale Auftragsliste zeigt die Sicherung vor der Wiederherstellung sowie bestätigte, fehlgeschlagene und übersprungene Einträge.

## TROVIS 5573 · Firmware 2.10–2.19 (Referenz 2.14) · Anlage 2.1

Der Katalog enthält 467 Modbus-Werte. Davon sind 207 einzelne Katalogwerte und 260 Wörter der Wochen- und Kalenderprogramme. Für Anlage 2.1 stehen 149 einzelne Einstellungen, 21 Tagesprogramme und beide Kalender zum direkten Bearbeiten zur Verfügung. Die direkte Sicherung und Wiederherstellung wurden für FW 2.14 am Simulator geprüft.

## Direktes Bearbeiten

Der Baum für Anlage 2.1 folgt den Kategorien Konfiguration, Parameter, Zeitprogramme, Sensoren, Firmwareversion und Seriennummer, Erweiterte Anzeige sowie Datalogging. Die Funktionsblöcke der Gruppen CO1, CO4, CO5, CO6 und CO8 wurden mit dem Modbus-Schreibkennzeichen `RO=0` und dem für die Firmware passenden TROVIS-VIEW-Gerätebaum abgeglichen. Für Anlage 2.1 sind 65 Schalter bei FW 3.11 und 34 bei FW 2.14 freigegeben. Die Oberfläche bündelt anhand der TROVIS-VIEW-Gerätetabellen die vorhandenen zugeordneten Register in den entsprechenden Funktionsblöcken. Die zugehörigen Felder werden abhängig vom ausgelesenen Funktionsblockwert oder der ausgewählten Änderung ein- und ausgeblendet. Für CO6 F10 sind die Zähleradressen, Typenschlüssel und Auslesemodi von WMZ1 bis WMZ6 (HR46470 bis HR46487) im Katalog des 5573-1 enthalten. HR46472 enthält auch die Tarifumschaltung von WMZ1 und wird deshalb als gemeinsame Auswahl dargestellt. Die Parameterzweige für RK1 und Trinkwasser führen die allgemeinen Einstellungen zusammen. Sensoren sind in Sensormesswerte und Betrieb gegliedert. Für CO5 F05/F06 ist der vorhandene Verzögerungswert gemeinsam dargestellt. CO1‑F01, CO1‑F02 und CO1‑F03 entsprechen CL1025 bis CL1027. Vor jeder Änderung wird der aktuelle Wert gelesen und der neue Wert nach dem Schreiben kontrolliert. Für Wochenprogramme prüft der Dienst vor und nach jedem Schreibauftrag den vollständigen Tagesblock. Einzelne Registeränderungen werden mit FC06 übertragen. Bei Mehrregisteränderungen wird FC16 bevorzugt, bei einem geeigneten Übertragungsfehler ist eine kontrollierte Folge von FC06-Schreibzugriffen möglich.

Die Kalender werden als zusammenhängende Modbus-Blöcke gelesen und geschrieben (HR3500 bis HR3519 und HR3520 bis HR3549). Ausgewählte Ferien gelten für Heizkreis Rk1, Trinkwasser oder beide. Der Kalenderdialog liest den aktuellen Stand. Die Vorschau zeigt Datum, Regelkreis und Kommentar. Die App schreibt die geplanten Reglerdaten erst nach Bestätigung und prüft die aktiven Einträge beim Rücklesen. Leere Ferienplätze können ihre Standard-Kreiszuordnung behalten. Kommentare gehören zur lokalen Datenbank der App und bleiben dem jeweiligen Datum oder Zeitraum zugeordnet. Kalenderdaten können weiterhin aus einer JSON-Sicherung wiederhergestellt werden.

CO4 F14 und die Einstellungen Wochentag (HR41831), Start (HR41832), Ende (HR41833), Temperatur (HR41830) und Haltezeit (HR41839) stehen für die thermische Desinfektion zur Verfügung. Beim Einschalten prüft der Dienst, ob der Speichersensor SF1 konfiguriert ist. Start und Ende sind in 15-Minuten-Schritten einstellbar. Anzeigeplätze des Raumleitgeräts und Modbus-Verbindungsmodus bleiben in TROVIS-VIEW einstellbar. CO6‑F01 und CO6‑F02 bleiben im Baum lesbar, weil sie die Verbindung für die anschließende Rückleseprüfung verändern können. Die freigegebenen Datalogging-Felder betreffen die Reglerkonfiguration. Der in der Übersicht gezeigte Messverlauf wird von TROVIS Web aufgezeichnet.

Vor dem Schreiben prüft die App gekoppelte Grenzwerte und bei aktiver Fußbodenheizung die Obergrenzen für Vorlauftemperatur und Heizkennliniensteigung. Die Wochenprogramme bleiben auf maximal drei Nutzungszeiten je Tag begrenzt. [SAMSON EB 5573-1, Abschnitt 16.2](https://www.samsongroup.com/document/e55731de_3.10.xx.pdf#page=109)

## Betriebsarten, Stationsadresse und Neustart

Die Vorgaben für Rk1 und Trinkwasser verwenden HR40106 und HR40112. Auto gibt die Regelung über CL89 beziehungsweise CL95 an den Regler zurück. Die App prüft die Betriebsart nach der Änderung. Beim 5573-1-Profil liest sie den wirksamen Modus über HR40074 und HR40077. Betriebsmodi und Neustart sind Bedienaufträge außerhalb des wiederherstellbaren Parametersatzes. [GLT- und Auto-Verhalten](https://github.com/Tom-Bom-badil/samson_trovis_557x/discussions/87)

HR40143 ist im SAMSON-Modbus-Registerplan als lesbar ausgewiesen. Nach einer Änderung in PA6 → P01 prüft die App die neue Adresse zusammen mit Modell, Anlagenkennziffer, Firmware und Regler-ID. Bei erfolgreicher Prüfung übernimmt sie die Adresse und behält die lokale Historie derselben Verbindung.

Der Neustart verwendet die Sonderfunktion am Register HR40005, abgeglichen mit dem SAMSON-Bootmanager 1.62. Der Dienst sendet den Neustart genau einmal und prüft anschließend, ob derselbe Regler antwortet. Die Befehlsfolge wurde in beiden Firmwareprofilen simuliert.

## TROVIS-VIEW-Original

Der Export für FW 3.11 enthält 721 Parametereinträge, der Export für FW 2.14 enthält 652. Beide enthalten ein eingebettetes Konfigurationsabbild mit 4.096 Bytes. Die App kann die Dateien prüfen, archivieren, anzeigen und bytegenau wieder herunterladen. Die Vergleichsvorschau verwendet belegte Zuordnungen zu freigegebenen Modbus-Einstellungen. Sie nennt die Zahl der übrigen Originaleinträge.

Für eine vollständige Wiederherstellung des Herstellerabbilds ist das unveränderte Original für TROVIS-VIEW aufzubewahren. Zu den weiteren Originaleinträgen gehören Funktionsblockparameter ohne belegte Modbus-Adresse sowie gerätespezifische Daten und Einstellungen für den Zugriff. Für die Vollübertragung des Abbilds über die genutzte Modbus-Schnittstelle liegt kein verifizierter Ablauf vor.

## Nachweise

- SAMSON TROVIS-VIEW 4.100, Gerätemodul `Trovis5573_1.zip`, Parameter- und Funktionstabellen für Firmware 311. Interne Item-IDs stammen aus dem XML. Die Modbus-Adresse wird getrennt belegt.
- SAMSON-Registertabellen `STR_HoldingReg.txt` und `STR_Coils.txt` der Revision 2.54 als Adressreferenz. Die ausgewählten Lesezugriffe wurden auf dem 5573-1 mit Firmware 3.11 geprüft. Auslesbare Register und Schreibfreigaben sind eigenständige Eigenschaften.
- SAMSON, *Zugriff auf die Zeitprogramme der Fernheizungsregler der Serie 5500 ohne Modbus-Sonderfunktion*, 16.09.2020, Seiten 1–4. Die Byte- und Bitreihenfolge der Wochenprogramme wurde am Regler und am Originalexport verglichen.
- Produktunterlagen und Firmware. [SAMSON Download-Center](https://www.samsongroup.com/de-de/support-ressourcen/download-center?tx_solr%5Bpage%5D=6)

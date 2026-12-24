# Geräteprofile für TROVIS 5573-1 und 5573

Das Profil für den **5573-1 mit Firmware 3.08–3.11** gilt für Anlagenkennziffer **2.1**. Am 13. Dezember 2026 lieferte der installierte Regler über Modbus FC03 in HR40001–HR40003 die drei Rohwerte **5573, 21, 311**. Der lokale Anlagenexport bestätigt die Variante `5573_1`. Zusätzlich akzeptiert die App das bisher unterstützte Modellwort 55731 aus dem Referenzkatalog. Beide Modellkennungen erfordern das Anlagenwort 21. Beim Verbindungsaufbau akzeptiert das Profil die Firmwarewörter 308–319 (FW 3.08–3.19). Die Stationsadresse im Anlagenexport ist 247. Die Proxy-Konfiguration kann eine eigene Unit-ID vorgeben.

Das Profil für den **5573 mit Firmware 2.10–2.19** gilt für Anlagenkennziffer **2.1** und erwartet die Modbus-Kennwörter **5573, 21** sowie ein Firmwarewort von 210–219 (FW 2.10–2.19). Die Adressen stammen aus `5573_FW2.14/STR_HoldingReg.txt` und `STR_Coils.txt`. Der Originalexport verwendet die TROVIS-VIEW-Datenbank `5573` und Modulversion `210`. Er nennt die Firmware `214` im Eintrag 2 und die Anlagenkennziffer `21` im Eintrag 6. Die App verwendet einen eigenen Konfigurationskatalog und hat das Profil mit einem Simulator und dem Originalexport geprüft.

Die Registerkataloge und der Simulator basieren auf FW 3.11 und 2.14. Für FW 3.08, 3.09 und 3.10 wurden die 249 mit Hersteller-IDs verknüpften Katalogpunkte des 3.11-Profils im TROVIS-VIEW-4.100-Modul `Trovis5573_1.xml` mit `_TREE308`, `_TREE309` und `_TREE310` abgeglichen. Die zugehörigen Lese-, Schreib-, Sichtbarkeits- und Sperrkennzeichen sowie die Einträge `_SDC_MM_*` und `_SDC_KTSPP_*` stimmen überein. Das bestehende Modbus-Profil wird deshalb für diese Firmwareversionen gemeinsam verwendet. Die zusätzlichen Firmwareversionen sind im Simulator geprüft; die Überprüfung ihrer Modbus-Registerkompatibilität am realen Regler steht aus.

Die Vorschau von TROVIS-VIEW-Originaldateien des 5573-1 ist für die Modulversionen 308, 309, 310 und 311 freigegeben. Ihre Zuordnung wurde mit synthetischen Testdateien geprüft. Bei einer Vorschau oder Wiederherstellung muss die Firmware der Sicherung exakt mit der am Regler gelesenen Firmware übereinstimmen.

## Umfang

| Anzeige | Herstellerreferenz | PDU-Adresse | Zugriff der App |
|---|---:|---:|---|
| Temperatur außen AF1 | HR40010 | 9 | Lesen |
| Vorlauf VF1 | HR40013 | 12 | Lesen |
| Rücklauf RüF1 | HR40017 | 16 | Lesen |
| Raum RF1, bei aktivem Sensor | HR40020 | 19 | Lesen |
| Warmwasserspeicher SF1 | HR40023 | 22 | Lesen |
| Sollwerte Vorlauf HK1 / Trinkwasser | HR41000 / HR41800 | 999 / 1799 | Lesen |
| Stellwert Rk1 | HR40107 | 106 | Lesen (0–100 %) |
| Sammelstörung | CL1 | 0 | Lesen |
| Ausgänge UP1 / SLP / ZP | CL57 / CL60 / CL61 | 56 / 59 / 60 | Lesen |
| Raum-Solltemperatur HK1 Tag / Nacht | HR41003 / HR41004 | 1002 / 1003 | Lesen und einzeln schreiben |

Temperaturwerte verwenden ein vorzeichenbehaftetes Wort in Zehntelgrad. Bei Sensoren kennzeichnet der Rohwert 32767 einen unbrauchbaren Wert. Pumpenwerte zeigen den geschalteten Reglerausgang. Ob eine Pumpe mechanisch läuft, erfordert eine eigene Rückmeldung. Für die Raumsollwerte gilt 0 bis 40 °C in Schritten von 0,5 °C. Der sichtbare Sollwert kann je nach Reglerfunktion unterschiedlich auf die Heizkurve wirken.

## Nachweise

- **Gerätemodul.** Im bereitgestellten Installationspaket enthält `main.dat → Trovis5573_1.zip → Trovis5573_1.xml` die Tabellen `STRUCT_HREGS`, `STRUCT_COILS`, `EMDB_TEMP_REG` und `EMDB_DEC_REG`. Die dort paarweise angegebenen Registernummern beginnen bei 1. Für Holdingregister gilt PDU = HR − 40001, für Coils PDU = CL − 1. Unter `_PARAMETER` sind die beiden HK1-Raumsollwerte mit den IDs 1130 und 1131, Bereich 0 bis 40, Schritt 0.5 und Zustand RW hinterlegt. Beide haben einen Eintrag für Firmware 311. Die zusätzlichen, transportabhängigen SPP-IDs und Speicherpositionen gehören zum internen Datenmodell.
- **Anlagenvariante.** Das Schaltbild für Anlage 2.1 und ihre Sensoroptionen stehen auf Seite 82. Kapitel 8.3 und die Parameterübersichten auf Seiten 109 und 166 beschreiben die lokalen Sollwerte. Die hier verlinkte Anleitung gilt ausdrücklich für Firmware 3.11.xx. [SAMSON EB 5573-1, Ausgabe Juli 2026](https://www.samsongroup.com/document/e55731de_3.11.xx.pdf)
- **Modbus-Abgleich.** Das lokale Referenzprojekt `trovis-proxy/reference/fw309-register-matrix.json` belegt Modellwort, Offsets, Temperaturformat und FC06 für dieselben HK1-Raumsollwerte anhand der dort referenzierten Bibliothek. Die ältere SAMSON-Reglertabelle `5573_FW2.14/STR_HoldingReg.txt` bestätigt für HR41003/4 die Schreibkennzeichnung, Skalierung und Grenzen der Familie. `STR_Coils.txt` ordnet CL57/60/61 den Pumpenausgängen zu. Diese älteren Quellen dienen dem Abgleich mit den Einträgen des 5573-1-Moduls. [Referenzimplementierung, geprüfter Stand](https://github.com/Tom-Bom-badil/trovis-modbus_python-library/tree/c4a8349b64fc5407aced981ec79ac81217db876a)
- **Firmware-Referenz.** Die Datei `5573-5578_V3_11_00.B55` wurde für den 5573-1 bereitgestellt. Der SHA-256-Prüfwert ist `f90d61409c24a1368b1b7645ef192a1aac5dd67bd058debb9aef49987d1163af`. Die Webanwendung verwendet die oben genannten Registertabellen und Gerätekennwörter.

## Register- und Coil-Scans weiterer Regler

Die Entwicklungsreferenz `reference/controller-scans.md` dokumentiert zehn reale Adressscans weiterer TROVIS-Regler einschließlich Firmwarestand, Hardwarestand, Anlagenkennziffer und Regelkreiseinstellungen. Die Daten liegen in `reference/controller-scans-2026-12-23.txt` und `reference/controller-scans-discussion-99.txt`; `python3 -B reference/compare_controller_scans.py` gleicht sie mit den jeweils aktuellen Profilen und Katalogen ab. Für neue Profile sind Lesbarkeit, Registerbedeutung und Schreibfreigaben sowie die Anlagenvariante gesondert zu belegen.

## Stand der Hardwareprüfung

Die Adresszuordnung basiert auf den genannten Unterlagen. Die zusätzlichen Schreibzugriffe von Release 0.9 wurden am Simulator geprüft. Der Dienst liest die geschriebenen Werte nach jeder Übertragung zurück. Die gerätespezifische Schreibfreigabe kann den Zugriff zurückweisen. Das ältere Referenzprojekt nennt einen vom Regler abhängigen Schreibschutz über HR40145. Der [Konfigurationsumfang](COVERAGE.md) beschreibt die zusätzlich bearbeitbaren Reglerparameter. Die Online-/Offline-Freigaben in `KTSPP5573_1.xml` beschreiben den separaten TROVIS-VIEW-Zugriffsweg.

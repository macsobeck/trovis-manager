'use strict';
const byId = id => document.getElementById(id);
const all = selector => [...document.querySelectorAll(selector)];
const dictionaries = {
  language: ['Sprache', 'Language'],
  overview: ['Übersicht', 'Overview'],
  overviewTitle: ['Anlagenübersicht', 'Plant overview'],
  parameters: ['Parameter', 'Parameters'],
  records: ['Konfiguration', 'Configuration'],
  maintenance: ['Wartung', 'Maintenance'],
  connection: ['Verbindung', 'Connection'],
  profileLine: ['FW 3.08–3.11 / Anlage 2.1', 'FW 3.08–3.11 / System 2.1'],
  systemLabel: ['Anlage', 'System'],
  controllerProfile: ['Reglerprofil', 'Controller profile'],
  readAll: ['Auslesen starten', 'Start reading'],
  readParameters: ['Reglerwerte auslesen', 'Read controller parameters'],
  history: ['Temperaturverläufe', 'Temperature history'],
  measurementHistory: ['Messwertverläufe', 'Reading history'],
  chartLegend: ['Messreihen', 'Series'],
  curveStyles: ['Kurvenstile', 'Curve styles'],
  curveSeries: ['Messreihe', 'Series'],
  curveDefault: ['Standard', 'Default'],
  curveColor: ['Farbe', 'Color'],
  customCurveColor: ['Eigene Farbe', 'Custom color'],
  curvePattern: ['Linienmuster', 'Line pattern'],
  curveSolid: ['Durchgezogen', 'Solid'],
  curveDashed: ['Gestrichelt', 'Dashed'],
  curveDotted: ['Gepunktet', 'Dotted'],
  curveDashDot: ['Strich-Punkt', 'Dash-dot'],
  curveRed: ['Rot', 'Red'],
  curveGreen: ['Grün', 'Green'],
  curveBlue: ['Blau', 'Blue'],
  curveTeal: ['Petrol', 'Teal'],
  curvePurple: ['Violett', 'Purple'],
  curveOrange: ['Orange', 'Orange'],
  curveGrey: ['Grau', 'Gray'],
  INVALID_CURVE_STYLE: ['Farbe oder Linienmuster für diese Messreihe ungültig.', 'Invalid color or line pattern for this series.'],
  INVALID_CURVE_VISIBILITY: ['Die Kurvenauswahl konnte nicht gespeichert werden.', 'Could not save the selected chart series.'],
  unitlessChart: ['Ohne Einheit', 'Unitless'],
  controllerValues: ['Reglerwerte', 'Controller values'],
  deviceValues: ['Gerätewerte', 'Device readings'],
  readParametersFirst: ['Reglerwerte auslesen, um die aktuellen Einstellungen zu sehen.', 'Read controller parameters to see the current settings.'],
  readingParameters: ['Reglerwerte werden gelesen', 'Reading controller parameters'],
  scheduleIntro: ['Bis zu drei Nutzungszeiten in 15‑Minuten‑Schritten. 24:00 ist als Endzeit möglich.', 'Up to three periods in 15-minute steps. End times may use 24:00.'],
  stageSchedule: ['Änderung vormerken', 'Stage change'],
  editSchedule: ['Bearbeiten', 'Edit'],
  scheduleSlot: ['Nutzungszeit', 'Period'],
  scheduleStart: ['Beginn', 'Start'],
  scheduleEnd: ['Ende', 'End'],
  INVALID_SCHEDULE: ['Je Zeitraum Beginn und Ende wählen. Nutzungszeiten dürfen sich nicht überschneiden.', 'Choose a start and end for each period. Periods must not overlap.'],
  INVALID_DATE: ['Bitte Tag und Monat prüfen.', 'Check the day and month.'],
  noSchedulePeriods: ['Keine Nutzungszeiten', 'No periods'],
  emptyCalendar: ['Kein Datum', 'No date'],
  calendarInactive: ['Deaktiviert', 'Disabled'],
  chooseDeviceValues: ['Gerätewerte auswählen', 'Choose device readings'],
  chooseDeviceValuesShort: ['Auswählen', 'Choose'],
  foldDeviceReadings: ['Gerätewerte nach rechts einklappen', 'Collapse device readings to the right'],
  unfoldDeviceReadings: ['Gerätewerte wieder anzeigen', 'Show device readings'],
  topDeviceValues: ['Werte oberhalb des Diagramms', 'Readings above the chart'],
  topDevicePosition: ['Position', 'Position'],
  topReadings: ['Kopfzeilenwerte', 'headline readings'],
  filterDeviceValues: ['Werte filtern', 'Filter readings'],
  defaultDeviceValues: ['Standardauswahl', 'Default selection'],
  save: ['Speichern', 'Save'],
  selectedReadings: ['ausgewählt', 'selected'],
  noDeviceSelection: ['Keine Gerätewerte ausgewählt.', 'No device readings selected.'],
  readValueFirst: ['Wert zuerst auslesen', 'Read the value first'],
  INVALID_DEVICE_VALUES: ['Diese Gerätewerte sind im Profil nicht verfügbar.', 'These readings are unavailable for this profile.'],
  controlModeInfo: ['Auto übergibt die Betriebsart an den Regler. Für eine Vorgabe muss der Regler auf Automatik stehen.', 'Auto returns control to the controller. Set the controller to automatic to use a remote override.'],
  weatherCompensationInfo: ['Ein aktiviert die witterungsgeführte Regelung.', 'On enables weather-compensated control.'],
  calendarHolidayIntro: ['Bis zu 20 Feiertage (Tag und Monat). Dafür gilt das Sonntagsprogramm.', 'Up to 20 dates (day and month). The Sunday program applies on public holidays.'],
  calendarVacationIntro: ['Bis zu zehn Ferienzeiträume mit Beginn, Ende und mindestens einem Regelkreis.', 'Up to ten vacation periods with a start, an end and at least one circuit.'],
  calendarDate: ['Datum (TT.MM.)', 'Date (DD.MM.)'],
  calendarAnnualDates: ['Der Regler speichert Tag und Monat.', 'The controller saves the day and month.'],
  calendarComment: ['Kommentar', 'Comment'],
  holidayHeading: ['Feiertag', 'Public holiday'],
  vacationHeading: ['Ferienzeitraum', 'Vacation period'],
  close: ['Schließen', 'Close'],
  calendarCommentHint: ['Kommentare bleiben in dieser App gespeichert.', 'Comments are stored in this app.'],
  calendarPreview: ['Vorschau', 'Preview'],
  calendarProposed: ['Geplante Einträge', 'Proposed entries'],
  calendarPrevious: ['Bisherige Einträge', 'Current entries'],
  calendarNoEntries: ['Keine Einträge', 'No entries'],
  calendarReadAgain: ['Erneut auslesen', 'Read again'],
  calendarReading: ['Kalender wird vom Regler gelesen …', 'Reading calendar from the controller …'],
  calendarSaving: ['Änderungen werden gespeichert und geprüft …', 'Saving and verifying the changes …'],
  calendarSaved: ['Gespeichert und geprüft.', 'Saved and verified.'],
  calendarSave: ['Am Regler speichern', 'Save to controller'],
  calendarSaveComments: ['Kommentare speichern', 'Save comments'],
  calendarNeedsCircuit: ['Wähle mindestens einen Regelkreis für diesen Ferienzeitraum.', 'Choose at least one circuit for this vacation period.'],
  calendarCurrentLoaded: ['Aktueller Reglerstand geladen. Prüfe die Eingaben erneut.', 'The current calendar was read. Review the entries again.'],
  calendarUnchanged: ['Die Einträge stimmen mit dem aktuellen Stand überein.', 'The entries match the current calendar.'],
  'calendar-read': ['Kalender lesen', 'Read calendar'],
  CALENDAR_CHANGED: ['Der Kalender wurde zwischenzeitlich geändert. Lies den aktuellen Stand erneut aus.', 'The calendar changed. Read the current entries again.'],
  INVALID_CALENDAR_COMMENT: ['Je Eintrag sind bis zu 160 Zeichen für den Kommentar möglich.', 'Each entry can have a comment of up to 160 characters.'],
  addCalendarEntry: ['Eintrag hinzufügen', 'Add entry'],
  removeCalendarEntry: ['Entfernen', 'Remove'],
  vacationHeating: ['Heizung Rk1', 'Heating Rk1'],
  vacationDhw: ['Trinkwasser', 'Hot water'],
  INVALID_CALENDAR: ['Prüfe Datum und Regelkreiszuordnung der Kalendereinträge.', 'Check the dates and circuit assignments of your calendar entries.'],
  INVALID_TIME: ['Bitte eine Uhrzeit im 15-Minuten-Raster wählen.', 'Choose a time in 15-minute increments.'],
  controllerActions: ['Regler', 'Controller'],
  changeStation: ['Stationsadresse ändern', 'Change station address'],
  newStation: ['Neue Stationsadresse', 'New station address'],
  currentStation: ['Stationsadresse am Regler', 'Controller station address'],
  stationPreparing: ['Aktuelle Stationsadresse wird geprüft …', 'Checking the current station address …'],
  stationVerifying: ['Neue Adresse wird geprüft …', 'Checking the new address …'],
  stationIntro: ['Stelle die neue Adresse am Regler unter PA6 → P01 ein. Falls der Proxy eine feste Regleradresse verwendet, passe sie dort ebenfalls an.', 'Set the new address on the controller under PA6 → P01. If the proxy uses a fixed controller address, update it there too.'],
  stationDemo: ['Der Simulator übernimmt die neue Adresse beim Prüfen.', 'The simulator changes its address during verification.'],
  stationDirect: ['Stelle die neue Adresse am Regler unter PA6 → P01 ein und überprüfe sie hier.', 'Set the new address on the controller under PA6 → P01, then verify it here.'],
  confirmStation: ['Adresse prüfen und übernehmen', 'Verify and apply address'],
  stationApplied: ['Stationsadresse im Verbindungsprofil übernommen.', 'Station address applied to the connection profile.'],
  'station-prepare': ['Stationsadresse erfassen', 'Read station address'],
  'station-adopt': ['Stationsadresse übernehmen', 'Apply station address'],
  STATION_PREPARATION_REQUIRED: ['Lies zuerst die aktuelle Regleradresse über diesen Dialog.', 'Read the current controller address in this dialog first.'],
  STATION_ADDRESS_MISMATCH: ['Der Regler meldet eine andere Stationsadresse.', 'The controller reports a different station address.'],
  STATION_DEVICE_MISMATCH: ['Es antwortet ein anderer Regler.', 'A different controller responded.'],
  INVALID_UNIT: ['Die Stationsadresse muss zwischen 1 und 247 liegen.', 'The station address must be between 1 and 247.'],
  restartController: ['Regler neu starten', 'Restart controller'],
  restartControllerTitle: ['Regler neu starten?', 'Restart controller?'],
  restartControllerIntro: ['Der Regler setzt seine Regelung während des Neustarts kurz aus.', 'The controller briefly interrupts regulation during the restart.'],
  restartPending: ['Neustart läuft. Die Verbindung zum Regler wird geprüft …', 'Restart in progress. Checking the controller connection …'],
  restartComplete: ['Neustart bestätigt. Der Regler ist wieder erreichbar.', 'Restart acknowledged. The controller is reachable again.'],
  'controller-restart': ['Reglerneustart', 'Controller restart'],
  RESTART_ACK_UNKNOWN: ['Der Regler ist erreichbar. Die Bestätigung des Neustartbefehls fehlt.', 'The controller is reachable. Acknowledgment of the restart command is missing.'],
  RESTART_UNREACHABLE: ['Der Regler antwortet nach dem Neustartauftrag noch nicht.', 'The controller has yet to respond after the restart request.'],
  CONTROLLER_RESTART_CONFIRMATION: ['Bitte den Reglerneustart bestätigen.', 'Confirm the controller restart.'],
  deviceJobPending: ['Der Auftrag läuft. Der Status steht unter Geräteaufträge.', 'The request is still running. See Device jobs for the status.'],
  roomDisplayInfo: ['Die Zuordnung der Anzeigeplätze erfolgt in TROVIS‑VIEW.', 'Configure display slots in TROVIS-VIEW.'],
  linkRestriction: ['Änderung über TROVIS‑VIEW', 'Change via TROVIS-VIEW'],
  onlyWritable: ['Nur schreibbare Parameter', 'Writable parameters only'],
  review: ['Änderungen prüfen', 'Review changes'],
  confirmation: ['Schreibauftrag', 'Write request'],
  reviewTitle: ['Änderungen bestätigen', 'Confirm changes'],
  back: ['Zurück', 'Back'],
  send: ['Änderungen an Regler senden', 'Send changes to controller'],
  savedSets: ['Messvergleiche', 'Measurement comparisons'],
  snapshotName: ['Name des Messstands', 'Name of the reading snapshot'],
  snapshotList: ['Gespeicherte Messstände', 'Saved reading snapshots'],
  saveSnapshot: ['Aktuellen Messstand speichern', 'Save current readings'],
  deleteSnapshot: ['Messstand löschen', 'Delete reading snapshot'],
  deleteSnapshotTitle: ['Messstand löschen?', 'Delete this reading snapshot?'],
  snapshotDeleted: ['Messstand gelöscht.', 'Reading snapshot deleted.'],
  SNAPSHOT_DELETE_CONFIRMATION: ['Bitte bestätige das Löschen des Messstands.', 'Confirm deletion of the reading snapshot.'],
  INVALID_SNAPSHOT_ID: ['Ungültiger Messstand.', 'Invalid reading snapshot.'],
  snapshotSelect: ['Messstand auswählen', 'Select a reading snapshot'],
  snapshotBaselineHint: ['Ausgangspunkt, zum Beispiel vor einer Änderung.', 'Starting point, for example before a change.'],
  snapshotComparisonHint: ['Zweiter Messstand, zum Beispiel nach der Änderung.', 'Second snapshot, for example after the change.'],
  snapshotReading: ['Messwert', 'Reading'],
  needTwo: ['Speichere zwei Messstände für den Vergleich.', 'Save two reading snapshots to compare them.'],
  setA: ['Ausgangsstand', 'Baseline'],
  setB: ['Vergleichsstand', 'Comparison'],
  compare: ['Messstände vergleichen', 'Compare reading snapshots'],
  profile: ['Verbindungsprofil', 'Connection profile'],
  internalSimulator: ['interner {model} Simulator', 'Internal {model} simulator'],
  demo: ['Simulator', 'Simulator'],
  rtuDirect: ['Modbus RTU over TCP · Direkt', 'Modbus RTU over TCP · Direct'],
  host: ['Proxy-Host', 'Proxy host'],
  adapterHost: ['Adapter-Host', 'Adapter host'],
  port: ['TCP-Port', 'TCP port'],
  unitId: ['Geräteadresse', 'Unit ID'],
  timeout: ['Zeitlimit (s)', 'Timeout (s)'],
  pollSeconds: ['Abfrageintervall (s, 0 = aus)', 'Polling interval (s, 0 = off)'],
  saveProfile: ['Profil übernehmen', 'Apply profile'],
  jobs: ['Geräteaufträge', 'Device jobs'],
  clearJobs: ['Liste leeren', 'Clear list'],
  clearJobsTitle: ['Geräteaufträge leeren?', 'Clear device job list?'],
  clearJobsIntro: ['Abgeschlossene Aufträge werden aus der Liste entfernt. Laufende Aufträge bleiben sichtbar.', 'Completed jobs are removed from the list. Active jobs stay visible.'],
  jobsCleared: ['Liste der Geräteaufträge geleert.', 'Device job list cleared.'],
  JOB_CLEAR_CONFIRMATION: ['Bitte bestätige das Leeren der Auftragsliste.', 'Confirm clearing the job list.'],
  noJobs: ['Bisher keine Geräteaufträge.', 'No device jobs yet.'],
  noReading: ['Noch kein Messwert', 'No reading yet'],
  waiting: ['Verbindung ausstehend', 'Awaiting connection'],
  connected: ['Verbindung bestätigt', 'Connection verified'],
  offline: ['Verbindung unterbrochen', 'Connection unavailable'],
  lastRead: ['Letzter Erfolg', 'Last successful read'],
  parameterLastRead: ['Zuletzt ausgelesen', 'Last read'],
  stale: ['Veraltet', 'Stale'],
  notRead: ['Noch nicht gelesen', 'Not read yet'],
  read: ['Gelesen', 'Read'],
  verified: ['Bestätigt', 'Verified'],
  conflict: ['Konflikt', 'Conflict'],
  unknown: ['Ausgang ungeklärt', 'Outcome unknown'],
  failed: ['Fehlgeschlagen', 'Failed'],
  pending: ['Ausstehend', 'Pending'],
  skipped: ['Übersprungen', 'Skipped'],
  queued: ['In Warteschlange', 'Queued'],
  running: ['Läuft', 'Running'],
  done: ['Abgeschlossen', 'Completed'],
  partial: ['Teilweise abgeschlossen', 'Partially completed'],
  error: ['Fehler', 'Error'],
  readJob: ['Auslesen', 'Read'],
  'parameters-read': ['Reglerwerte auslesen', 'Read controller parameters'],
  writeJob: ['Schreiben', 'Write'],
  pollJob: ['Hintergrundabfrage', 'Background poll'],
  requests: ['Anfragen', 'Requests'],
  retries: ['Wiederholungen', 'Retries'],
  reconnects: ['Neuaufbauten', 'Reconnects'],
  timeouts: ['Zeitüberschreitungen', 'Timeouts'],
  duration: ['Dauer', 'Duration'],
  noHistory: ['Noch keine Messwerte in diesem Zeitraum.', 'No readings in this period yet.'],
  noChartPoints: ['Wähle Gerätewerte mit Messverlauf aus.', 'Choose device readings with a history.'],
  loadHistory: ['Verlauf wird geladen …', 'Loading history …'],
  range: ['Zeitraum', 'Time window'],
  noSeries: ['Mindestens eine Messreihe auswählen.', 'Select a series.'],
  service: ['Lokaler Dienst nicht erreichbar', 'Local service unavailable'],
  requestError: ['Anfrage fehlgeschlagen', 'Request failed'],
  submitted: ['Auftrag angelegt', 'Job submitted'],
  saved: ['Gespeichert', 'Saved'],
  changes: ['Änderungen', 'Changes'],
  fieldError: ['Wertebereich oder Schrittweite prüfen.', 'Check the permitted range and increment.'],
  old: ['Bisher', 'Previous'],
  target: ['Gewünscht', 'Requested'],
  actual: ['Gelesen', 'Read back'],
  same: ['Die gespeicherten Messstände stimmen überein.', 'The saved reading snapshots match.'],
  missing: ['Fehlt', 'Missing'],
  distinct: ['Zwei verschiedene Messstände wählen.', 'Select two different reading snapshots.'],
  noWritable: ['Keine passenden Parameter im Profil.', 'No matching parameters in this profile.'],
  on: ['Ein', 'On'],
  off: ['Aus', 'Off'],
  noAlarm: ['Keine', 'None'],
  newValue: ['Neuer Wert', 'New value'],
  changedProfile: ['Verbindungsprofil geändert. Bitte Werte erneut prüfen.',
    'Connection profile changed. Please review values again.'
  ],
  noMetrics: ['Für dieses Profil sind noch keine Live-Messpunkte verfügbar.',
    'Live measurements are not yet available for this profile.'
  ],
  details: ['Einzelwerte', 'Individual values'],
  measured: ['Messstand', 'Reading as of'],
  current: ['Reglerwert', 'Controller value'],
  name: ['Parameter', 'Parameter'],
  noData: ['Keine Werte verfügbar', 'No values available']
};
Object.assign(dictionaries, {
  configFiles: ['Konfigurationsdateien', 'Configuration files'],
  configBackup: ['Auslesen und Sicherung erstellen', 'Read configuration and create backup'],
  configImport: ['Konfiguration wiederherstellen', 'Restore configuration'],
  configFile: ['Sicherungsdatei (JSON)', 'Backup file (JSON)'],
  configCheck: ['Mit Regler vergleichen', 'Compare with controller'],
  configComparison: ['Vergleichsergebnis', 'Comparison result'],
  configApply: ['Änderungen wiederherstellen', 'Apply configuration changes'],
  configDashboardScope: ['Sichert auch Geräteauswahl, Kurvenfarben und Linienmuster.', 'Also backs up selected readings, curve colors and line patterns.'],
  configDashboard: ['Übersicht', 'Overview'],
  configDashboardChanged: ['Wird wiederhergestellt', 'Will be restored'],
  configApplyDashboard: ['Übersicht wiederherstellen', 'Restore overview'],
  configConfirmDashboard: ['Geräteauswahl, Farben und Linienmuster für diese Verbindung wiederherstellen?', 'Restore the selected readings, colors and line patterns for this connection?'],
  configSkip: ['Ausgelassene und gesperrte Einträge akzeptieren. Nur die aufgeführten anwendbaren Änderungen schreiben.',
    'Accept the omitted and blocked entries and write only the listed eligible changes.'],
  configDownload: ['JSON herunterladen', 'Download JSON'],
  configComment: ['Kommentar', 'Comment'],
  configAddComment: ['Kommentar hinzufügen', 'Add comment'],
  configEditComment: ['Kommentar bearbeiten', 'Edit comment'],
  configCommentSaved: ['Kommentar gespeichert.', 'Comment saved.'],
  configDeleteFile: ['Löschen', 'Delete'],
  configDeleteFileTitle: ['Konfigurationsdatei löschen?', 'Delete configuration file?'],
  configFileDeleted: ['Konfigurationsdatei gelöscht.', 'Configuration file deleted.'],
  configFileUnavailable: ['Die Konfigurationsdatei ist nicht mehr verfügbar.', 'The configuration file is no longer available.'],
  INVALID_CONFIG_COMMENT: ['Der Kommentar darf höchstens 500 Zeichen enthalten.', 'The comment may contain up to 500 characters.'],
  INVALID_CONFIG_FILE_ID: ['Ungültige Konfigurationsdatei.', 'Invalid configuration file.'],
  CONFIG_FILE_DELETE_CONFIRMATION: ['Bitte das Löschen der Konfigurationsdatei bestätigen.', 'Confirm deletion of the configuration file.'],
  configBackupEmpty: ['Für diese Verbindung liegt noch keine Sicherungsdatei vor.',
    'No backup files for this connection yet.'],
  configFilePartial: ['Teilsicherung', 'Partial backup'],
  configProfileFields: ['Profilfelder', 'Profile fields'],
  configStored: ['Gesichert', 'Saved'], configMissing: ['Fehlend', 'Missing'],
  configMissingWhy: ['Fehlende Felder und Gründe', 'Missing fields and reasons'],
  configLoading: ['Wird geladen …', 'Loading …'],
  configOtherJob: ['Der laufende Konfigurationsauftrag muss zuerst abgeschlossen werden.', 'Wait for the current configuration job to finish.'],
  configFileSource: ['Dateiquelle', 'Backup source'], configDestination: ['Ziel', 'Target'],
  configFileName: ['Dateiname', 'File name'],
  configFirmware: ['Firmwareversion', 'Firmware version'],
  configEndpoint: ['Verbindungsadresse', 'Endpoint'],
  configCoverageLabel: ['Abdeckung', 'Coverage'],
  configRestoreStatus: ['Wiederherstellung', 'Restore'],
  configFileValue: ['Wert in Datei', 'File value'], configDeviceValue: ['Wert am Regler', 'Controller value'],
  configUnchanged: ['Unverändert', 'Unchanged'], configBlocked: ['Gesperrt', 'Blocked'],
  configNativeOmitted: ['Ausgelassene Einträge der TROVIS-VIEW-Datei', 'Omitted TROVIS-VIEW entries'],
  configReason: ['Grund', 'Reason'], configChanges: ['Anwendbare Änderungen', 'Eligible changes'],
  configConfirm: ['Diese Änderungen jetzt an das angezeigte Ziel schreiben?', 'Write these changes to the displayed target now?'],
  configNoApply: ['Diese Datei kann nicht wiederhergestellt werden.', 'This file cannot be restored.'],
  configInvalidJson: ['Die Datei enthält kein gültiges JSON.', 'The file does not contain valid JSON.'],
  configWait: ['Auftrag wird übermittelt …', 'Submitting request …'],
  'config-backup': ['Konfiguration sichern', 'Configuration backup'],
  'config-preview': ['Sicherung vergleichen', 'Backup comparison'],
  'config-restore': ['Konfiguration wiederherstellen', 'Configuration restore'],
  READ_ONLY: ['Schreibgeschütztes Feld', 'Read-only field'],
  INVALID_VALUE: ['Ungültiger Wert', 'Invalid value'],
  UNAVAILABLE: ['Wert nicht lesbar', 'Value unavailable'],
  DEPENDENCY: ['Abhängige Einstellung verhindert das Schreiben', 'A dependent setting prevents writing'],
  CONFIG_FILE_FORMAT: ['Unbekanntes Sicherungsformat.', 'Unrecognized backup format.'],
  CONFIG_FILE_PROFILE: ['Die Sicherung gehört zu einem anderen Geräteprofil.', 'The backup belongs to a different controller profile.'],
  CONFIG_FILE_SOURCE: ['Die Quelle dieser Sicherung passt nicht zum gewählten Ziel.', 'The backup source is incompatible with the selected target.'],
  CONFIG_FILE_INTEGRITY: ['Die Integritätsprüfung der Datei ist fehlgeschlagen.', 'File integrity verification failed.'],
  CONFIG_CATALOG_MISMATCH: ['Die Sicherung verwendet einen abweichenden Feldkatalog.', 'The backup uses a different field catalog.'],
  CONFIG_FILE_INCOMPLETE: ['Die Sicherungsdatei enthält keine konsistente Liste ihrer Felder.', 'The backup file has an inconsistent list of fields.'],
  CONFIG_FILE_VALUE: ['Die Datei enthält einen ungültigen Feldwert.', 'The file contains an invalid field value.'],
  CONFIG_DASHBOARD_INVALID: ['Die Sicherung enthält ungültige Übersichtseinstellungen.', 'The backup contains invalid overview settings.'],
  CONFIG_DASHBOARD_CHANGED: ['Die Übersichtseinstellungen haben sich geändert. Die Datei erneut vergleichen.', 'Overview settings changed. Compare the file again.'],
  CONFIG_PREVIEW_EXPIRED: ['Die Vorschau ist abgelaufen. Die Datei erneut vergleichen.', 'This preview expired. Compare the file again.'],
  CONFIG_PREVIEW_STALE: ['Der Reglerstand hat sich geändert. Die Datei erneut vergleichen.', 'The controller values changed. Compare the file again.'],
  CONFIG_RESTORE_BLOCKED: ['Die Auswahl enthält gesperrte Einträge.', 'The selection contains blocked entries.'],
  CONFIG_NO_CHANGES: ['Es liegen keine anwendbaren Änderungen vor.', 'There are no eligible changes.'],
  CONFIG_POSTCHECK_DIFFERENCE: ['Die abschließende Prüfung meldet abweichende Werte. Details stehen im Auftrag.',
    'Final verification found differences. See the job details.'],
  configVerifyBaseline: ['Reglerstand und Sicherung vor der Wiederherstellung', 'Checking and backing up the current controller settings'],
  configWriting: ['Änderungen werden übertragen', 'Writing the changes'],
  configVerifyAfter: ['Ergebnis wird zurückgelesen', 'Verifying the result'],
  configBeforeBackup: ['Sicherung vor der Wiederherstellung', 'Backup made before restoring'],
  NATIVE_PROFILE_MISMATCH: ['Firmware, Anlage oder Datenbestand der Originaldatei passt nicht zum aktiven Profil.',
    'The original file has a different firmware, system number or data consistency status.'],
  NOT_FOUND: ['Eintrag nicht mehr verfügbar. Die Datei erneut vergleichen.', 'This record is no longer available. Compare the file again.']
});
Object.assign(dictionaries, {
  quit: ['Oberfläche schließen', 'Close interface'],
  logout: ['Abmelden', 'Sign out'],
  cancel: ['Abbrechen', 'Cancel'],
  closeTitle: ['Oberfläche schließen?', 'Close the interface?'],
  closeIntro: ['Soll der lokale Dienst im Hintergrund weiter messen?', 'Should the local service keep collecting readings in the background?'],
  keepService: ['Weiterlaufen lassen', 'Keep service running'],
  stopService: ['Dienst beenden', 'Stop service'],
  interfaceClosed: ['Oberfläche geschlossen', 'Interface closed'],
  stillRunning: ['Der Dienst läuft weiter. Du kannst diesen Tab schließen.', 'The service is still running. You can close this tab.'],
  reopen: ['Oberfläche wieder öffnen', 'Reopen interface'],
  stopped: ['Dienst beendet. Zum Öffnen die Anwendung erneut starten.', 'Service stopped. Launch the application to open it again.'],
  localData: ['Lokale Daten (Messverlauf und/oder Konfiguration)', 'Local data (measurement history and/or configuration)'],
  resetData: ['Daten zurücksetzen', 'Reset data'],
  resetIntro: ['Die ausgewählten lokalen Daten werden dauerhaft gelöscht.', 'The selected local data will be permanently deleted.'],
  resetHistory: ['Nur Messverlauf', 'Measurement history only'],
  resetHistoryDesc: ['Löscht alle Messwerte und den Verlauf.', 'Deletes all readings and their history.'],
  resetAll: ['Alle lokalen Daten', 'All local data'],
  resetAllDesc: ['Löscht zusätzlich Sicherungen, Parametersätze und Verbindungseinstellungen. Startet im Simulator.', 'Also deletes backups, snapshots and connection settings. Returns to the simulator.'],
  confirmReset: ['Daten löschen', 'Delete data'],
  resetComplete: ['Lokale Daten zurückgesetzt.', 'Local data reset.'],
  DATA_RESET_CONFIRMATION: ['Bitte bestätige, welche Daten gelöscht werden sollen.', 'Confirm which data to delete.'],
  DATA_RESET_UNVERIFIED_WRITE: ['Ein ungeklärter Schreibauftrag muss zuerst überprüft werden.', 'Resolve the unverified write before deleting all local data.'],
  SERVICE_STOPPING: ['Der lokale Dienst wird beendet.', 'The local service is stopping.'],
  simulatedHistory: ['Simulierter Verlauf', 'Simulated history'],
  unavailable: ['Nicht verfügbar', 'Unavailable'],
  actuators: ['Speicher, Pumpen und Meldungen', 'Storage, pumps and alarms'],
  lastComplete: ['Ein Messstand erfasst die Werte der letzten vollständigen Abfrage.', 'A reading snapshot captures the latest complete read.'],
  PROFILE_CHANGED: ['Das Verbindungsprofil wurde geändert. Bitte den Schreibauftrag neu prüfen.',
    'The connection profile changed. Review the write request again.'
  ],
  PROFILE_MISMATCH: ['Geräteprofil weicht ab', 'Controller profile mismatch'],
  COMPLETE_READ_REQUIRED: ['Bitte erst einen vollständigen Lesevorgang abschließen.',
    'Complete a full read first.'
  ],
  INVALID_PROFILE: ['Das Verbindungsprofil ist ungültig.', 'Invalid connection profile.'],
  INVALID_TIMEOUT: ['Zeitlimit zwischen 0,1 und 30 Sekunden eingeben.',
    'Enter a timeout between 0.1 and 30 seconds.'
  ],
  MINIMUM_POLL_5_SECONDS: ['Abfrageintervall auf mindestens 5 Sekunden oder 0 setzen.',
    'Set polling to at least 5 seconds or 0.'
  ],
  JOB_ACTIVE: ['Warte, bis die laufenden Aufträge abgeschlossen sind.',
    'Wait for the active jobs to finish.'
  ],
  PARAMETER_NOT_WRITABLE: ['Dieser Parameter ist im aktiven Profil schreibgeschützt.',
    'This parameter is read-only in the active profile.'
  ],
  READBACK_MISMATCH: ['Der gelesene Wert weicht vom Sollwert ab.',
    'Readback differs from the requested value.'
  ],
  VALUE_OUT_OF_RANGE: ['Wert außerhalb des zulässigen Bereichs.', 'Value outside permitted range.'],
  INVALID_STEP: ['Schrittweite prüfen.', 'Check the permitted increment.'],
  QUEUE_FULL: ['Warteschlange voll. Bitte einen Auftrag abschließen lassen.',
    'The queue is full. Wait for a job to finish.'
  ],
  SERVICE_RESTARTED: ['Der lokale Dienst wurde neu gestartet.', 'The local service restarted.']
});
const curvePatterns = {
  solid: {label: 'curveSolid', dash: []},
  dashed: {label: 'curveDashed', dash: [8, 4]},
  dotted: {label: 'curveDotted', dash: [2, 4]},
  'dash-dot': {label: 'curveDashDot', dash: [8, 3, 2, 3]}
};
const curveColors = [
  ['#be332a', 'curveRed'], ['#217345', 'curveGreen'], ['#2144a6', 'curveBlue'],
  ['#007e9f', 'curveTeal'], ['#9146a0', 'curvePurple'], ['#c25d08', 'curveOrange'],
  ['#506058', 'curveGrey']
];
const shortSeriesNames = {
  'heating.flow.target': ['Vorlauf Soll HK1', 'Flow target HC1'],
  'sensor.af1': ['Außen AF1', 'Outdoor AF1'],
  'sensor.rf1': ['Raum RF1', 'Room RF1'],
  'sensor.sf1': ['Speicher SF1', 'Cylinder SF1'],
  'hotwater.target': ['Trinkwasser Soll', 'Hot water target'],
  'rk1.room.day': ['Raum Soll Tag', 'Day target'],
  'rk1.room.night': ['Raum Soll Nacht', 'Night target'],
  'heating.up1': ['Pumpe UP1', 'Pump UP1'],
  'hotwater.slp': ['Pumpe SLP', 'Pump SLP'],
  'hotwater.zp': ['Pumpe ZP', 'Pump ZP']
};
function styleForSeries(id) {
  return state.seriesStyles?.[id] || {color: '#506058', pattern: 'solid'};
}
let language = (() => {
  try {
    return localStorage.getItem('trovis-language') === 'en' ? 'en' : 'de';
  } catch {
    return 'de';
  }
})();
const t = key => dictionaries[key]?.[language === 'en' ? 1 : 0] || key;

function deviceError(message) {
  const identity = /^PROFILE_MISMATCH model=(\d+) system=(\d+) firmware=(\d+)$/.exec(message);
  if (!identity) return t(message);
  const [, model, systemWord, firmwareWord] = identity;
  const system = (Number(systemWord) / 10).toFixed(1);
  const firmware = (Number(firmwareWord) / 100).toFixed(2);
  const expected = state?.controller;
  const target = expected ? `${expected.model}, FW ${expected.firmwareSeries}, ${t('systemLabel')} ${expected.system}` : '—';
  if (language === 'en') {
    return `Reported model code ${model}, firmware ${firmware}, system ${system}. Active profile ${target}.`;
  }
  return `Gemeldet wurden Modellkennung ${model}, Firmware ${firmware} und Anlage ${system}. Aktives Profil ${target}.`;
}
let state = null,
  page = 'overview',
  hours = 24,
  samples = [],
  historyError = '',
  historyExcluded = 0,
  historyEpoch = 0,
  lastHistory = 0;
let historyInterval = 0;
let stateEpoch = 0,
  refreshing = false,
  profileKey = '',
  paramKey = '',
  snapKey = '',
  compareData = null,
  profileDirty = false,
  interfaceClosed = false;
let drafts = new Map(),
  reviewChanges = [],
  writeToken = '',
  sending = false,
  readBusy = false,
  parameterReadBusy = false;
const parameterGroupOpen = new Map();
const defaultChartSeries = new Set(['sensor.vf1', 'heating.flow.target', 'sensor.ruef1']);
let pendingCurveVisibility = new Map();
const seriesEnabled = id => pendingCurveVisibility.get(id)?.enabled ??
  state?.curveVisibility?.[id] ?? defaultChartSeries.has(id);
const el = (tag, cls, value) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (value !== undefined) e.textContent = value;
  return e;
};
const label = p => p?.[language] || p?.id || '—';
const point = id => state?.points?.find(p => p.id === id);
const devicePoint = id => state?.devicePoints?.find(p => p.id === id);
const parameterPoint = id => state?.parameterPoints?.find(p => p.id === id) || devicePoint(id);
const calendarPoint = p => ['holiday', 'vacation'].includes(p?.kind);
const complexPoint = p => p.kind === 'schedule' || calendarPoint(p);
const requestId = () => Array.from(
  crypto.getRandomValues(new Uint8Array(16)), n => n.toString(16).padStart(2, '0')
).join('');
const fmt = value => new Intl.NumberFormat(language, {
  maximumFractionDigits: 4
}).format(value);
const dateTime = ts => ts ? new Date(ts * 1000).toLocaleString(language === 'de' ? 'de-DE' : 'en-GB', {
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit'
}) : '—';
const shortTime = ts => new Date(ts * 1000).toLocaleTimeString(language === 'de' ? 'de-DE' : 'en-GB', {
  hour: '2-digit',
  minute: '2-digit'
});
const boolPoint = p => /bool|coil/i.test(p?.kind || '') && !p?.unit;

function display(p, v, unit = true) {
  if (v === null) return t('unavailable');
  if (p?.kind === 'schedule' && Array.isArray(v)) {
    return dayIntervals(v).map(([start, end]) => `${clockTime(start)}–${clockTime(end)}`).join(' · ') || t('noSchedulePeriods');
  }
  if (p && ['holiday', 'vacation'].includes(p.kind) && Array.isArray(v)) {
    const rows = calendarRows(p.kind, v);
    return rows.map(([first, last, circuits]) => rowDate(first) +
      (last ? '–' + rowDate(last) + ' · ' + circuitLabels(circuits) : '')).join(' · ') || t('emptyCalendar');
  }
  if (v === undefined || !Number.isFinite(Number(v))) return '—';
  if (p?.format === 'calendar-word') {
    if (v === 0) return t('emptyCalendar');
    if (v === 9999) return t('calendarInactive');
    return rowDate(v);
  }
  if (p?.format === 'circuit-mask') return v ? circuitLabels(v) : t('calendarInactive');
  if (p?.format === 'time-hhmm') return String(Math.floor(v / 100)).padStart(2, '0') + ':' + String(v % 100).padStart(2, '0');
  if (p?.format === 'firmware') return Number(v).toFixed(2);
  if (p?.format === 'system') return Number(v).toFixed(1);
  if (p?.format === 'date-ddmm') {
    const day = String(Math.floor(v / 100)).padStart(2, '0');
    const month = String(v % 100).padStart(2, '0');
    return `${day}.${month}.`;
  }
  const option = parameterChoices(p)?.find(entry => entry[0] === v);
  if (option) return option[language === 'en' ? 2 : 1];
  if (boolPoint(p)) return t(Number(v) ? 'on' : 'off');
  return fmt(Number(v)) + (unit && p?.unit ? ' ' + p.unit : '');
}

function readingIsStale(row) {
  return Boolean(row?.ts) &&
    (!state.connected || Date.now() / 1000 - row.ts > Math.max(120, 3 * (state.pollSeconds || 0)));
}

function ageTag(row) {
  if (!row?.ts) return t('notRead');
  return (readingIsStale(row) ? t('stale') + ' · ' : '') + dateTime(row.ts);
}
async function api(path, body) {
  const options = {
    cache: 'no-store',
    headers: {
      Accept: 'application/json'
    }
  };
  if (body !== undefined) {
    options.method = 'POST';
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }
  const res = await fetch(path, options);
  if (res.status === 401) {
    location.replace('/login');
    throw Error('AUTHENTICATION_REQUIRED');
  }
  let result;
  try {
    result = await res.json();
  } catch {
    throw Error(t('requestError') + ' (HTTP ' + res.status + ')');
  }
  if (!res.ok) {
    const error = Error(typeof result.error === 'string' ? deviceError(result.error) : (result.detail ||
      t('requestError') + ' (HTTP ' + res.status + ')'));
    error.status = res.status;
    throw error;
  }
  return result;
}

function notice(msg, bad = false) {
  const box = byId('message');
  box.textContent = msg;
  box.hidden = !msg;
  box.classList.toggle('error', bad);
}

function route() {
  if (interfaceClosed) return;
  const previous = page;
  const requested = location.hash.slice(1);
  page = ['overview', 'parameters', 'records', 'connection', 'maintenance'].includes(requested)
    ? requested : 'overview';
  all('.page').forEach(section => {
    section.hidden = section.id !== page;
  });
  all('[data-nav]').forEach(a => {
    if (a.dataset.nav === page) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  });
  if (page !== 'overview') hideChartHover();
  if (state && page === 'overview') {
    drawChart();
    if (Date.now() - lastHistory > 15000) loadHistory();
  }
  if (page !== previous) window.scrollTo(0, 0);
  if (state && page === 'parameters') {
    renderParams();
    refresh();
  }
  if (state && page === 'records') updateConfigFiles();
}

function translate() {
  document.documentElement.lang = language;
  byId('language').value = language;
  all('[data-t]').forEach(item => {
    item.textContent = t(item.dataset.t);
  });
  updateSimulatorLabel();
  toggleConnectionFields();
  byId('windows').setAttribute('aria-label', t('range'));
  byId('legend').setAttribute('aria-label', t('chartLegend'));
  byId('chart').setAttribute('aria-label', t('history'));
  byId('customCurveColor').setAttribute('aria-label', t('customCurveColor'));
  byId('customCurveColor').title = t('customCurveColor');
  byId('resetCurveStyle').title = t('curveDefault') + ' · ' + t('curveStyles');
  for (const button of all('.device-picker')) {
    button.setAttribute('aria-label', t('chooseDeviceValues'));
    button.title = t('chooseDeviceValues');
  }
  for (const id of ['foldDeviceReadings', 'unfoldDeviceReadings']) {
    const button = byId(id);
    button.title = t(id);
    button.setAttribute('aria-label', button.title);
  }
  sendToWindow('language');
  paramKey = '';
  snapKey = '';
  if (state) {
    renderState();
    if (reviewChanges.length) renderReview();
    if (compareData) renderComparison();
    drawChart();
  }
}

function sendToWindow(action) {
  const bridge = window.webkit?.messageHandlers?.trovisWindow;
  if (!bridge) return false;
  bridge.postMessage({action, language});
  return true;
}

function presentState(s) {
  const next = JSON.stringify([s.mode, s.profile?.host, s.profile?.port, s.profile?.unit, s.profile?.controller]);
  const reset = state && state.dataReset?.id !== s.dataReset?.id ? s.dataReset : null;
  const changedConnection = profileKey !== next;
  const chartChanged = JSON.stringify([state?.seriesStyles, state?.curveVisibility]) !==
    JSON.stringify([s.seriesStyles, s.curveVisibility]);
  if (!changedConnection && !reset && !s.parameterPoints && state?.parameterPoints) {
    s.parameterPoints = state.parameterPoints;
    s.parameterValues = state.parameterValues;
    s.parameterChoices = state.parameterChoices;
  }
  if (state?.lastSuccess !== s.lastSuccess) lastHistory = 0;
  if (profileKey && (changedConnection || reset)) {
    for (const id of ['scheduleDialog', 'calendarDialog', 'deviceEditDialog', 'devicePickerDialog', 'deleteSnapshotDialog', 'configFileDialog']) {
      if (byId(id).open) byId(id).close();
    }
    drafts.clear();
    cancelReview();
    clearSnapshotComparison();
    samples = [];
    historyError = '';
    historyExcluded = 0;
    historyEpoch++;
    lastHistory = 0;
    paramKey = '';
    snapKey = '';
    if (changedConnection || reset?.scope === 'all') pendingCurveVisibility = new Map();
    if (reset) {
      if (reset.scope === 'all') {
        profileDirty = false;
        configJob = null;
        rememberConfigJob();
      }
    } else notice(t('changedProfile'));
  }
  profileKey = next;
  state = s;
  if (reset?.scope === 'all') rememberConfigJob();
  if (changedConnection || reset?.scope === 'all') {
    loadConfigSession();
    window.dispatchEvent(new Event('trovis-profile-changed'));
  }
  renderState();
  if (changedConnection || reset || chartChanged) drawChart();
}
async function refresh() {
  if (refreshing || interfaceClosed) return;
  refreshing = true;
  const epoch = ++stateEpoch;
  try {
    const s = await api(page === 'parameters' ? '/api/state?parameters=1' : '/api/state');
    if (epoch !== stateEpoch) return;
    byId('serviceError').hidden = true;
    presentState(s);
  } catch (e) {
    if (epoch !== stateEpoch) return;
    const err = byId('serviceError');
    err.textContent = t('service') + ' · ' + e.message;
    err.hidden = false;
    if (state) {
      state.connected = false;
      renderStatus();
      renderDeviceValues();
      if (page === 'parameters') renderParams();
    }
  } finally {
    refreshing = false;
  }
}

function renderState() {
  const {model, firmware, firmwareSeries, system} = state.controller;
  const firmwareLabel = state.connected ? firmware : firmwareSeries;
  byId('brandModel').textContent = model;
  document.title = `TROVIS MANAGER · ${model}`;
  for (const line of all('[data-t="profileLine"]')) line.textContent = `FW ${firmwareLabel} · ${t('systemLabel')} ${system}`;
  byId('resetData').disabled = false;
  byId('logout').hidden = !state.serverMode;
  renderStatus();
  renderDeviceValues();
  if (page === 'parameters') renderParams();
  const address = byId('connectionStation');
  address.hidden = state.stationAddress == null;
  address.textContent = t('currentStation') + ' · ' + (state.stationAddress ?? '—');
  const controllerBusy = state.jobs.some(activeJob);
  byId('changeStation').disabled = controllerBusy;
  byId('restartController').disabled = controllerBusy;
  all('.device-picker').forEach(button => { button.disabled = false; });
  renderJobs();
  renderSnapshots();
  if (page === 'records') updateConfigFiles();
  if (!profileDirty) syncProfileForm();
  if (page === 'overview' && Date.now() - lastHistory > 15000) loadHistory();
}

function modeName(mode) {
  return {demo: t('demo'), proxy: 'Modbus TCP - Proxy', rtu_over_tcp: 'Modbus RTU over TCP',
    native: 'TROVIS-VIEW'}[mode] || mode;
}

function renderStatus() {
  byId('historySource').textContent = state.mode === 'demo' ? t('simulatedHistory') : '';
  const badge = byId('modeBadge');
  badge.textContent = modeName(state.mode);
  badge.classList.toggle('proxy', state.mode !== 'demo');
  const failed = !state.connected && (Boolean(state.lastSuccess) || state.jobs.some(j => ['partial', 'error']
    .includes(j.status)));
  const dot = byId('connectionDot');
  dot.className = 'dot ' + (state.connected ? 'ok' : failed ? 'warn' : '');
  byId('connectionStatus').textContent = t(state.connected ? 'connected' : failed ? 'offline' : 'waiting');
  byId('lastRead').textContent = t('lastRead') + ' · ' + dateTime(state.lastSuccess);
}
const measureOrder = new Map([
  'sensor.vf1', 'heating.flow.target', 'sensor.ruef1', 'sensor.af1', 'sensor.rf1', 'sensor.sf1',
  'hotwater.target', 'heating.up1', 'hotwater.slp', 'hotwater.zp', 'heating.control-output', 'system.alarm', 'rk1.room.day', 'rk1.room.night'
].map((id, rank) => [id, rank]));

const compareDeviceOrder = (a, b) =>
  (measureOrder.get(a.id) ?? measureOrder.size) - (measureOrder.get(b.id) ?? measureOrder.size);

function orderedDevicePoints() {
  return (state.devicePoints || []).slice().sort(compareDeviceOrder);
}

const registerNotation = {
  holding: ['HR', 40001],
  input: ['IR', 30001],
  coil: ['CL', 1],
  discrete: ['DI', 10001]
};

function readingRegister(point) {
  const notation = registerNotation[point.kind];
  const address = notation && Number.isInteger(point.address) ? notation[0] + (notation[1] + point.address) : '';
  return point.format === 'operating-mode' ? address : point.reference || address;
}

let deviceRenderKey = '';

function renderDeviceValues() {
  const top = state.topDevicePoints;
  const points = [...top.map(devicePoint), ...orderedDevicePoints().filter(p => !top.includes(p.id))];
  const signature = JSON.stringify([language, profileKey, points.map(p => p.id)]);
  if (signature !== deviceRenderKey) {
    const cards = points.map((p, index) => {
      const card = el('article', index < 4 ? 'metric mainmetric' : 'metric reading');
      card.dataset.id = p.id;

      const name = el('h3', '', label(p).replace(/ · (Ausgang|output)$/, ''));
      name.title = label(p);
      const heading = el('div', 'reading-name');
      heading.append(name);
      const reference = readingRegister(p);
      if (reference) {
        const register = el('small', 'reading-register', reference);
        register.title = p.reference || reference;
        heading.append(register);
      }
      const reading = el('div', 'reading-value');
      if (p.write || p.action) reading.append(deviceEditButton(p, true));
      reading.append(el('div', 'number'));
      card.append(heading, reading, el('div', 'sub'));
      return card;
    });
    byId('metrics').replaceChildren(...(cards.length ? cards.slice(0, 4) :
      [el('p', 'muted', t('noDeviceSelection'))]));
    byId('readings').replaceChildren(...cards.slice(4));
    deviceRenderKey = signature;
    lastHistory = 0;
    historyEpoch++;
    drawChart();
  }
  for (const card of all('#metrics .metric, #readings .metric')) {
    const p = devicePoint(card.dataset.id), reading = state.values[p.id];
    card.style.setProperty('--tone', p.chartUnit == null ? '#647971' : styleForSeries(p.id).color);
    const value = card.querySelector('.number');
    const flag = reading?.v != null && boolPoint(p);
    const alarm = flag && p.id === 'system.alarm';
    value.textContent = alarm && !reading.v ? t('noAlarm') : display(p, reading?.v, false);
    value.classList.toggle('notAvailable', reading?.v === null);
    value.classList.toggle('reading-flag', flag);
    value.classList.toggle('flag-good', flag && (alarm ? !reading.v : Boolean(reading.v)));
    value.classList.toggle('flag-bad', alarm && Boolean(reading.v));
    if (p.unit && reading?.v != null) value.append(' ', el('small', '', p.unit));
    const age = ageTag(reading);
    value.title = age;
    const sub = card.querySelector('.sub');
    const stale = readingIsStale(reading);
    sub.textContent = age;
    sub.hidden = Boolean(reading?.ts) && !stale;
    sub.classList.toggle('stale', stale);
    setEditorState(card.querySelector('button'), p, reading);
  }
  updateCount();
}

function updateSimulatorLabel() {
  const model = byId('controller').selectedOptions[0]?.dataset.model;
  const label = model ? t('internalSimulator').replace('{model}', model) : t('demo');
  const option = byId('simulatorMode');
  if (option.textContent !== label) option.textContent = label;
}

function syncProfileForm() {
  byId('mode').value = state.mode;
  byId('controller').value = state.profile.controller;
  updateSimulatorLabel();
  for (const k of ['host', 'port', 'unit', 'timeout']) byId(k).value = state.profile[k] ?? '';
  byId('pollSeconds').value = state.pollSeconds;
  toggleConnectionFields();
}

function toggleConnectionFields() {
  const mode = byId('mode').value;
  const external = mode !== 'demo';
  byId('connectionHostLabel').textContent = t(mode === 'rtu_over_tcp' ? 'adapterHost' : 'host');
  for (const k of ['host', 'port', 'unit', 'timeout']) {
    byId(k).disabled = !external;
    byId(k).required = external;
  }
}
async function submitProfile(e) {
  e.preventDefault();
  const mode = byId('mode').value;
  const body = {
    mode,
    controller: byId('controller').value,
    host: byId('host').value.trim(),
    pollSeconds: Number(byId('pollSeconds').value)
  };
  for (const k of ['port', 'unit', 'timeout']) body[k] = Number(byId(k).value);
  try {
    await curveSave;
    await api('/api/profile', body);
    profileDirty = false;
    await refresh();
    notice(t('saved'));
  } catch (err) {
    notice(err.message, true);
  }
}
async function loadHistory() {
  if (!state || interfaceClosed) return;
  const epoch = ++historyEpoch;
  lastHistory = Date.now();
  try {
    const data = await api('/api/history?hours=' + hours);
    if (epoch !== historyEpoch) return;
    samples = data.samples || [];
    historyInterval = Number(data.interval) || 0;
    historyExcluded = Number(data.excluded) || 0;
    historyError = '';
  } catch (err) {
    if (epoch !== historyEpoch) return;
    samples = [];
    historyExcluded = 0;
    historyError = err.message;
  }
  drawChart();
}

function paintCurveSwatch(swatch, color, pattern) {
  swatch.style.color = color;
  const dash = curvePatterns[pattern].dash;
  swatch.style.backgroundColor = dash.length ? 'transparent' : color;
  let end = 0;
  const stops = dash.map((length, index) => {
    const start = end;
    end += length;
    return (index % 2 ? 'transparent' : color) + ' ' + start + 'px ' + end + 'px';
  });
  swatch.style.backgroundImage = stops.length ? 'repeating-linear-gradient(90deg, ' + stops.join(', ') + ')' : 'none';
}

let curvePickerKey = '';
let curveSave = Promise.resolve();

function toggleCurveVisibility(point) {
  const pending = pendingCurveVisibility;
  const change = {point, enabled: !seriesEnabled(point), expectedProfile: configTarget()};
  pending.set(point, change);
  drawChart();
  curveSave = curveSave.then(async () => {
    if (pending !== pendingCurveVisibility || pending.get(point) !== change) return;
    try {
      const {enabled} = await api('/api/curve-visibility', change);
      if (pending !== pendingCurveVisibility) return;
      // A refresh begun before this save may still carry the previous visibility.
      stateEpoch++;
      state.curveVisibility = {...state.curveVisibility, [point]: enabled};
    } catch (error) {
      if (pending === pendingCurveVisibility) notice(error.message, true);
    } finally {
      if (pending === pendingCurveVisibility && pending.get(point) === change) {
        pending.delete(point);
        if (seriesEnabled(point) !== change.enabled) drawChart();
      }
    }
  });
}

function saveCurveStyle(style) {
  const profile = profileKey;
  const point = byId('curveSeries').value;
  const expectedProfile = configTarget();
  curveSave = curveSave.then(async () => {
    if (profile !== profileKey) return;
    try {
      const result = await api('/api/curve-style', {point, style, expectedProfile});
      if (profile !== profileKey) return;
      // Ignore a state refresh that began before the updated style was saved.
      stateEpoch++;
      state.seriesStyles = {...state.seriesStyles, [point]: result.style};
      renderDeviceValues();
      drawChart();
    } catch (error) {
      if (profile === profileKey) {
        drawChart();
        notice(error.message, true);
      }
    }
  });
}

const curveToggle = byId('curveStyleToggle');
const curveEditor = byId('curveEditor');
const curvePicker = byId('curveSeries');
const customCurveColor = byId('customCurveColor');
const colorButtons = curveColors.map(([color, name]) => {
  const button = el('button', 'curve-color-option');
  button.type = 'button';
  button.dataset.color = color;
  button.style.setProperty('--curve-color', color);
  button.onclick = () => saveCurveStyle({color});
  customCurveColor.before(button);
  return {button, color, name};
});
const patternButtons = Object.entries(curvePatterns).map(([pattern, {label: name}]) => {
  const button = el('button', 'curve-pattern-option');
  const swatch = el('span', 'swatch');
  swatch.setAttribute('aria-hidden', 'true');
  const caption = el('span');
  button.type = 'button';
  button.dataset.pattern = pattern;
  button.append(swatch, caption);
  button.onclick = () => saveCurveStyle({pattern});
  byId('curvePatterns').append(button);
  return {button, swatch, caption, pattern, name};
});
curveToggle.onclick = () => {
  curveEditor.hidden = !curveEditor.hidden;
  curveToggle.setAttribute('aria-expanded', String(!curveEditor.hidden));
  drawChart();
};
curvePicker.onchange = drawChart;
customCurveColor.onchange = () => saveCurveStyle({color: customCurveColor.value});
byId('resetCurveStyle').onclick = () => saveCurveStyle(null);

function renderCurveEditor(lines) {
  curveToggle.disabled = !lines.length;
  if (!lines.length) {
    curveEditor.hidden = true;
    curveToggle.setAttribute('aria-expanded', 'false');
  }
  if (curveEditor.hidden) return;
  const signature = JSON.stringify([language, profileKey, lines.map(point => point.id)]);
  if (curvePickerKey !== signature) {
    const previous = curvePicker.value;
    curvePicker.replaceChildren(...lines.map(point => new Option(label(point), point.id)));
    if (lines.some(point => point.id === previous)) curvePicker.value = previous;
    curvePickerKey = signature;
  }
  const {color, pattern} = styleForSeries(curvePicker.value);
  customCurveColor.value = color;
  for (const {button, color: preset, name} of colorButtons) {
    button.setAttribute('aria-pressed', String(preset === color));
    button.setAttribute('aria-label', t(name));
    button.title = t(name);
  }
  for (const option of patternButtons) {
    option.button.setAttribute('aria-pressed', String(option.pattern === pattern));
    option.caption.textContent = t(option.name);
    paintCurveSwatch(option.swatch, color, option.pattern);
  }
}

let legendKey = '';

function renderLegend(lines) {
  const legend = byId('legend');
  const signature = JSON.stringify([language, profileKey, lines.map(point => point.id)]);
  if (signature !== legendKey) {
    legend.replaceChildren(...lines.map(point => {
      const button = el('button');
      button.type = 'button';
      button.dataset.series = point.id;
      button.title = label(point);
      button.setAttribute('aria-label', label(point));

      const swatch = el('span', 'swatch');
      swatch.setAttribute('aria-hidden', 'true');
      const short = shortSeriesNames[point.id]?.[language === 'en' ? 1 : 0];
      button.append(swatch, el('span', 'series-label', short || label(point)));
      button.onclick = () => toggleCurveVisibility(point.id);
      return button;
    }));
    legendKey = signature;
  }
  for (const button of legend.children) {
    const id = button.dataset.series;
    const {color, pattern} = styleForSeries(id);
    button.setAttribute('aria-pressed', String(seriesEnabled(id)));
    paintCurveSwatch(button.firstElementChild, color, pattern);
  }
  legend.hidden = !lines.length;
}

function chartGroups(enabled, rows) {
  const groups = new Map();
  for (const point of enabled) {
    let low = Infinity;
    let high = -Infinity;
    for (const row of rows) {
      const value = row.values[point.id];
      if (!Number.isFinite(value)) continue;
      low = Math.min(low, value);
      high = Math.max(high, value);
    }
    if (!Number.isFinite(low)) continue;

    const unit = point.chartUnit;
    const key = unit === 'switch' ? point.id : unit;
    const group = groups.get(key) || {unit, points: [], low, high};
    group.points.push(point);
    group.low = Math.min(group.low, low);
    group.high = Math.max(group.high, high);
    groups.set(key, group);
  }
  const rank = unit => unit === '°C' ? 0 : unit === 'switch' ? 2 : 1;
  return [...groups.values()].sort((a, b) => rank(a.unit) - rank(b.unit));
}

function plotAxis(group) {
  if (group.unit === 'switch') {
    return {min: -.12, max: 1.12, ticks: [0, 1], text: value => t(value ? 'on' : 'off')};
  }
  const approxStep = Math.max((group.high - group.low) / 4, group.unit === '°C' ? 1 : .01);
  const magnitude = 10 ** Math.floor(Math.log10(approxStep));
  const step = [1, 2, 2.5, 5, 10].find(value => value * magnitude >= approxStep) * magnitude;
  const min = Math.floor((group.low - step * .24) / step) * step;
  const max = Math.ceil((group.high + step * .24) / step) * step;
  const ticks = Array.from({length: Math.round((max - min) / step) + 1}, (_, index) => min + index * step);
  const text = value => group.unit === '°C' ? fmt(value) + '°' : [fmt(value), group.unit].filter(Boolean).join(' ');
  return {min, max, ticks, text};
}

function drawPlot(canvas, group, {rows, start, now, maxGap}) {
  const rect = canvas.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  const width = Math.round(rect.width), height = Math.round(rect.height);
  const dpr = window.devicePixelRatio || 1;
  canvas.width = width * dpr;
  canvas.height = height * dpr;
  if (!group) return;

  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);
  ctx.font = '11px system-ui';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#53645b';
  const axis = plotAxis(group);
  const left = Math.ceil(Math.max(...axis.ticks.map(value => ctx.measureText(axis.text(value)).width))) + 11;
  const right = width - 12, top = 11, bottom = height - 23;
  const x = time => left + (time - start) / (now - start) * (right - left);
  const y = value => bottom - (value - axis.min) / (axis.max - axis.min) * (bottom - top);
  const ticks = width < 450 ? 3 : 5;
  // Subdivide each labeled time interval and each numeric value interval.
  const columns = (ticks - 1) * 3;
  ctx.strokeStyle = '#e6eae3';
  if (group.unit !== 'switch') {
    for (let index = 1; index < axis.ticks.length; index++) {
      const row = Math.round(y((axis.ticks[index - 1] + axis.ticks[index]) / 2)) + .5;
      ctx.beginPath();
      ctx.moveTo(left, row);
      ctx.lineTo(right, row);
      ctx.stroke();
    }
  }
  for (let index = 1; index < columns; index++) {
    const column = Math.round(left + (right - left) * index / columns) + .5;
    ctx.strokeStyle = index % 3 === 0 ? '#dce1d9' : '#e6eae3';
    ctx.beginPath();
    ctx.moveTo(column, top);
    ctx.lineTo(column, bottom);
    ctx.stroke();
  }
  ctx.textAlign = 'right';
  ctx.strokeStyle = '#dce1d9';
  for (const value of axis.ticks) {
    const row = Math.round(y(value)) + .5;
    ctx.fillText(axis.text(value), left - 7, row);
    ctx.beginPath();
    ctx.moveTo(left, row);
    ctx.lineTo(right, row);
    ctx.stroke();
  }

  for (let index = 0; index < ticks; index++) {
    const time = start + (now - start) * index / (ticks - 1);
    ctx.textAlign = index === 0 ? 'left' : index === ticks - 1 ? 'right' : 'center';
    const date = hours > 24 ? new Date(time * 1000).toLocaleDateString(language, {
      day: '2-digit',
      month: '2-digit'
    }) + ' ' : '';
    ctx.fillText(date + shortTime(time), x(time), bottom + 12);
  }

  for (const point of group.points) {
    const {color, pattern} = styleForSeries(point.id);
    ctx.strokeStyle = ctx.fillStyle = color;
    ctx.lineCap = pattern === 'dotted' ? 'round' : 'butt';
    ctx.setLineDash(curvePatterns[pattern].dash);
    ctx.lineWidth = 1.6;
    ctx.lineJoin = 'round';
    ctx.beginPath();
    const isolated = [];
    let previous = null;
    let single = null;
    let latest = null;
    for (const row of rows) {
      const value = row.values[point.id];
      if (!Number.isFinite(value)) {
        if (single) isolated.push(single);
        single = previous = null;
        continue;
      }
      const pointX = x(row.ts), pointY = y(value);
      latest = [pointX, pointY];
      if (!previous || row.ts - previous.time > maxGap) {
        if (single) isolated.push(single);
        ctx.moveTo(pointX, pointY);
        single = latest;
      } else {
        if (group.unit === 'switch') ctx.lineTo(pointX, y(previous.value));
        ctx.lineTo(pointX, pointY);
        single = null;
      }
      previous = {time: row.ts, value};
    }
    ctx.stroke();
    // Mark stand-alone readings and the latest value without obscuring line patterns.
    if (single) isolated.push(single);
    for (const marker of isolated) {
      if (marker === latest) continue;
      ctx.beginPath();
      ctx.arc(...marker, 1.25, 0, Math.PI * 2);
      ctx.fill();
    }
    if (latest) {
      ctx.beginPath();
      ctx.arc(...latest, 2.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  return {canvas, group, rows, start, now, maxGap, left, right, top, bottom, x, y};
}

const chartPanel = byId('chart').closest('.trend');
const chartHover = byId('chartHover');
const chartTooltip = byId('chartTooltip');
let chartPlots = [], chartPointer = null;

function hideChartHover() {
  chartPointer = null;
  chartHover.hidden = true;
}

// Snap to a recorded reading. Across a disconnected section, only points
// immediately adjacent to the pointer are eligible; never interpolate missing data.
function nearestPlotSample(plot, pointerX) {
  const time = plot.start + (pointerX - plot.left) / (plot.right - plot.left) * (plot.now - plot.start);
  let nearest = null, distance = Infinity, connected = false, previous = null;
  for (const row of plot.rows) {
    if (plot.group.points.some(point => Number.isFinite(row.values[point.id]))) {
      const delta = Math.abs(plot.x(row.ts) - pointerX);
      if (delta < distance) {
        nearest = row;
        distance = delta;
      }
    }
    if (previous && previous.ts <= time && time <= row.ts && row.ts - previous.ts <= plot.maxGap) {
      connected = plot.group.points.some(point => Number.isFinite(previous.values[point.id]) &&
        Number.isFinite(row.values[point.id]));
    }
    previous = row;
  }
  return distance <= 6 || connected ? nearest : null;
}

function renderChartHover() {
  if (!chartPointer || page !== 'overview' || interfaceClosed) {
    chartHover.hidden = true;
    return;
  }
  const active = chartPlots.find(plot => {
    const rect = plot.canvas.getBoundingClientRect();
    const x = chartPointer.x - rect.left, y = chartPointer.y - rect.top;
    return plot.left <= x && x <= plot.right && plot.top <= y && y <= plot.bottom;
  });
  if (!active) {
    chartHover.hidden = true;
    return;
  }
  const rect = active.canvas.getBoundingClientRect();
  const reading = nearestPlotSample(active, chartPointer.x - rect.left);
  if (!reading) {
    chartHover.hidden = true;
    return;
  }

  const marks = [];
  const entries = [];
  chartHover.hidden = false;
  const origin = chartHover.getBoundingClientRect();
  for (const plot of chartPlots) {
    const bounds = plot.canvas.getBoundingClientRect();
    const x = bounds.left - origin.left + Math.min(plot.right, Math.max(plot.left, plot.x(reading.ts)));
    const top = bounds.top - origin.top;
    const line = el('div', 'chart-hover-line');
    line.style.left = `${x}px`;
    line.style.top = `${top + plot.top}px`;
    line.style.height = `${plot.bottom - plot.top}px`;
    marks.push(line);
    for (const point of plot.group.points) {
      const value = reading.values[point.id];
      const {color, pattern} = styleForSeries(point.id);
      const entry = el('div', 'chart-tooltip-row');
      entry.dataset.series = point.id;
      const swatch = el('span', 'swatch');
      swatch.setAttribute('aria-hidden', 'true');
      paintCurveSwatch(swatch, color, pattern);
      const name = shortSeriesNames[point.id]?.[language === 'en' ? 1 : 0] || label(point);
      entry.append(swatch, el('span', 'chart-tooltip-label', name),
        el('span', 'chart-tooltip-value', Number.isFinite(value) ? display(point, value) : '—'));
      entries.push(entry);
      if (Number.isFinite(value)) {
        const marker = el('div', 'chart-hover-marker');
        marker.style.color = color;
        marker.style.left = `${x}px`;
        marker.style.top = `${top + plot.y(value)}px`;
        marks.push(marker);
      }
    }
  }
  byId('chartHoverMarks').replaceChildren(...marks);
  byId('chartTooltipTime').textContent = dateTime(reading.ts);
  byId('chartTooltipValues').replaceChildren(...entries);
  const anchor = rect.left - origin.left + active.x(reading.ts);
  const minLeft = rect.left - origin.left + 4;
  const maxLeft = rect.right - origin.left - chartTooltip.offsetWidth - 4;
  const left = anchor + 14 + chartTooltip.offsetWidth <= rect.right - origin.left
    ? anchor + 14 : anchor - chartTooltip.offsetWidth - 14;
  chartTooltip.style.left = `${Math.max(minLeft, Math.min(maxLeft, left))}px`;
  const preferredTop = rect.top - origin.top + active.top + 6;
  const maxTop = window.innerHeight - origin.top - chartTooltip.offsetHeight - 8;
  chartTooltip.style.top = `${Math.max(4, 56 - origin.top, Math.min(preferredTop, maxTop))}px`;
}

function showChartHover(event) {
  chartPointer = {x: event.clientX, y: event.clientY};
  renderChartHover();
}

chartPanel.addEventListener('pointermove', event => {
  if (event.pointerType !== 'touch') showChartHover(event);
});
chartPanel.addEventListener('pointerup', event => {
  if (event.pointerType === 'touch' && event.isPrimary && chartPlots.some(plot => plot.canvas === event.target)) {
    showChartHover(event);
  }
});
chartPanel.addEventListener('pointerleave', event => {
  if (event.pointerType !== 'touch') hideChartHover();
});
chartPanel.addEventListener('pointercancel', hideChartHover);
document.addEventListener('pointerdown', event => {
  if (chartPointer && !chartPlots.some(plot => plot.canvas === event.target)) hideChartHover();
});
window.addEventListener('scroll', hideChartHover, {passive: true});

function setDeviceReadingsFolded(folded) {
  const fold = byId('foldDeviceReadings');
  const unfold = byId('unfoldDeviceReadings');
  chartPanel.parentElement.classList.toggle('readings-folded', folded);
  unfold.hidden = !folded;
  for (const button of [fold, unfold]) button.setAttribute('aria-expanded', String(!folded));
  (folded ? unfold : fold).focus({preventScroll: true});
  hideChartHover();
  drawChart();
}

byId('foldDeviceReadings').onclick = () => setDeviceReadingsFolded(true);
byId('unfoldDeviceReadings').onclick = () => setDeviceReadingsFolded(false);

function plotLabel(group) {
  if (group.points.length === 1) return label(group.points[0]);
  return group.unit || t('unitlessChart');
}

function drawChart() {
  if (!state || page !== 'overview' || interfaceClosed) return;
  for (const button of all('[data-hours]')) {
    button.setAttribute('aria-pressed', String(Number(button.dataset.hours) === hours));
  }
  const lines = orderedDevicePoints().filter(point => point.chartUnit != null);
  renderCurveEditor(lines);
  renderLegend(lines);
  const enabled = lines.filter(point => seriesEnabled(point.id));
  const title = enabled.some(point => point.chartUnit !== '°C') ? t('measurementHistory') : t('history');
  byId('chartTitle').textContent = title;

  const quality = byId('historyQuality');
  quality.hidden = historyExcluded === 0;
  if (historyExcluded) {
    const [minimum, maximum] = state.temperatureRange;
    const range = fmt(minimum) + (language === 'de' ? ' bis ' : ' to ') + fmt(maximum) + ' °C';
    quality.textContent = language === 'de'
      ? fmt(historyExcluded) + ' Temperaturwerte außerhalb von ' + range + ' ausgeblendet.'
      : 'Excluded ' + fmt(historyExcluded) + ' temperature readings outside ' + range + '.';
  }

  const now = Date.now() / 1000;
  const start = now - hours * 3600;
  const rows = samples.filter(row => row.ts >= start && row.ts <= now + 1);
  const cadence = Math.max(historyInterval, state.pollSeconds || 0, state.mode === 'demo' ? 60 : 0);
  const plotWindow = {rows, start, now, maxGap: Math.max(cadence * 2.5, 20)};
  const [main, ...extra] = historyError ? [] : chartGroups(enabled, rows);
  const msg = byId('plotMessage');
  msg.textContent = historyError || (!lines.length ? t('noChartPoints') :
    !enabled.length ? t('noSeries') : !main ? t('noHistory') : '');

  const canvas = byId('chart');
  canvas.dataset.unit = main?.unit ?? '';
  canvas.setAttribute('aria-label', main ? title + ' · ' + plotLabel(main) : title);
  canvas.parentElement.classList.toggle('compact-plot', main?.unit === 'switch');
  chartPlots = [drawPlot(canvas, main, plotWindow)].filter(Boolean);

  const additional = extra.map(group => {
    const section = el('section', 'additional-plot');
    const subtitle = el('h3', '', plotLabel(group));
    const graph = el('canvas');
    graph.dataset.unit = group.unit;
    graph.setAttribute('role', 'img');
    graph.setAttribute('aria-label', subtitle.textContent);
    section.append(subtitle, graph);
    return {section, graph, group};
  });
  byId('additionalPlots').replaceChildren(...additional.map(plot => plot.section));
  for (const {graph, group} of additional) {
    const plot = drawPlot(graph, group, plotWindow);
    if (plot) chartPlots.push(plot);
  }
  renderChartHover();
}

const parameterGroupNames = {
  configuration: ['Konfiguration', 'Configuration'],
  plant: ['Anlage', 'System'],
  rk1: ['Heizkreis Rk1', 'Heating circuit Rk1'],
  dhw: ['Trinkwasserkreis', 'Domestic hot water circuit'],
  across: ['Anlagenübergreifend', 'System-wide settings'],
  modbus: ['Modbus- und Zählerkommunikation', 'Modbus and meter communication'],
  fault: ['Fehlerinitialisierung', 'Error initialization'],
  parameters: ['Parameter', 'Parameters'],
  holiday: ['Feiertage', 'Public holidays'],
  vacation: ['Ferien', 'Vacation periods'],
  communication: ['Kommunikationsparameter', 'Communication parameters'],
  programs: ['Zeitprogramme', 'Time programs'],
  zp: ['Zirkulationspumpe', 'Circulation pump'],
  sensors: ['Sensoren', 'Sensors'],
  identification: ['Firmwareversion, Seriennummer', 'Firmware version, serial number'],
  roomDisplay: ['Erweiterte Anzeige - Raumleitgerät', 'Extended display - room panel'],
  logging: ['Datalogging', 'Data logging']
};

const parameterTree = [
  {id:'configuration', children:[
    {id:'plant'}, {id:'config-rk1', title:'rk1', groups:['co1']}, {id:'config-dhw', title:'dhw', groups:['co4']},
    {id:'config-across', title:'across', groups:['co5']}, {id:'modbus', groups:['co6']},
    {id:'fault', groups:['co8', 'fault']}
  ]},
  {id:'parameters', children:[
    {id:'rk1'}, {id:'dhw'}, {id:'across', children:[
      {id:'holiday'}, {id:'vacation'}
    ]}, {id:'communication'}
  ]},
  {id:'programs', children:[
    {id:'schedule.hk1', title:'rk1'}, {id:'schedule.dhw', title:'dhw'}, {id:'schedule.zp', title:'zp'}
  ]},
  {id:'sensors'}, {id:'identification'}, {id:'roomDisplay', note:'roomDisplayInfo'}, {id:'logging'}
];

// Display-only assignments for the pictured TROVIS-VIEW function blocks.
// IDs remain bound to their existing catalog definitions and write checks.
const parameterBlockMembers = {
  'config-rk1': {
    'co1.f01': [],
    'co1.f02': [],
    'co1.f03': ['rk1.return.limit-factor'],
    'co1.f04': [],
    'co1.f05': ['rk1.floor-drying.56', 'rk1.floor-drying.59', 'rk1.floor-drying.60',
      'rk1.floor-drying.61', 'rk1.floor-drying.62'],
    'co1.f07': [],
    'co1.f08': [],
    'co1.f09': ['rk1.short-adaptation.cycle', 'rk1.short-adaptation.kp'],
    'co1.f11': [],
    'co1.f12': ['rk1.controller.kp', 'rk1.controller.tn', 'rk1.controller.tv',
      'rk1.controller.ty', 'rk1.controller.hysteresis', 'rk1.controller.min-on', 'rk1.controller.min-off'],
    'co1.f13': ['rk1.controller.error-limit'],
    'co1.f14': [],
    'co1.f16': [],
    'co1.f17': [],
    'co1.f18': [],
    'co1.f20': [],
    'co1.f21': [],
    'co1.f22': []
  },
  'config-dhw': {
    'co4.f01': [],
    'co4.f02': [],
    'co4.f03': ['dhw.return.limit-factor'],
    'co4.f04': [],
    'co4.f05': [],
    'co4.f06': ['dhw.parallel.timeout', 'dhw.parallel.temperature'],
    'co4.f07': [],
    'co4.f08': ['dhw.priority.delay', 'dhw.priority.gain'],
    'co4.f09': [],
    'co4.f10': [],
    'co4.f11': [],
    'co4.f12': ['dhw.controller.hysteresis', 'dhw.controller.min-on', 'dhw.controller.min-off',
      'dhw.controller.kp', 'dhw.controller.tn', 'dhw.controller.tv', 'dhw.controller.ty'],
    'co4.f13': ['dhw.controller.error-limit'],
    'co4.f14': ['dhw.disinfection.weekday', 'dhw.disinfection.temperature',
      'dhw.disinfection.start', 'dhw.disinfection.end', 'dhw.disinfection.hold'],
    'co4.f15': [],
    'co4.f16': [],
    'co4.f19': [],
    'co4.f20': [],
    'co4.f21': []
  },
  'config-across': {
    'co5.f01': [],
    'co5.f02': [],
    'co5.f04': ['summer.start', 'summer.start-days', 'summer.end', 'summer.end-days', 'summer.outdoor-limit'],
    // The Modbus catalog has one delay value for the two outdoor compensation functions.
    'co5.f05-f06': ['co5.f05', 'co5.f06', 'outdoor.adjustment-delay'],
    'co5.f08': [],
    'co5.f09': ['frost.limit'],
    'co5.f10': [],
    'co5.f12': [],
    'co5.f14': [],
    'co5.f15': [],
    'co5.f16': [],
    'co5.f19': [],
    'co5.f21': [],
    'co5.f22': [],
    'co5.f23': [],
    'co5.f24': [],
    'co5.f25': []
  },
  modbus: {
    'co6.f01': [],
    'co6.f02': [],
    'co6.f07': [],
    'co6.f10': Array.from({length:6}, (_, i) =>
      ['address', 'type', 'mode'].map(field => `meter.wmz${i + 1}.${field}`)).flat(),
    'co6.f11': ['meter.flow-limit', 'meter.heating-flow-limit', 'meter.dhw-flow-limit', 'meter.flow-correction'],
    'co6.f12': ['meter.dhw-power-limit', 'meter.power-correction'],
    'co6.f13': [],
    'co6.f14': [],
    'co6.f20': []
  },
  fault: {
    'co8.f01': [],
    'co8.f02': []
  },
  sensors: {
    'sensor-measurements': ['sensor.af1', 'sensor.sf1', 'sensor.sf2', 'sensor.rf2',
      'sensor.ruef1', 'sensor.ruef2', 'sensor.rf1', 'sensor.vf1',
      'sensor.vf2', 'sensor.vf3', 'sensor.vf4', 'sensor.fg1', 'sensor.fg2'],
    'sensor-operation': ['heating.control-output', 'heating.up1', 'hotwater.zp', 'hotwater.slp',
      'rk1.operating-mode', 'dhw.operating-mode']
  }
};

// Titles for shared blocks and blocks whose parameters also exist in the 2.14 catalog.
const parameterBlockTitles = {
  'co5.f04': ['CO5 F04 · Sommerbetrieb', 'CO5 F04 · Summer mode'],
  'co5.f05-f06': ['CO5 F05/F06 · Verzögerte Außentemperaturanpassung', 'CO5 F05/F06 · Delayed outdoor temperature compensation'],
  'co5.f09': ['CO5 F09 · Frostschutzprogramm', 'CO5 F09 · Frost protection'],
  'co6.f11': ['CO6 F11 · Durchflussbegrenzung HK1', 'CO6 F11 · Flow limiting HC1'],
  'co6.f12': ['CO6 F12 · Leistungsbegrenzung HK1', 'CO6 F12 · Power limiting HC1'],
  'sensor-measurements': ['Sensormesswerte', 'Sensor readings'],
  'sensor-operation': ['Betrieb', 'Operation']
};

const parameterPreferredOrder = {
  rk1: ['rk1.curve.slope', 'rk1.curve.level', 'rk1.flow.minimum', 'rk1.flow.maximum',
    'rk1.outdoor.start.day', 'rk1.return.slope', 'rk1.return.level', 'rk1.return.base',
    'rk1.return.maximum', 'rk1.room.day', 'rk1.outdoor.stop.day', 'rk1.room.night', 'rk1.outdoor.stop.night'],
  dhw: ['dhw.setpoint.minimum', 'dhw.setpoint.maximum', 'dhw.hysteresis', 'dhw.charging-boost',
    'dhw.return.maximum', 'dhw.pump-lag', 'hotwater.target', 'dhw.setpoint.night']
};

const groupName = key => parameterGroupNames[key][language === 'en' ? 1 : 0];
const parameterChoices = p => p?.choices || state?.parameterChoices?.[p?.choiceList];
const programNames = {'schedule.hk1':'rk1', 'schedule.dhw':'dhw', 'schedule.zp':'zp'};

function dayIntervals(words) {
  const result = [];
  let start = null;
  for (let quarter = 0; quarter <= 96; quarter++) {
    const active = quarter < 96 && (words[Math.floor(quarter / 16)] & (1 << (quarter % 16)));
    if (active && start === null) start = quarter * 15;
    if (!active && start !== null) {
      result.push([start, quarter * 15]);
      start = null;
    }
  }
  return result;
}

function clockTime(minutes) {
  return `${String(Math.floor(minutes / 60)).padStart(2, '0')}:${String(minutes % 60).padStart(2, '0')}`;
}

function deviceEditButton(p, compact = false) {
  const button = compact ? el('button', 'device-edit icon-edit', '✎') : el('button', 'device-edit', t('editSchedule'));
  button.type = 'button';
  button.setAttribute('aria-label', label(p) + ' · ' + t('editSchedule'));
  button.onclick = () => p.action === 'station' ? openStationEditor() : openDeviceEditor(p);
  return button;
}

function scalarInput(p) {
  const options = parameterChoices(p) || (boolPoint(p) ? [[0, t('off'), t('off')], [1, t('on'), t('on')]] : null);
  const input = el(options ? 'select' : 'input');
  if (options) {
    for (const [val, de, en] of [['', '—', '—'], ...options]) {
      const option = el('option', '', language === 'en' ? en : de);
      option.value = val;
      input.append(option);
    }
  } else if (p.format === 'date-ddmm') {
    input.type = 'text';
    input.pattern = '[0-9]{1,2}\\.[0-9]{1,2}\\.?';
    input.placeholder = language === 'de' ? 'TT.MM.' : 'DD.MM.';
  } else if (p.format === 'time-hhmm') {
    input.type = 'time';
    input.min = '00:00';
    input.max = '23:45';
    input.step = '900';
  } else {
    input.type = 'number';
    input.inputMode = 'decimal';
    input.step = p.step ?? p.scale;
    input.min = p.min;
    input.max = p.max;
    input.placeholder = '—';
    input.autocomplete = 'off';
  }
  input.setAttribute('aria-label', label(p) + ' · ' + t('newValue'));
  return input;
}

function valueFromInput(p, text) {
  if (p.format === 'date-ddmm') return parseCalendarDate(text);
  if (p.format === 'time-hhmm') {
    const [hour, minute] = text.split(':').map(Number);
    return [0, 15, 30, 45].includes(minute) ? hour * 100 + minute : NaN;
  }
  return Number(text);
}

function parameterEditor(p) {
  if (complexPoint(p)) {
    const button = el('button', 'edit-schedule', t('editSchedule'));
    button.type = 'button';
    button.onclick = () => p.kind === 'schedule' ? openScheduleEditor(p) : openCalendar(p);
    button.setAttribute('aria-label', label(p) + ' · ' + t('editSchedule'));
    return button;
  }
  const input = scalarInput(p);
  input.dataset.id = p.id;
  input.value = drafts.get(p.id)?.text || '';
  input.addEventListener(input.tagName === 'SELECT' ? 'change' : 'input', () => {
    cancelReview();
    const old = drafts.get(p.id)?.old ?? state.parameterValues?.[p.id]?.v ?? state.values[p.id]?.v;
    if (!input.value && !input.validity.badInput) drafts.delete(p.id);
    else drafts.set(p.id, {old, text: input.value, invalid: !input.validity.valid});
    if (/^co\d+\.f\d+$/.test(p.id)) {
      const focused = document.activeElement === input;
      renderParams();
      if (focused && !input.isConnected) byId('params').querySelector(`select[data-id="${p.id}"]`)?.focus({preventScroll:true});
    } else updateCount();
  });
  return input;
}

function parameterRow(p, editable, nameText = label(p)) {
  const row = el('div', editable ? 'paramrow' : 'paramrow readonly');
  if (editable && parameterChoices(p)) row.classList.add('with-choices');
  if (complexPoint(p)) row.classList.add('schedule-row');
  row.dataset.id = p.id;
  const name = el('div', 'paramname', nameText);
  const reference = p.reference || readingRegister(p);
  const meta = el('div', 'meta parameter-meta');
  if (reference) meta.append(el('span', 'parameter-register', reference));
  const time = el('time', 'parameter-read-time');
  time.hidden = true;
  meta.append(time);
  name.append(meta);
  if (p.writeRestriction === 'connection' && !p.action) name.append(el('small', 'meta', t('linkRestriction')));
  if (p.format === 'operating-mode') name.append(el('small', 'meta', t('controlModeInfo')));
  if (p.id === 'co1.f02' && state.controller.model === '5573-1') {
    name.append(el('small', 'meta', t('weatherCompensationInfo')));
  }
  row.append(name, el('div', 'paramvalue'));
  if (editable) row.append(p.action ? deviceEditButton(p) : parameterEditor(p));
  return row;
}

function setEditorState(editor, p, current) {
  if (!editor) return;
  editor.disabled = sending || (!p.action && !calendarPoint(p) && current?.v == null);
  if (editor.disabled && !sending) editor.title = t('readValueFirst');
  else editor.title = editor.classList.contains('icon-edit') ? t('editSchedule') : '';
}

function showParameterValue(row, p, current) {
  const value = row.querySelector('.paramvalue');
  if (calendarPoint(p) && Array.isArray(current?.v)) {
    const rows = calendarRows(p.kind, current.v);
    const entries = rows.slice(0, 2).map((row, i) => {
      const comment = current.comments?.[i];
      return calendarEntryDate(row) + (comment ? ' · ' + comment : '');
    });
    if (rows.length > entries.length) entries.push('+' + (rows.length - entries.length));
    value.textContent = entries.join('  /  ') || t('calendarNoEntries');
  } else value.textContent = display(p, current?.v);
  value.title = ageTag(current);
  const time = row.querySelector('.parameter-read-time');
  time.hidden = current?.v == null || !Number.isFinite(current.ts);
  if (!time.hidden) {
    const readAt = new Date(current.ts * 1000);
    const iso = readAt.toISOString();
    if (time.dateTime !== iso) {
      time.dateTime = iso;
      time.textContent = dateTime(current.ts);
      time.title = t('parameterLastRead') + ' · ' + readAt.toLocaleString(language === 'de' ? 'de-DE' : 'en-GB');
    }
  } else if (time.hasAttribute('datetime')) {
    time.removeAttribute('datetime');
    time.textContent = '';
    time.title = '';
  }
  setEditorState(row.querySelector('input, select, button'), p, current);
}

function buildParameterGroups(points, onlyWritable) {
  const groups = new Map(), blocks = new Map(), assigned = new Set();
  const visible = p => p && (!onlyWritable || p.write || p.action);
  for (const [section, definitions] of Object.entries(parameterBlockMembers)) {
    const items = [];
    for (const [id, memberIds] of Object.entries(definitions)) {
      const entries = [id, ...memberIds].map(key => points.get(key)).filter(visible);
      if (!entries.length) continue;
      const anchor = points.get(id);
      const title = parameterBlockTitles[id]?.[language === 'en' ? 1 : 0] || label(anchor);
      items.push({id, title, entries, switchId: anchor?.id});
      entries.forEach(p => assigned.add(p.id));
    }
    if (items.length) blocks.set(section, items);
  }
  for (const p of points.values()) {
    if (!visible(p) || assigned.has(p.id)) continue;
    if (!groups.has(p.group)) groups.set(p.group, []);
    groups.get(p.group).push(p);
  }
  for (const [group, order] of Object.entries(parameterPreferredOrder)) {
    const entries = groups.get(group);
    if (!entries) continue;
    const ranked = new Map(order.map((id, index) => [id, index]));
    entries.sort((a, b) => (ranked.get(a.id) ?? order.length) - (ranked.get(b.id) ?? order.length));
  }
  return {groups, blocks};
}

function parameterBlock(block) {
  const section = el('details', 'paramgroup parameter-block');
  section.dataset.group = block.id;
  section.open = parameterGroupOpen.get(block.id) ?? true;
  section.ontoggle = () => {
    if (section.isConnected) parameterGroupOpen.set(block.id, section.open);
  };
  section.append(el('summary', '', block.title));
  const grid = el('div', 'paramgrid');
  for (const p of block.entries) {
    const name = p.id === block.switchId ? p.id.split('.').pop().toUpperCase() : label(p);
    grid.append(parameterRow(p, Boolean(p.write || p.action), name));
  }
  section.append(grid);
  return section;
}

function parameterSection(node, groups, blocks, onlyWritable, root = false) {
  const entries = (node.groups || [node.id]).flatMap(group => groups.get(group) || []);
  const bundles = blocks.get(node.id) || [];
  const children = (node.children || []).map(child => parameterSection(child, groups, blocks, onlyWritable)).filter(Boolean);
  if (onlyWritable && !entries.length && !bundles.length && !children.length) return null;
  const section = el('details', root ? 'paramgroup root-group' : 'paramgroup');
  section.dataset.group = node.id;
  section.open = parameterGroupOpen.get(node.id) ?? ['configuration','parameters','programs','across'].includes(node.id);
  section.ontoggle = () => {
    if (section.isConnected) parameterGroupOpen.set(node.id, section.open);
  };
  section.append(el('summary', '', groupName(node.title || node.id)));
  if (node.note) section.append(el('p', 'parameter-note', t(node.note)));
  if (bundles.length) {
    const container = el('div', 'parameter-blocks');
    container.classList.toggle('few-blocks', bundles.length <= 2);
    container.append(...bundles.map(parameterBlock));
    section.append(container);
  }
  if (entries.length) {
    const grid = el('div', 'paramgrid');
    grid.append(...entries.map(p => parameterRow(p, Boolean(p.write || p.action))));
    section.append(grid);
  } else if (!bundles.length && !children.length && !node.note) {
    section.append(el('p', 'parameter-note', t('noData')));
  }
  if (children.length) {
    const branches = el('div', 'parameter-branches');
    branches.append(...children);
    section.append(branches);
  }
  return section;
}

// Use a valid selected target immediately; readings remain the write baseline.
function functionBlockValue(id, values) {
  const draft = drafts.get(id);
  if (draft && !draft.invalid && ['0', '1'].includes(draft.text)) return Number(draft.text);
  return values[id]?.v;
}

// A disabled function hides its members. F12 chooses between two types of regulation.
// Keep unknown switches visible (e.g. unavailable CO6 switches in the 2.14 catalog).
function inactiveBlockParameters(values) {
  const hidden = new Set();
  for (const definitions of Object.values(parameterBlockMembers)) {
    for (const [id, members] of Object.entries(definitions)) {
      if (!id.startsWith('co')) continue;
      if (id === 'co5.f05-f06') {
        if (functionBlockValue('co5.f05', values) === 0 && functionBlockValue('co5.f06', values) === 0) {
          hidden.add('outdoor.adjustment-delay');
        }
        continue;
      }
      const enabled = functionBlockValue(id, values);
      if (id === 'co1.f12' || id === 'co4.f12') {
        if (enabled === 0 || enabled === 1) {
          const group = id === 'co1.f12' ? 'rk1' : 'dhw';
          const inactive = enabled === 1 ? ['hysteresis', 'min-on', 'min-off'] : ['kp', 'tn', 'tv', 'ty'];
          inactive.forEach(key => hidden.add(`${group}.controller.${key}`));
        }
      } else if (enabled === 0) {
        members.forEach(member => hidden.add(member));
      }
    }
  }
  return hidden;
}

// See SAMSON EB 5573-1, sections 16.2.1–16.2.2, 16.4.4 and 16.4.11.
function heatingParameterVisible(id, values) {
  const outdoor = functionBlockValue('co1.f02', values);
  const returnSensor = functionBlockValue('co1.f03', values);
  const fourPoint = functionBlockValue('co1.f11', values);
  const fixed = outdoor === 0;
  const useFourPoint = outdoor === 1 && fourPoint === 1;
  const cooling = functionBlockValue('co1.f04', values) === 1;
  if (id.startsWith('rk1.fixed.')) return outdoor !== 1;
  if (id.startsWith('rk1.four-point.')) {
    if (fixed || fourPoint === 0) return false;
    return !id.startsWith('rk1.four-point.return.') || (returnSensor !== 0 && !cooling);
  }
  if (id.startsWith('rk1.curve.')) return !fixed && !useFourPoint;
  if (['rk1.return.slope', 'rk1.return.level', 'rk1.return.base'].includes(id)) {
    return returnSensor !== 0 && !fixed && !useFourPoint;
  }
  if (id === 'rk1.return.maximum') return returnSensor !== 0 && (!useFourPoint || cooling);
  if (id.startsWith('rk1.outdoor.')) return !fixed;
  if (id.startsWith('rk1.room.')) {
    return !fixed && (!useFourPoint || functionBlockValue('co1.f07', values) !== 0 || functionBlockValue('co1.f09', values) !== 0);
  }
  if (id === 'rk1.binary.request') return functionBlockValue('co1.f17', values) !== 0;
  return true;
}

function renderParams() {
  if (!state) return;
  // PA9 P01/P02 are expert parameters; CO1 F15 is hidden in the 5573-1 modules.
  const hidden = new Set(['monitoring.deviation', 'monitoring.window']);
  if (state.controller.model === '5573-1') hidden.add('co1.f15');
  // Plant 2.1 has no separate primary heat exchanger control circuit.
  if (state.controller.system === '2.1') hidden.add('rk1.primary.boost');
  const values = state.parameterValues || {};
  const inactive = inactiveBlockParameters(values);
  const points = new Map((state.parameterPoints || [])
    .filter(p => !hidden.has(p.id) && (drafts.has(p.id) ||
      (!inactive.has(p.id) && (p.group !== 'rk1' || heatingParameterVisible(p.id, values)))))
    .map(p => [p.id, p]));
  const onlyWritable = byId('onlyWritable').checked;
  const signature = JSON.stringify([language, profileKey, onlyWritable, [...points.keys()]]);
  const status = byId('parameterStatus');
  const active = state.jobs.find(j => j.type === 'parameters-read' && activeJob(j));
  const loaded = Object.keys(values).some(id => !point(id));
  byId('readParameters').disabled = !points.size || parameterReadBusy || Boolean(active);
  status.textContent = active ? `${t('readingParameters')} · ${active.done} / ${active.total}` :
    loaded ? '' : t('readParametersFirst');
  status.hidden = !status.textContent;
  if (signature !== paramKey) {
    for (const group of all('#params details[data-group]')) {
      parameterGroupOpen.set(group.dataset.group, group.open);
    }
    const layoutPoints = new Map(points);
    if (![...points.values()].some(p => p.group === 'sensors')) {
      for (const p of state.points.filter(p => !p.write)) {
        if (!layoutPoints.has(p.id)) layoutPoints.set(p.id, {...p, group: 'sensors'});
      }
    }
    const {groups, blocks} = buildParameterGroups(layoutPoints, onlyWritable);
    const sections = parameterTree.map(node => parameterSection(node, groups, blocks, onlyWritable, true)).filter(Boolean);
    if (points.size && !sections.length) sections.push(el('p', 'muted', t('noWritable')));
    byId('params').replaceChildren(...sections);
    paramKey = signature;
  }
  for (const row of all('#params .paramrow')) {
    const id = row.dataset.id;
    showParameterValue(row, points.get(id) || point(id), values[id] ?? state.values[id]);
  }
  updateCount();
}

function changes() {
  const result = [];
  for (const [id, draft] of drafts) {
    const p = parameterPoint(id);
    if (!p?.write) continue;
    if (complexPoint(p)) {
      result.push({id, old:draft.old, value:draft.value});
      continue;
    }
    const value = valueFromInput(p, draft.text || '');
    if (draft.invalid || !draft.text || !Number.isFinite(value) || !Number.isFinite(draft.old)) throw Error(
      label(p) + ' · ' + t('fieldError'));
    if (value !== draft.old) result.push({
      id,
      old: draft.old,
      value
    });
  }
  return result;
}

function updateCount() {
  const count = drafts.size;
  byId('changeCount').textContent = count + ' ' + t('changes');
  byId('review').disabled = !count || sending;
  all('.device-review').forEach(button => {
    button.hidden = !count;
    button.disabled = !count || sending;
  });
}

function cancelReview() {
  reviewChanges = [];
  writeToken = '';
  byId('reviewPanel').hidden = true;
}

function beginReview() {
  try {
    const items = changes();
    if (!items.length) {
      notice('0 ' + t('changes'));
      return;
    }
    reviewChanges = items;
    writeToken = requestId();
    renderReview();
    byId('reviewPanel').scrollIntoView({
      block: 'center'
    });
  } catch (e) {
    notice(e.message, true);
  }
}

function renderReview() {
  byId('reviewPanel').hidden = false;
  byId('reviewRows').replaceChildren(...reviewChanges.map(item => {
    const p = parameterPoint(item.id),
      row = el('div', 'diffrow');
    const name = p.kind === 'schedule' ? `${groupName(programNames[p.group])} · ${label(p)}` : label(p);
    row.append(el('strong', '', name), el('span', '', t('old') + ' · ' + display(p, item.old)), el(
      'span', '', t('target') + ' · ' + display(p, item.value)));
    return row;
  }));
}
async function sendWrite() {
  if (sending || !reviewChanges.length) return;
  sending = true;
  byId('send').disabled = true;
  byId('cancel').disabled = true;
  renderDeviceValues();
  if (page === 'parameters') renderParams();
  try {
    await api('/api/write', {
      changes: reviewChanges,
      requestId: writeToken,
      expectedProfile: configTarget()
    });
    drafts.clear();
    cancelReview();
    paramKey = '';
    notice(t('submitted'));
    await refresh();
  } catch (e) {
    notice(e.message, true);
  } finally {
    sending = false;
    byId('send').disabled = false;
    byId('cancel').disabled = false;
    if (state) {
      renderDeviceValues();
      if (page === 'parameters') renderParams();
    }
  }
}
async function readAll() {
  if (readBusy) return;
  readBusy = true;
  all('.read').forEach(b => b.disabled = true);
  try {
    await api('/api/read', {});
    notice(t('submitted'));
    await refresh();
    lastHistory = 0;
  } catch (e) {
    notice(e.message, true);
  } finally {
    readBusy = false;
    all('.read').forEach(b => b.disabled = false);
  }
}
async function readParameters() {
  if (!state?.parameterPoints?.length || parameterReadBusy) return;
  parameterReadBusy = true;
  renderParams();
  try {
    await api('/api/parameters/read', {expectedProfile: configTarget()});
    notice(t('submitted'));
    await refresh();
  } catch (error) {
    notice(error.message, true);
  } finally {
    parameterReadBusy = false;
    if (page === 'parameters') renderParams();
  }
}

const activeJob = job => ['queued', 'running'].includes(job.status);
let jobKey = '', clearingJobs = false;

function renderJobDetails(job, hasBackup) {
  const body = el('div', 'jobdetails');
  body.append(el('p', '', job.id));
  const metrics = job.metrics || {};
  body.append(el('p', '', ['requests', 'retries', 'timeouts', 'reconnects', 'duration']
    .filter(k => metrics[k] !== undefined)
    .map(k => t(k) + ' ' + fmt(metrics[k]) + (k === 'duration' ? ' s' : '')).join(' · ')));
  if (job.error) body.append(el('p', 'stale', deviceError(job.error)));
  if (hasBackup) {
    const backup = el('a', '', t('configBeforeBackup'));
    backup.href = '/api/config/files/' + encodeURIComponent(job.beforeBackupId);
    backup.download = '';
    body.append(backup);
  }
  for (const entry of job.log || []) {
    const address = entry.address === undefined ? entry.point : entry.address + ' × ' + entry.count;
    body.append(el('p', 'stale', [dateTime(entry.ts), entry.phase, entry.kind, address, deviceError(entry.error)].filter(Boolean).join(' · ')));
  }
  if (job.results?.length) {
    const list = el('ul');
    for (const result of job.results) {
      const p = result[language] ? result : parameterPoint(result.id) || point(result.id);
      const info = [p ? label(p) : result.id, t(result.state)];
      for (const [field, key] of [['old', 'old'], ['target', 'target'], ['value', 'actual']]) {
        if (result[field] !== undefined) info.push(t(key) + ' ' + display(p, result[field]));
      }
      if (result.error) info.push(deviceError(result.error));
      list.append(el('li', '', info.join(' · ')));
    }
    body.append(list);
  }
  return body;
}

function renderJobs() {
  byId('clearJobs').disabled = clearingJobs || !state.jobs.some(job => !activeJob(job));
  const backupIds = new Set(state.configBackups.map(item => item.id));
  const next = JSON.stringify([language, state.jobs, state.jobs.map(job => backupIds.has(job.beforeBackupId))]);
  if (next === jobKey) return;
  jobKey = next;
  const container = byId('jobs'),
    open = new Set([...container.querySelectorAll('details[open]')].map(e => e.dataset.id)),
    scroll = container.scrollTop;
  const jobs = state.jobs || [];
  const items = jobs.map(job => {
    const d = el('details');
    d.dataset.id = job.id;
    d.open = open.has(job.id);
    const s = el('summary'),
      r = el('span', 'jobrow');
    const typeLabel = {read: 'readJob', write: 'writeJob', poll: 'pollJob'}[job.type] || job.type;
    r.append(el('strong', '', t(typeLabel)), el('span', 'status ' + (['partial', 'error'].includes(job.status) ? 'bad' : ''), t(
      job.status)), el('span', 'sub', job.done + ' / ' + job.total), el('span', 'sub', dateTime(job
      .started || job.ended)));
    s.append(r);
    if (job.error?.startsWith('PROFILE_MISMATCH')) {
      r.append(el('strong', 'stale', t('PROFILE_MISMATCH')));
    }
    d.append(s);
    const showDetails = () => {
      if (d.open && d.children.length === 1) d.append(renderJobDetails(job, backupIds.has(job.beforeBackupId)));
    };
    showDetails();
    d.ontoggle = showDetails;
    return d;
  });
  const focused = document.activeElement?.closest?.('#jobs details')?.dataset.id;
  container.replaceChildren(...(items.length ? items : [el('p', 'muted', t('noJobs'))]));
  container.scrollTop = scroll;
  if (focused) items.find(e => e.dataset.id === focused)?.querySelector('summary')?.focus({
    preventScroll: true
  });
}

function clearSnapshotComparison() {
  compareData = null;
  byId('compareResults').replaceChildren();
}

function updateSnapshotCompareButton() {
  const first = byId('setA').value, second = byId('setB').value;
  byId('runSnapshotCompare').disabled = !first || !second || first === second;
}

function renderSnapshots() {
  const sets = state.snapshots || [];
  byId('snapshotForm').querySelector('button').disabled = !state.connected || !state.lastSuccess;
  const enough = sets.length >= 2;
  byId('snapEmpty').hidden = enough;
  const key = JSON.stringify([language, sets]);
  if (snapKey === key) return;
  snapKey = key;
  if (compareData?.some(saved => !sets.some(item => item.id === saved.id))) {
    clearSnapshotComparison();
  }
  const indices = enough ? [1, 0] : [0, -1];
  for (const [id, index] of [['setA', indices[0]], ['setB', indices[1]]]) {
    const select = byId(id), was = select.value;
    const prompt = el('option', '', t('snapshotSelect'));
    prompt.value = '';
    prompt.disabled = true;
    select.replaceChildren(prompt, ...sets.map(item => {
      const option = el('option', '', snapshotCaption(item));
      option.value = item.id;
      return option;
    }));
    select.value = enough && sets.some(item => item.id === was) ? was : (sets[index]?.id || '');
    select.disabled = !enough;
  }
  if (enough && byId('setA').value === byId('setB').value) {
    byId('setA').value = sets[1].id;
    byId('setB').value = sets[0].id;
    clearSnapshotComparison();
  }
  updateSnapshotCompareButton();
  const list = byId('savedSnapshots');
  list.hidden = !sets.length;
  list.replaceChildren(...sets.map(saved => {
    const row = el('li', 'snapshot-list-entry');
    const info = el('div', 'snapshot-info');
    info.append(el('strong', '', saved.name), el('small', 'muted', dateTime(saved.ts)));
    const remove = el('button', 'danger-outline', t('deleteSnapshot'));
    remove.type = 'button';
    remove.setAttribute('aria-label', t('deleteSnapshot') + ' · ' + saved.name);
    remove.onclick = () => openDeleteSnapshot(saved);
    row.append(info, remove);
    return row;
  }));
}

function snapshotCaption(item) {
  return item.name + ' · ' + dateTime(item.ts);
}

const deleteSnapshotDialog = byId('deleteSnapshotDialog');
let snapshotDeletion;

function openDeleteSnapshot(saved) {
  snapshotDeletion = {id: saved.id, profile: profileKey, expectedProfile: configTarget()};
  byId('deleteSnapshotTarget').textContent = snapshotCaption(saved);
  dialogError('deleteSnapshotError');
  deleteSnapshotDialog.showModal();
}

byId('cancelDeleteSnapshot').onclick = () => deleteSnapshotDialog.close();
deleteSnapshotDialog.oncancel = event => {
  if (byId('confirmDeleteSnapshot').disabled) event.preventDefault();
};
byId('confirmDeleteSnapshot').onclick = async () => {
  const target = snapshotDeletion;
  const confirm = byId('confirmDeleteSnapshot'), cancel = byId('cancelDeleteSnapshot');
  confirm.disabled = cancel.disabled = true;
  dialogError('deleteSnapshotError');
  try {
    await api('/api/snapshots/delete', {id: target.id, expectedProfile: target.expectedProfile, confirmed: true});
    deleteSnapshotDialog.close();
    if (target.profile === profileKey) {
      state.snapshots = state.snapshots.filter(item => item.id !== target.id);
      renderSnapshots();
      byId('snapshotName').focus({preventScroll: true});
      notice(t('snapshotDeleted'));
      await refresh();
    }
  } catch (error) {
    dialogError('deleteSnapshotError', error.message);
  } finally {
    confirm.disabled = cancel.disabled = false;
  }
};

async function saveSnapshot(e) {
  e.preventDefault();
  const name = byId('snapshotName').value.trim();
  if (!name) return;
  try {
    await api('/api/snapshots', {
      name
    });
    byId('snapshotName').value = '';
    notice(t('saved'));
    await refresh();
  } catch (err) {
    notice(err.message, true);
  }
}
async function compareSnapshots(e) {
  e.preventDefault();
  const a = byId('setA').value,
    b = byId('setB').value,
    context = profileKey;
  if (a === b) {
    notice(t('distinct'), true);
    return;
  }
  try {
    const data = await Promise.all([a, b].map(id => api('/api/snapshots/' + encodeURIComponent(id))));
    if (context === profileKey && a === byId('setA').value && b === byId('setB').value) {
      compareData = data;
      renderComparison();
    }
  } catch (err) {
    notice(err.message, true);
  }
}

function renderComparison() {
  const [a, b] = compareData;
  const values = [a.values, b.values];
  const ids = new Set([...Object.keys(a.values), ...Object.keys(b.values)]);
  const rows = [];
  for (const id of ids) {
    const [prior, next] = values.map(v => v[id]);
    if (prior === next) continue;
    const p = point(id),
      row = el('div', 'diffrow');
    row.append(el('strong', '', p ? label(p) : id), ...[prior, next].map(v => el('span', '', v === undefined ?
      t('missing') : display(p, v))));
    rows.push(row);
  }
  if (rows.length) {
    const header = el('div', 'diffrow');
    header.append(el('strong', '', t('snapshotReading')));
    for (const [key, record] of [['setA', a], ['setB', b]]) {
      const heading = el('div', 'snapshot-info');
      heading.append(el('strong', '', t(key)), el('small', 'muted', snapshotCaption(record)));
      header.append(heading);
    }
    rows.unshift(header);
  }
  byId('compareResults').replaceChildren(...(rows.length ? rows : [el('p', 'muted', t('same'))]));
}
// A tab remembers the current job ID; the service owns the file and executes each device operation.
let configJob = null, configCatalogKey = '', configViewKey = '';
function configTarget() {
  const {host, port, unit, controller} = state.profile;
  return {mode: state.mode, host, port, unit, controller};
}
const configFileDialog = byId('configFileDialog');
let configFileAction;

function appendConfigFileActions(actions, file) {
  const comment = el('button', '', t(file.comment ? 'configEditComment' : 'configAddComment'));
  const remove = el('button', 'danger-outline', t('configDeleteFile'));
  for (const button of [comment, remove]) {
    button.type = 'button';
    button.setAttribute('aria-label', button.textContent + ' · ' + file.label);
  }
  comment.onclick = () => openConfigFileAction(file, 'comment');
  remove.onclick = () => openConfigFileAction(file, 'delete');
  actions.append(comment, remove);
}

function openConfigFileAction(file, action) {
  const deleting = action === 'delete';
  const comment = byId('configComment'), submit = byId('confirmConfigFileAction');
  configFileAction = {file, action, expectedProfile: configTarget()};
  byId('configFileActionTitle').textContent = t(deleting ? 'configDeleteFileTitle' : 'configComment');
  byId('configFileActionTarget').textContent = file.label;
  byId('configCommentField').hidden = deleting;
  comment.value = deleting ? '' : file.comment;
  submit.textContent = t(deleting ? 'configDeleteFile' : 'save');
  submit.className = deleting ? 'danger' : 'primary';
  const cancel = byId('cancelConfigFileAction');
  submit.disabled = cancel.disabled = false;
  dialogError('configFileActionError');
  configFileDialog.showModal();
  (deleting ? cancel : comment).focus();
}

byId('cancelConfigFileAction').onclick = () => configFileDialog.close();
configFileDialog.oncancel = event => {
  if (byId('confirmConfigFileAction').disabled) event.preventDefault();
};
byId('configFileActionForm').onsubmit = async event => {
  event.preventDefault();
  const context = configFileAction;
  const submit = byId('confirmConfigFileAction'), cancel = byId('cancelConfigFileAction');
  if (submit.disabled) return;
  const {file, action, expectedProfile} = context;
  const current = () => configFileDialog.open && configFileAction === context;
  const payload = {id: file.id, kind: file.kind, site: file.site, expectedProfile};
  if (action === 'comment') payload.comment = byId('configComment').value;
  else payload.confirmed = true;
  submit.disabled = cancel.disabled = true;
  dialogError('configFileActionError');
  try {
    await api('/api/config/files/' + action, payload);
    if (!current()) return;
    configFileDialog.close();
    notice(t(action === 'comment' ? 'configCommentSaved' : 'configFileDeleted'));
    await file.reload();
  } catch (error) {
    if (current()) {
      dialogError('configFileActionError', error.status === 404 ? t('configFileUnavailable') : error.message);
    }
  } finally {
    if (configFileAction === context) submit.disabled = cancel.disabled = false;
  }
};

function targetName() {
  const {model, firmware} = state.controller;
  const {host, port, unit} = state.profile;
  const destination = state.mode === 'demo' ? t('demo') : `${modeName(state.mode)} · ${host}:${port} · ${t('unitId')} ${unit}`;
  return `${model} FW ${firmware} · ${destination}`;
}
function rememberConfigJob() {
  const key = 'trovis-config-job/' + profileKey;
  try {
    if (configJob?.id) sessionStorage.setItem(key, JSON.stringify({
      id: configJob.id, type: configJob.type, file: configJob.file, requestId: configJob.requestId
    }));
    else sessionStorage.removeItem(key);
  } catch {}
}
function loadConfigSession() {
  configJob = null;
  try {
    const stored = JSON.parse(sessionStorage.getItem('trovis-config-job/' + profileKey));
    if (stored?.id && ['config-backup','config-preview','config-restore'].includes(stored.type)) {
      configJob = {...stored, status:'queued'};
    }
  } catch {}
  configCatalogKey = ''; configViewKey = '';
  byId('configFile').value = '';
  byId('skipBlocked').checked = false;
}
function configPending() {
  return configJob && ['submitting','queued','running'].includes(configJob.status);
}
function updateConfigFiles() {
  renderConfig();
  const op = configJob;
  if (!op?.id || !configPending() || op.polling) return;
  op.polling = true;
  (async () => {
    try {
      const current = await api('/api/jobs/' + encodeURIComponent(op.id));
      if (configJob !== op) return;
      if (op.type === 'config-preview' && current.status === 'done') {
        const preview = await api('/api/config/previews/' + encodeURIComponent(op.id));
        if (configJob !== op) return;
        op.preview = preview;
      }
      Object.assign(op, {status: current.status, done: current.done, total: current.total, error: current.error || '',
        phase:current.phase,captureDone:current.captureDone,captureTotal:current.captureTotal});
      if (current.status === 'done' && current.dashboardRestored) await refresh();
    } catch (error) {
      if (configJob !== op) return;
      op.error = error.message;
      // When a restarted service has discarded a preview, allow a new comparison.
      if (error.status >= 400 && error.status < 500) op.status = 'error';
    } finally {
      op.polling = false;
      if (configJob === op) renderConfig();
    }
  })();
}
async function submitConfig(type, endpoint, payload, fileName) {
  const previous = configJob;
  const op = {type, file:fileName || '', status:'submitting'};
  configJob = op;
  byId('skipBlocked').checked = false;
  renderConfig();
  try {
    const job = await api(endpoint, payload);
    if (configJob !== op) return;
    op.id = job.id; op.status = 'queued';
    rememberConfigJob();
    updateConfigFiles();
    await refresh();
  } catch (error) {
    if (configJob !== op) return;
    if (type === 'config-restore' && previous?.preview && (!error.status || error.status >= 500)) {
      // Reusing the same request ID makes a retry safe if the response was lost.
      configJob = previous;
      previous.error = error.message;
      renderConfig();
      return;
    }
    op.status = 'error'; op.error = error.message;
    renderConfig();
  }
}
function renderConfigFacts(id, entries) {
  const rows = entries.filter(([, value]) => value != null && value !== '').map(([key, value]) => {
    const row = el('div');
    row.append(el('dt', '', t(key)), el('dd', '', value));
    return row;
  });
  byId(id).replaceChildren(...rows);
}

function configDashboardSummary(dashboard) {
  return [
    fmt(dashboard.readings) + ' ' + t('deviceValues'),
    fmt(dashboard.topReadings) + ' ' + t('topReadings'),
    fmt(dashboard.styles) + ' ' + t('curveStyles'),
    t(dashboard.changed ? 'configDashboardChanged' : 'configUnchanged')
  ].join(' · ');
}

function renderConfig() {
  if (!state) return;
  const op = configJob, pending = Boolean(configPending());
  const scope = state.configCoverage;
  byId('configScope').textContent = [
    scope?.[language],
    scope?.count === undefined ? '' : t('configProfileFields') + ' · ' + fmt(scope.count),
    t('configDestination') + ' · ' + targetName(),
    t('configDashboardScope')
  ].filter(Boolean).join('  /  ');
  byId('backupConfig').disabled = pending;
  byId('configFile').disabled = pending;
  byId('previewConfig').disabled = pending || !byId('configFile').files.length;
  const capture = pending && op?.phase && op.phase !== 'configWriting';
  const showProgress = Number.isInteger(op?.total) && (op.total > 0 || op.type !== 'config-restore');
  const status = !op ? '' : [t(op.type), op.file, op.status === 'submitting' ? t('configWait') : t(op.status),
    pending && op.phase && t(op.phase),
    capture ? op.captureDone + ' / ' + op.captureTotal : showProgress ? op.done + ' / ' + op.total : '',
    op.error && deviceError(op.error)].filter(Boolean).join(' · ');
  for (const [id, backup] of [['backupStatus', true], ['configStatus', false]]) {
    const box = byId(id), line = (op?.type === 'config-backup') === backup ? status : '';
    if (box.textContent !== line) box.textContent = line;
    box.classList.toggle('bad', Boolean(line && (op?.error || ['partial','error'].includes(op?.status))));
  }
  const files = state.configBackups || [], catalog = JSON.stringify([language, files]);
  if (configCatalogKey !== catalog) {
    configCatalogKey = catalog;
    const rows = files.map(item => {
      const row = el('div', 'backup-row'), meta = el('div','backup-meta');
      const stamp = dateTime(item.ts);
      meta.append(el('strong','',stamp), el('span','pill',modeName(item.mode)));
      if (!item.complete) meta.append(el('strong','config-omitted',t('configFilePartial')));
      meta.append(el('span','muted',t('configStored') + ' ' + fmt(item.count) + ' · ' + t('configMissing') + ' ' + fmt(item.missingCount)));
      const download = el('a','',t('configDownload'));
      download.href = '/api/config/files/' + encodeURIComponent(item.id);
      download.download = '';
      const actions = el('div', 'backup-actions');
      actions.append(download);
      appendConfigFileActions(actions, {...item, label: stamp, kind: 'backup', reload: refresh});
      row.append(meta, actions);
      if (item.comment) row.append(el('p', 'muted config-file-comment', item.comment));
      if (item.missingCount > 0) row.append(missingDetails(item));
      return row;
    });
    byId('backupFiles').replaceChildren(...(rows.length ? rows : [el('p','muted',t('configBackupEmpty'))]));
  }
  const preview = op?.preview, panel = byId('configPreview');
  panel.hidden = !preview;
  if (!preview) {
    panel.open = false;
    configViewKey = '';
    return;
  }
  if (!configViewKey) panel.open = true;
  const changes = preview.changes || [], blocked = preview.blocked || [];
  const key = JSON.stringify([language, op.id]);
  if (configViewKey !== key) {
    configViewKey = key;
    const source = modeName(preview.sourceMode);
    const {model, firmware, system} = state.controller;
    const {host, port, unit} = state.profile;
    const target = state.mode === 'demo'
      ? [['mode', t('demo')]]
      : [['connection', modeName(state.mode)], ['configEndpoint', host + ':' + port], ['unitId', fmt(unit)]];
    renderConfigFacts('configSource', [
      ['configFileName', op.file],
      ['configFileSource', source],
      ['configDestination', model],
      ['configFirmware', firmware],
      ['systemLabel', system],
      ...target
    ]);
    const schedules = preview.schedules || [];
    const summarized = new Set(schedules.map(item => item.id));
    const displayChanges = [...schedules, ...changes.filter(item => !summarized.has(item.writeGroup))];
    const coverage = language === 'en' ? (preview.coverageEn || preview.coverage) : preview.coverage;
    renderConfigFacts('configSummary', [
      ['configChanges', fmt(displayChanges.length)],
      ['configUnchanged', fmt(preview.unchanged)],
      ['configBlocked', fmt(blocked.length)],
      ['configNativeOmitted', preview.nativeOmitted > 0 ? fmt(preview.nativeOmitted) : ''],
      ['configCoverageLabel', coverage],
      ['configDashboard', preview.dashboard ? configDashboardSummary(preview.dashboard) : ''],
      ['configRestoreStatus', preview.canRestore === false && (changes.length || blocked.length) ? t('configNoApply') : '']
    ]);
    const content = [];
    if (displayChanges.length) content.push(configTable(displayChanges,false));
    if (blocked.length) {
      const detail = el('details');detail.open = true;
      detail.append(el('summary','config-omitted',t('configBlocked')+' · '+blocked.length),configTable(blocked,true));
      content.push(detail);
    }
    byId('configDifferences').replaceChildren(...content);
  }
  const omissions = blocked.length > 0 || preview.nativeOmitted > 0;
  const partialChoice = omissions && changes.length > 0 && preview.canRestore !== false;
  const overviewOnly = !changes.length && preview.dashboard?.changed;
  byId('skipBlockedLabel').hidden = !partialChoice;
  const apply = byId('applyConfig');
  apply.textContent = t(overviewOnly ? 'configApplyDashboard' : 'configApply');
  apply.disabled = pending || (!changes.length && !overviewOnly) || preview.canRestore === false ||
    (partialChoice && !byId('skipBlocked').checked);
}
function missingDetails(item) {
  const details = el('details','missing-details'), info = el('div','muted');
  details.append(el('summary','',t('configMissingWhy')),info);
  let fetched = false;
  details.ontoggle = async () => {
    if (!details.open || fetched) return;
    fetched = true;
    info.textContent = t('configLoading');
    try {
      const doc = await api('/api/config/files/' + encodeURIComponent(item.id));
      const reasons = Object.entries(doc.missing || {}).map(([id, reason])=>el('li','', (doc.missingFields?.[id]?.[language] || point(id)?.[language] || id) + ' · ' + deviceError(String(reason))));
      const ul=el('ul');ul.append(...reasons);info.replaceChildren(ul);
    } catch (error) {
      info.textContent=error.message;fetched=false;
    }
  };
  return details;
}
function configTable(items, blocked) {
  const wrapper = el('div','config-table-wrap'), table = el('table','config-table'), head = table.createTHead().insertRow();
  const columns = ['name','configDeviceValue','configFileValue'];
  if (blocked) columns.push('configReason');
  for (const key of columns) {
    const th = el('th','',t(key));th.scope = 'col';head.append(th);
  }
  const body = table.createTBody();
  for (const item of items) {
    const row = body.insertRow(), name = el('th','',label(item));name.scope='row';row.append(name);
    for (const v of [item.old,item.value]) {
      const hhmm = minute => String(Math.floor(minute/60)).padStart(2,'0') + ':' + String(minute%60).padStart(2,'0');
      const text = Array.isArray(v)
        ? v.map(([start,end])=>hhmm(start)+'–'+hhmm(end)).join(', ') || '—'
        : v == null ? t('missing') : item.format ? display(item, v) :
          (typeof v === 'number' ? fmt(v) : String(v)) + (item.unit ? ' '+item.unit : '');
      row.append(el('td','',text));
    }
    if (blocked) row.append(el('td','config-omitted',deviceError(item.reason || 'UNAVAILABLE')));
  }
  wrapper.append(table);return wrapper;
}
byId('backupConfig').onclick = async () => {
  if (!state || configPending()) return;
  const profile = profileKey;
  await curveSave;
  if (profile === profileKey && !configPending()) {
    submitConfig('config-backup', '/api/config/backup', {expectedProfile: configTarget()});
  }
};
byId('configFile').onchange = () => {
  configJob = null;rememberConfigJob();byId('skipBlocked').checked = false;
  renderConfig();
};
byId('configFileForm').onsubmit = async event => {
  event.preventDefault();
  const file = byId('configFile').files[0];
  if (!file || !state || configPending()) return;
  const capturedProfile = profileKey, expectedProfile = configTarget();
  const loading = {type:'config-preview',file:file.name,status:'submitting'};
  configJob = loading;renderConfig();
  let contents;
  try {contents = JSON.parse((await file.text()).replace(/^\uFEFF/,''));}
  catch {if (configJob===loading) {loading.status='error';loading.error='configInvalidJson';renderConfig();}return;}
  if (capturedProfile === profileKey && configJob===loading) {
    await submitConfig('config-preview','/api/config/preview',{file:contents,expectedProfile},file.name);
  }
};
window.addEventListener('trovis-native-preview', event => {
  const nativeId = event.detail?.nativeId;
  if (!state || typeof nativeId !== 'string' || !nativeId) return;
  if (configPending()) {notice(t('configOtherJob'), true);return;}
  location.hash = 'records';
  byId('configImportPanel').scrollIntoView({block:'start'});
  submitConfig('config-preview','/api/config/preview',{nativeId,expectedProfile:configTarget()},event.detail.name || 'TROVIS-VIEW');
});
byId('skipBlocked').onchange = renderConfig;
byId('applyConfig').onclick = async () => {
  const op=configJob;
  if (!op?.preview || byId('applyConfig').disabled) return;
  const {blocked, changes, dashboard, nativeOmitted, schedules} = op.preview;
  const skipBlocked = changes.length > 0 && (blocked.length > 0 || nativeOmitted > 0) && byId('skipBlocked').checked;
  const operations = changes.filter(item => !item.writeGroup).length + (schedules?.length || 0);
  let fields = t('configChanges') + ' ' + operations + ' · ' + t('configBlocked') + ' ' + blocked.length;
  if (nativeOmitted > 0) fields += ' · ' + t('configNativeOmitted') + ' ' + fmt(nativeOmitted);
  const message = [t(changes.length ? 'configConfirm' : 'configConfirmDashboard'), targetName()];
  if (changes.length) message.push(fields);
  if (dashboard?.changed) message.push(configDashboardSummary(dashboard));
  if (!window.confirm(message.join('\n'))) return;
  if (!op.requestId) {
    op.requestId=Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('');
    rememberConfigJob();
  }
  const payload={previewId:op.id,requestId:op.requestId,expectedProfile:configTarget()};
  if (skipBlocked) payload.skipBlocked=true;
  await submitConfig('config-restore','/api/config/restore',payload,op.file);
};
byId('language').onchange = e => {
  notice('');
  language = e.target.value;
  try {
    localStorage.setItem('trovis-language', language);
  } catch {}
  translate();
};
all('.read').forEach(b => b.onclick = readAll);
all('.device-review').forEach(b => b.onclick = beginReview);
byId('readParameters').onclick = readParameters;
all('[data-hours]').forEach(b => b.onclick = () => {
  hours = Number(b.dataset.hours);
  samples = [];
  historyExcluded = 0;
  historyError = t('loadHistory');
  drawChart();
  loadHistory();
});
byId('onlyWritable').onchange = renderParams;
byId('review').onclick = beginReview;
byId('cancel').onclick = cancelReview;
byId('send').onclick = sendWrite;
byId('snapshotForm').onsubmit = saveSnapshot;
byId('compareForm').onsubmit = compareSnapshots;
for (const id of ['setA', 'setB']) {
  byId(id).onchange = () => {
    clearSnapshotComparison();
    updateSnapshotCompareButton();
  };
}
for (const id of ['setA', 'setB']) byId(id).onchange = () => {
  compareData = null;
  byId('compareResults').replaceChildren();
};
byId('mode').onchange = () => {
  profileDirty = true;
  toggleConnectionFields();
};
byId('controller').onchange = () => {
  profileDirty = true;
  updateSimulatorLabel();
};
byId('profileForm').oninput = () => {
  profileDirty = true;
};
byId('profileForm').onsubmit = submitProfile;

function dialogError(id, message = '') {
  const box = byId(id);
  box.textContent = message;
  box.hidden = !message;
}

const devicePickerDialog = byId('devicePickerDialog');
let picker;
const topDeviceSelects = Array.from({length: 4}, (_, position) => {
  const field = el('label');
  const select = el('select');
  select.dataset.position = position;
  field.append(el('span', '', position + 1), select);
  byId('topDeviceOptions').append(field);
  select.onchange = () => {
    const other = picker.top.indexOf(select.value);
    if (other !== -1) picker.top[other] = picker.top[position];
    picker.top[position] = select.value;
    renderTopDeviceSelection();
  };
  return select;
});

function renderTopDeviceSelection() {
  const choices = picker.options.filter(p => picker.selected.has(p.id)).sort(compareDeviceOrder);
  picker.top = picker.top.filter(id => picker.selected.has(id));
  for (const p of choices) {
    if (picker.top.length === 4) break;
    if (!picker.top.includes(p.id)) picker.top.push(p.id);
  }
  for (const [position, select] of topDeviceSelects.entries()) {
    select.setAttribute('aria-label', t('topDevicePosition') + ' ' + (position + 1));
    select.replaceChildren(new Option('—', ''), ...choices.map(p => new Option(label(p), p.id)));
    select.options[0].disabled = true;
    select.value = picker.top[position] || '';
    select.disabled = position >= choices.length;
  }
}

function renderDevicePicker() {
  const filter = byId('deviceFilter').value.trim().toLocaleLowerCase(language);
  const items = picker.options.filter(p =>
    [label(p), readingRegister(p), p.reference, p.id].join(' ').toLocaleLowerCase(language).includes(filter));
  byId('devicePickerCount').textContent = picker.selected.size + ' ' + t('selectedReadings');
  renderTopDeviceSelection();
  byId('deviceOptions').replaceChildren(...(items.length ? items.map(p => {
    const row = el('label', 'device-option');
    const box = el('input');
    box.type = 'checkbox';
    box.value = p.id;
    box.checked = picker.selected.has(p.id);
    row.append(box, el('span', '', label(p)));
    const reference = readingRegister(p);
    if (reference) row.append(el('small', '', reference));
    return row;
  }) : [el('p', 'muted', t('noData'))]));
}

for (const button of all('.device-picker')) {
  button.onclick = async () => {
    const expected = configTarget();
    button.disabled = true;
    try {
      const current = await api('/api/state?deviceOptions=1');
      if (JSON.stringify(configTarget()) !== JSON.stringify(expected) ||
          Object.keys(expected).some(key => current.profile[key] !== expected[key])) {
        throw Error(t('PROFILE_CHANGED'));
      }
      picker = {
        expected,
        selected: new Set(current.devicePoints.map(p => p.id)),
        top: current.topDevicePoints.slice(),
        defaults: current.defaultDevicePoints,
        options: current.deviceOptions
      };
      byId('deviceFilter').value = '';
      dialogError('devicePickerError');
      renderDevicePicker();
      devicePickerDialog.showModal();
      byId('deviceFilter').focus();
    } catch (error) {
      notice(error.message, true);
    } finally {
      button.disabled = false;
    }
  };
}
byId('deviceFilter').oninput = renderDevicePicker;
byId('deviceOptions').onchange = event => {
  const option = event.target;
  if (option.checked) picker.selected.add(option.value);
  else picker.selected.delete(option.value);
  byId('devicePickerCount').textContent = picker.selected.size + ' ' + t('selectedReadings');
  renderTopDeviceSelection();
};
byId('defaultDeviceSelection').onclick = () => {
  picker.selected = new Set(picker.defaults);
  picker.top = [];
  renderDevicePicker();
};
byId('cancelDevicePicker').onclick = () => devicePickerDialog.close();
byId('devicePickerForm').onsubmit = async event => {
  event.preventDefault();
  const button = byId('saveDeviceSelection');
  button.disabled = true;
  dialogError('devicePickerError');
  try {
    const points = [...picker.selected];
    const selectionChanged = points.length !== state.devicePoints.length ||
      state.devicePoints.some(p => !picker.selected.has(p.id));
    await api('/api/device-values', {points, topDevicePoints: picker.top, expectedProfile: picker.expected});
    await refresh();
    if (selectionChanged) await readAll();
    devicePickerDialog.close();
  } catch (error) {
    dialogError('devicePickerError', error.message);
  } finally {
    button.disabled = false;
  }
};

const deviceEditDialog = byId('deviceEditDialog');
let deviceDraft;

function openDeviceEditor(p) {
  const current = state.values[p.id]?.v;
  if (current == null) return;
  const prior = drafts.get(p.id);
  deviceDraft = {point: p, old: prior?.old ?? current};
  byId('deviceEditTitle').textContent = label(p);
  byId('deviceEditCurrent').textContent = t('current') + ' · ' + display(p, current);
  dialogError('deviceEditError');
  const field = el('label', 'stacked-field');
  const input = scalarInput(p);
  input.required = true;
  input.value = prior?.text ?? (['date-ddmm', 'time-hhmm'].includes(p.format) ? display(p, current) : String(current));
  field.append(el('span', '', t('newValue')), input);
  const content = [field];
  if (p.format === 'operating-mode') content.push(el('p', 'muted', t('controlModeInfo')));
  byId('deviceEditField').replaceChildren(...content);
  deviceEditDialog.showModal();
  input.focus();
}

byId('cancelDeviceEdit').onclick = () => deviceEditDialog.close();
byId('deviceEditForm').onsubmit = event => {
  event.preventDefault();
  const {point: p, old} = deviceDraft;
  const input = byId('deviceEditField').querySelector('input, select');
  const value = valueFromInput(p, input.value);
  if (!input.validity.valid || !Number.isFinite(value)) {
    dialogError('deviceEditError', t('fieldError'));
    return;
  }
  cancelReview();
  if (old === value) drafts.delete(p.id);
  else drafts.set(p.id, {old, text: input.value});
  deviceEditDialog.close();
  paramKey = '';
  if (page === 'parameters') renderParams();
  updateCount();
  beginReview();
};

const calendarDialog = byId('calendarDialog');
const calendarCircuits = [[1, 'vacationHeating'], [2, 'RK2'], [4, 'RK3'], [8, 'vacationDhw']];
let calendarDraft = null;

function rowDate(value) {
  return String(Math.floor(value / 100)).padStart(2, '0') + '.' + String(value % 100).padStart(2, '0') + '.';
}

function parseCalendarDate(text) {
  const match = /^(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?\.?$/.exec(text.trim());
  const iso = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text.trim());
  if (!match && !iso) return NaN;
  const [day, month, year] = (match ? [match[1], match[2], match[3] || 2000] : [iso[3], iso[2], iso[1]]).map(Number);
  const date = new Date(Date.UTC(year, month - 1, day));
  return date.getUTCMonth() === month - 1 && date.getUTCDate() === day ? day * 100 + month : NaN;
}

function circuitLabels(mask) {
  return calendarCircuits.filter(([bit]) => mask & bit).map(([, key]) => t(key)).join(', ');
}

function calendarEntryDate([start, end]) {
  return rowDate(start) + (end ? '–' + rowDate(end) : '');
}

function calendarRows(kind, words) {
  const size = kind === 'holiday' ? 1 : 3;
  const rows = [];
  for (let i = 0; i < words.length; i += size) {
    const row = words.slice(i, i + size);
    if (row.includes(0)) break;
    if (kind === 'holiday' && row[0] === 9999) continue;
    rows.push(row);
  }
  return rows;
}

function updateCalendarRows() {
  const list = byId('calendarEntries');
  const vacation = calendarDraft.point.kind === 'vacation';
  byId('addCalendarEntry').disabled = list.children.length >= (vacation ? 10 : 20);
  [...list.children].forEach((row, index) => {
    row.querySelector('legend').textContent = t(vacation ? 'vacationHeading' : 'holidayHeading') + ' ' + (index + 1);
  });
}

function appendCalendarRow([start, end, mask] = [], comment = '') {
  const holiday = calendarDraft.point.kind === 'holiday';
  const entry = el('fieldset', 'calendar-entry');
  entry.append(el('legend'));
  const dates = holiday ? [['calendarDate', start]] : [['scheduleStart', start], ['scheduleEnd', end]];
  for (const [key, word] of dates) {
    const field = el('label', 'stacked-field');
    const input = el('input');
    input.type = 'text';
    input.className = 'calendar-date';
    input.placeholder = language === 'de' ? 'TT.MM.' : 'DD.MM.';
    input.required = true;
    if (word) input.value = rowDate(word);
    field.append(el('span', '', t(key)), input);
    entry.append(field);
  }
  const field = el('label', 'stacked-field calendar-label');
  const note = el('input', 'calendar-comment');
  note.type = 'text';
  note.maxLength = 160;
  note.value = comment;
  field.append(el('span', '', t('calendarComment')), note);
  entry.append(field);
  if (!holiday) {
    const circuits = el('div', 'calendar-circuits');
    for (const [bit, key] of calendarCircuits) {
      if ([2, 4].includes(bit) && !(mask & bit)) continue;
      const label = el('label');
      const box = el('input');
      box.type = 'checkbox';
      box.value = bit;
      box.checked = Boolean(mask & bit);
      label.append(box, ' ', t(key));
      circuits.append(label);
    }
    entry.append(circuits);
  }
  const remove = el('button', '', t('removeCalendarEntry'));
  remove.type = 'button';
  remove.onclick = () => {
    entry.remove();
    updateCalendarRows();
    byId('addCalendarEntry').focus();
  };
  entry.append(remove);
  byId('calendarEntries').append(entry);
  updateCalendarRows();
  return entry;
}

function calendarSummary(title, rows, comments) {
  const section = el('div', 'calendar-summary');
  section.append(el('h4', '', t(title)));
  if (!rows.length) {
    section.append(el('p', 'muted', t('calendarNoEntries')));
    return section;
  }
  const list = el('ul');
  rows.forEach((row, i) => {
    const item = el('li');
    item.append(el('strong', '', calendarEntryDate(row)));
    if (row.length === 3) item.append(el('small', '', circuitLabels(row[2])));
    if (comments[i]) item.append(el('div', '', comments[i]));
    list.append(item);
  });
  section.append(list);
  return section;
}

function calendarStatus(status = '') {
  byId('calendarStatus').textContent = status ? t(status) : '';
  byId('calendarStatus').hidden = !status;
}

function showCalendarStep(step) {
  const editing = step === 'edit';
  const preview = step === 'preview';
  byId('calendarEditor').hidden = !editing;
  byId('previewCalendar').hidden = !editing;
  byId('calendarPreview').hidden = !preview;
  byId('backCalendar').hidden = !preview;
  byId('confirmCalendar').hidden = !preview;
  byId('retryCalendarRead').hidden = true;
}

function calendarJobError(job) {
  return job.error || job.results.find(result => result.error)?.error || 'requestError';
}

async function loadCalendar(keepEntries = false) {
  const draft = calendarDraft;
  if (draft.busy) return;
  draft.busy = true;
  showCalendarStep('loading');
  calendarStatus('calendarReading');
  dialogError('calendarError');
  try {
    const job = await runControllerAction('/api/calendars/read', {
      expectedProfile: draft.expectedProfile, calendar: draft.point.id
    });
    if (calendarDraft !== draft || !calendarDialog.open) return;
    if (job.status !== 'done' || !job.calendar) throw Error(deviceError(calendarJobError(job)));
    draft.old = job.calendar.words;
    draft.oldComments = job.calendar.comments;
    if (!keepEntries) {
      byId('calendarEntries').replaceChildren();
      calendarRows(draft.point.kind, draft.old).forEach((row, i) => appendCalendarRow(row, draft.oldComments[i]));
    }
    updateCalendarRows();
    showCalendarStep('edit');
    calendarStatus(keepEntries ? 'calendarCurrentLoaded' : '');
  } catch (error) {
    if (calendarDraft !== draft || !calendarDialog.open) return;
    calendarStatus();
    dialogError('calendarError', error.message);
    byId('retryCalendarRead').hidden = false;
  } finally {
    draft.busy = false;
  }
}

function openCalendar(p) {
  if (calendarDialog.open) return;
  calendarDraft = {point: p, expectedProfile: configTarget(), busy: false};
  byId('calendarTitle').textContent = label(p);
  byId('calendarIntro').textContent = [
    t(p.kind === 'holiday' ? 'calendarHolidayIntro' : 'calendarVacationIntro'),
    t('calendarAnnualDates'), t('calendarCommentHint')
  ].join(' ');
  byId('calendarEntries').replaceChildren();
  byId('cancelCalendar').textContent = t('cancel');
  calendarDialog.showModal();
  loadCalendar();
}

byId('addCalendarEntry').onclick = () => appendCalendarRow().querySelector('input').focus();
byId('cancelCalendar').onclick = () => calendarDialog.close();
byId('retryCalendarRead').onclick = () => loadCalendar(Array.isArray(calendarDraft.old));
byId('backCalendar').onclick = () => {
  dialogError('calendarError');
  calendarStatus();
  byId('cancelCalendar').textContent = t('cancel');
  showCalendarStep('edit');
};
calendarDialog.oncancel = event => {
  if (byId('cancelCalendar').disabled) event.preventDefault();
};
calendarDialog.onclose = () => {
  if (!calendarDialog.open) calendarDraft = null;
};

byId('calendarForm').onsubmit = event => {
  event.preventDefault();
  const draft = calendarDraft;
  if (draft.busy || byId('calendarEditor').hidden) return;
  const {point: p, old, oldComments} = draft;
  const rows = [];
  const comments = [];
  dialogError('calendarError');
  for (const entry of all('#calendarEntries .calendar-entry')) {
    const fields = [...entry.querySelectorAll('.calendar-date')];
    const dates = fields.map(input => parseCalendarDate(input.value));
    const invalid = dates.findIndex(value => !Number.isFinite(value));
    if (invalid !== -1) {
      dialogError('calendarError', t('INVALID_DATE'));
      fields[invalid].focus();
      return;
    }
    if (p.kind === 'vacation') {
      const mask = [...entry.querySelectorAll('input[type=checkbox]:checked')]
        .reduce((bits, input) => bits | Number(input.value), 0);
      if (!mask) {
        dialogError('calendarError', t('calendarNeedsCircuit'));
        entry.querySelector('input[type=checkbox]').focus();
        return;
      }
      dates.push(mask);
    }
    rows.push(dates);
    comments.push(entry.querySelector('.calendar-comment').value.trim());
  }
  const current = calendarRows(p.kind, old);
  const datesChanged = JSON.stringify(rows) !== JSON.stringify(current);
  const words = rows.flat();
  const value = datesChanged ? old.map((word, i) => {
    if (i < words.length) return words[i];
    // Preserve the controller's existing circuit defaults for already empty periods.
    const emptyMask = p.kind === 'vacation' && i % 3 === 2 && old[i - 1] === 0 && old[i - 2] === 0;
    return emptyMask && word <= 15 ? word : 0;
  }) : old;
  const change = {id: p.id, old, value, oldComments, comments};
  const proposed = JSON.stringify(change);
  if (draft.proposed !== proposed) {
    draft.requestId = requestId();
    draft.proposed = proposed;
  }
  draft.change = change;
  byId('calendarComparison').replaceChildren(
    calendarSummary('calendarPrevious', current, oldComments),
    calendarSummary('calendarProposed', rows, comments)
  );
  showCalendarStep('preview');
  const changed = datesChanged || JSON.stringify(comments) !== JSON.stringify(oldComments);
  const button = byId('confirmCalendar');
  button.textContent = t(datesChanged ? 'calendarSave' : 'calendarSaveComments');
  button.disabled = !changed;
  calendarStatus(changed ? '' : 'calendarUnchanged');
  byId('calendarPreview').scrollIntoView({block: 'nearest'});
  byId('backCalendar').focus({preventScroll: true});
};

byId('confirmCalendar').onclick = async () => {
  const draft = calendarDraft;
  if (draft.busy) return;
  const confirm = byId('confirmCalendar'), cancel = byId('cancelCalendar'), back = byId('backCalendar');
  draft.busy = true;
  confirm.disabled = cancel.disabled = back.disabled = true;
  calendarStatus('calendarSaving');
  dialogError('calendarError');
  let allowRetry = true;
  try {
    const job = await runControllerAction('/api/write', {
      requestId: draft.requestId, expectedProfile: draft.expectedProfile, changes: [draft.change]
    });
    if (calendarDraft !== draft || !calendarDialog.open) return;
    if (job.status !== 'done') {
      const failure = calendarJobError(job);
      // A completed conflict needs a fresh baseline. A failed request can have reached
      // the controller, so never issue a second write from this preview.
      byId('retryCalendarRead').hidden = false;
      allowRetry = false;
      throw Error(deviceError(failure));
    }
    draft.old = job.results.map(result => result.value);
    draft.oldComments = draft.change.comments;
    draft.proposed = null;
    allowRetry = false;
    calendarStatus('calendarSaved');
    cancel.textContent = t('close');
    await refresh();
  } catch (error) {
    calendarStatus();
    dialogError('calendarError', error.message);
  } finally {
    draft.busy = false;
    cancel.disabled = back.disabled = false;
    confirm.disabled = !allowRetry;
  }
};

async function runControllerAction(endpoint, body) {
  const {id} = await api(endpoint, body);
  const deadline = Date.now() + 70000;
  for (;;) {
    const job = await api('/api/jobs/' + encodeURIComponent(id));
    if (!activeJob(job)) return job;
    if (Date.now() >= deadline) throw Error(t('deviceJobPending'));
    await new Promise(resolve => setTimeout(resolve, 300));
  }
}

const stationDialog = byId('stationDialog');
let stationDraft;

async function openStationEditor() {
  if (!state || stationDialog.open) return;
  const expectedProfile = configTarget();
  stationDraft = {expectedProfile, busy: true};
  const input = byId('stationUnit');
  input.value = state.stationAddress ?? state.profile.unit;
  input.disabled = true;
  byId('confirmStation').disabled = true;
  const intro = {demo: 'stationDemo', proxy: 'stationIntro', rtu_over_tcp: 'stationDirect'};
  byId('stationIntro').textContent = t(intro[state.mode]);
  byId('stationTarget').textContent = t('stationPreparing');
  dialogError('stationError');
  stationDialog.showModal();
  const draft = stationDraft;
  try {
    const job = await runControllerAction('/api/station/prepare', {expectedProfile});
    if (stationDraft !== draft || !stationDialog.open) return;
    if (job.status !== 'done') throw Error(deviceError(job.error || 'requestError'));
    draft.preparedJobId = job.id;
    const value = job.results[0].value;
    byId('stationTarget').textContent = t('currentStation') + ' · ' + value;
    if (value >= 1 && value <= 247) input.value = value;
    input.disabled = false;
    byId('confirmStation').disabled = false;
    input.focus();
  } catch (error) {
    if (stationDraft === draft && stationDialog.open) {
      byId('stationTarget').textContent = '';
      dialogError('stationError', error.message);
    }
  } finally {
    draft.busy = false;
  }
}

byId('changeStation').onclick = openStationEditor;
byId('cancelStation').onclick = () => stationDialog.close();
byId('stationForm').onsubmit = async event => {
  event.preventDefault();
  if (stationDraft.busy || !stationDraft.preparedJobId) return;
  const {expectedProfile, preparedJobId} = stationDraft;
  const input = byId('stationUnit');
  const unit = Number(input.value);
  const target = byId('stationTarget');
  const previous = target.textContent;
  stationDraft.busy = true;
  byId('cancelStation').disabled = true;
  byId('confirmStation').disabled = true;
  input.disabled = true;
  target.textContent = t('stationVerifying');
  dialogError('stationError');
  try {
    const job = await runControllerAction('/api/station/adopt', {expectedProfile, preparedJobId, unit});
    if (job.status !== 'done') throw Error(deviceError(job.error || 'requestError'));
    profileDirty = false;
    stationDialog.close();
    await refresh();
    notice(t('stationApplied'));
  } catch (error) {
    target.textContent = previous;
    dialogError('stationError', error.message);
  } finally {
    stationDraft.busy = false;
    byId('cancelStation').disabled = false;
    input.disabled = false;
    byId('confirmStation').disabled = false;
  }
};

stationDialog.oncancel = event => {
  if (byId('cancelStation').disabled) event.preventDefault();
};

const restartControllerDialog = byId('restartControllerDialog');
let restartDraft;
byId('restartController').onclick = () => {
  restartDraft = {expectedProfile: configTarget(), requestId: requestId(), confirmed: true};
  byId('restartTarget').textContent = targetName();
  byId('restartStatus').hidden = true;
  byId('confirmRestartController').disabled = false;
  dialogError('restartControllerError');
  restartControllerDialog.showModal();
};
byId('cancelRestartController').onclick = () => restartControllerDialog.close();
byId('confirmRestartController').onclick = async () => {
  const confirm = byId('confirmRestartController');
  const cancel = byId('cancelRestartController');
  const status = byId('restartStatus');
  confirm.disabled = cancel.disabled = true;
  status.textContent = t('restartPending');
  status.hidden = false;
  dialogError('restartControllerError');
  let finished = false;
  try {
    const job = await runControllerAction('/api/controller/restart', restartDraft);
    finished = true;
    if (job.status !== 'done') throw Error(deviceError(job.error || 'requestError'));
    restartControllerDialog.close();
    await refresh();
    notice(t('restartComplete'));
  } catch (error) {
    status.hidden = true;
    dialogError('restartControllerError', error.message);
  } finally {
    cancel.disabled = false;
    confirm.disabled = finished;
  }
};
restartControllerDialog.oncancel = event => {
  if (byId('cancelRestartController').disabled) event.preventDefault();
};

const scheduleDialog = byId('scheduleDialog');
let scheduleDraft;

function scheduleTimeSelect(name, minutes, maximum) {
  const field = el('label', '', name);
  const select = el('select');
  const empty = el('option', '', '—');
  empty.value = '';
  select.append(empty);
  for (let minute = 0; minute <= maximum; minute += 15) {
    const option = el('option', '', clockTime(minute));
    option.value = minute;
    select.append(option);
  }
  select.value = minutes ?? '';
  field.append(select);
  return field;
}

function openScheduleEditor(p) {
  const current = state.parameterValues[p.id]?.v;
  if (!Array.isArray(current)) return;
  const prior = drafts.get(p.id);
  scheduleDraft = {id:p.id, old:prior?.old ?? current};
  const entries = dayIntervals(prior?.value ?? current);
  byId('scheduleTitle').textContent = `${groupName(programNames[p.group])} · ${label(p)}`;
  byId('scheduleCurrent').textContent = `${t('old')} · ${display(p, scheduleDraft.old)}`;
  dialogError('scheduleError');
  const slots = Array.from({length:3}, (_, index) => {
    const slot = el('fieldset', 'schedule-slot');
    const [start, end] = entries.length <= 3 ? entries[index] || [] : [];
    slot.append(el('legend', '', `${t('scheduleSlot')} ${index + 1}`),
      scheduleTimeSelect(t('scheduleStart'), start, 1425), scheduleTimeSelect(t('scheduleEnd'), end, 1440));
    return slot;
  });
  byId('scheduleEntries').replaceChildren(...slots);
  scheduleDialog.showModal();
}

byId('cancelSchedule').onclick = () => scheduleDialog.close();
byId('scheduleForm').onsubmit = event => {
  event.preventDefault();
  const periods = [];
  for (const slot of all('#scheduleEntries .schedule-slot')) {
    const [start, end] = [...slot.querySelectorAll('select')].map(select => select.value);
    if (start === '' && end === '') continue;
    if (start === '' || end === '' || Number(start) >= Number(end)) {
      dialogError('scheduleError', t('INVALID_SCHEDULE'));
      return;
    }
    periods.push([Number(start), Number(end)]);
  }
  periods.sort(([a], [b]) => a - b);
  if (periods.some(([start], index) => index > 0 && start < periods[index - 1][1])) {
    dialogError('scheduleError', t('INVALID_SCHEDULE'));
    return;
  }
  const words = Array(6).fill(0);
  for (const [start, end] of periods) {
    for (let quarter = start / 15; quarter < end / 15; quarter++) {
      words[Math.floor(quarter / 16)] |= 1 << (quarter % 16);
    }
  }
  const {id, old} = scheduleDraft;
  if (words.every((word, index) => word === old[index])) drafts.delete(id);
  else drafts.set(id, {old, value:words});
  cancelReview();
  updateCount();
  scheduleDialog.close();
};

const clearJobsDialog = byId('clearJobsDialog');
let clearJobTarget;
byId('clearJobs').onclick = () => {
  clearJobTarget = configTarget();
  dialogError('clearJobsError');
  clearJobsDialog.showModal();
};
byId('cancelClearJobs').onclick = () => clearJobsDialog.close();
clearJobsDialog.oncancel = event => {
  if (clearingJobs) event.preventDefault();
};
byId('confirmClearJobs').onclick = async () => {
  const buttons = [...clearJobsDialog.querySelectorAll('button')];
  clearingJobs = true;
  buttons.forEach(button => { button.disabled = true; });
  dialogError('clearJobsError');
  try {
    await api('/api/jobs/clear', {confirmed:true, expectedProfile:clearJobTarget});
    if (JSON.stringify(configTarget()) === JSON.stringify(clearJobTarget)) {
      stateEpoch++;
      state.jobs = state.jobs.filter(activeJob);
      renderJobs();
    }
    clearJobsDialog.close();
    await refresh();
    notice(t('jobsCleared'));
  } catch (error) {
    dialogError('clearJobsError', error.message);
  } finally {
    clearingJobs = false;
    buttons.forEach(button => { button.disabled = false; });
    renderJobs();
  }
};

const resetDialog = byId('resetDialog');
byId('resetData').onclick = () => {
  resetDialog.querySelector('[value="history"]').checked = true;
  dialogError('resetError');
  resetDialog.showModal();
};
byId('cancelReset').onclick = () => resetDialog.close();
resetDialog.oncancel = event => {
  if (byId('confirmReset').disabled) event.preventDefault();
};
byId('confirmReset').onclick = async () => {
  const controls = [...resetDialog.querySelectorAll('button, input')];
  const scope = resetDialog.querySelector('input:checked').value;
  controls.forEach(control => { control.disabled = true; });
  dialogError('resetError');
  try {
    await curveSave;
    await api('/api/data/reset', {scope, confirmed:true});
    stateEpoch++;
    historyEpoch++;
    resetDialog.close();
    await refresh();
    notice(t('resetComplete'));
  } catch (error) {
    dialogError('resetError', error.message);
  } finally {
    controls.forEach(control => { control.disabled = false; });
  }
};

const closeDialog = byId('closeDialog');
function closeInterface(stopped) {
  hideChartHover();
  interfaceClosed = true;
  stateEpoch++;
  historyEpoch++;
  closeDialog.close();
  all('main, #siteHeader, #siteFooter').forEach(section => { section.hidden = true; });
  byId('closedText').textContent = t(stopped ? 'stopped' : 'stillRunning');
  byId('reopen').hidden = stopped;
  byId('closedView').hidden = false;
}

byId('logout').onclick = async () => {
  try {
    await curveSave;
    await api('/api/logout', {});
    location.replace('/login');
  } catch (error) { notice(error.message, true); }
};
byId('quit').onclick = () => {
  if (state?.serverMode) {
    closeInterface(false);
    return;
  }
  if (sendToWindow('close')) return;
  dialogError('closeError');
  closeDialog.showModal();
};
byId('cancelClose').onclick = () => closeDialog.close();
byId('keepService').onclick = () => closeInterface(false);
closeDialog.oncancel = event => {
  if (byId('stopService').disabled) event.preventDefault();
};
byId('stopService').onclick = async () => {
  const buttons = [...closeDialog.querySelectorAll('button')];
  buttons.forEach(button => { button.disabled = true; });
  dialogError('closeError');
  try {
    await api('/api/quit', {});
    closeInterface(true);
  } catch (error) {
    dialogError('closeError', error.message);
  } finally {
    buttons.forEach(button => { button.disabled = false; });
  }
};
byId('reopen').onclick = () => {
  interfaceClosed = false;
  byId('closedView').hidden = true;
  all('main, #siteHeader, #siteFooter').forEach(section => { section.hidden = false; });
  route();
  refresh();
};
window.addEventListener('hashchange', route);
window.addEventListener('resize', drawChart);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && !interfaceClosed) {
    refresh();
    if (page === 'overview') loadHistory();
  }
});
translate();
route();
refresh();
setInterval(() => {
  if (!document.hidden) refresh();
}, 2000);

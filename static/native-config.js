'use strict';

(() => {
  const panel = document.getElementById('native-config');
  const endpoint = '/api/native-config';
  const copy = {
    title: ['TROVIS-VIEW Konfigurationsdateien', 'TROVIS-VIEW configuration files'],
    intro: [
      'Originale .tro_55xx-Dateien bleiben bytegenau erhalten. Die Vorschau vergleicht die für Modbus zugeordneten Einstellungen.',
      'Original .tro_55xx files are preserved byte for byte. The preview compares settings mapped to Modbus.'
    ],
    choose: ['Originaldatei auswählen', 'Select original file'],
    upload: ['Original archivieren', 'Archive original'],
    download: ['Original herunterladen', 'Download original'],
    noFiles: ['Für dieses Verbindungsprofil ist noch keine Originaldatei gespeichert.', 'No original files are stored for this connection profile.'],
    stored: ['Original gespeichert.', 'Original archived.'],
    loading: ['Wird geladen …', 'Loading …'],
    mismatch: ['Profil oder Datenbestand für die direkte Vorschau ungeeignet.', 'Profile or data set is incompatible with direct preview.'],
    image: ['Konfigurationsabbild', 'Configuration image'],
    firmware: ['Firmware', 'Firmware'],
    system: ['Anlage', 'System'],
    entries: ['Einträge', 'Entries'],
    items: ['Einträge anzeigen', 'Inspect entries'],
    itemId: ['TROVIS-VIEW-ID', 'TROVIS-VIEW ID'],
    value: ['Wert im Original', 'Original value'],
    state: ['Quelle', 'Source'],
    previous: ['Zurück', 'Back'],
    next: ['Weiter', 'Next'],
    compare: ['Mit Regler vergleichen', 'Compare with controller'],
    NATIVE_FILE_SIZE: ['Die Datei darf maximal 1 MB groß sein.', 'Maximum file size is 1 MB.'],
    NATIVE_FILE_FORMAT: ['Die Datei ist kein lesbares TROVIS-VIEW-Original.', 'The file is not a readable TROVIS-VIEW original.'],
    NATIVE_DEVICE_TYPE: ['Die Datei gehört zu einem anderen Reglermodell.', 'The file belongs to a different controller model.'],
    NATIVE_PROFILE_MISMATCH: ['Firmware, Anlagennummer oder Datenbestand stimmt nicht überein.', 'Firmware, system number or data consistency check failed.'],
    NATIVE_SITE_CHANGED: ['Das Verbindungsprofil hat sich geändert. Bitte Datei erneut auswählen.', 'The connection profile changed. Select the file again.'],
    NATIVE_FILENAME: ['Eine Datei mit der Endung .tro_55xx auswählen.', 'Select a file ending in .tro_55xx.'],
  };
  const languageIndex = () => document.documentElement.lang === 'en' ? 1 : 0;
  const tr = key => copy[key]?.[languageIndex()] || key;
  function node(tag, value = '', className = '') {
    const element = document.createElement(tag);
    element.textContent = value;
    if (className) element.className = className;
    return element;
  }
  const heading = node('h2');
  const intro = node('p', '', 'muted');
  const form = node('form', '', 'formrow');
  const label = node('label');
  const labelText = node('span');
  const input = node('input');
  input.type = 'file';
  input.id = 'nativeConfigFile';
  input.accept = '.tro_55xx';
  input.required = true;
  const upload = node('button');
  upload.type = 'submit';
  const status = node('p', '', 'config-status');
  status.setAttribute('role', 'status');
  const saved = node('div');
  label.append(labelText, input);
  form.append(label, upload);
  panel.append(heading, intro, form, status, saved);

  let epoch = 0, catalogue = null, pending = false;
  let message = '';
  async function request(url, options = {}) {
    const response = await fetch(url, {cache: 'no-store', ...options});
    const result = await response.json();
    if (!response.ok) throw Error(result.error || 'HTTP ' + response.status);
    return result;
  }
  function siteQuery(filename) {
    const params = new URLSearchParams({site: catalogue.site});
    if (filename) params.set('filename', filename);
    return '?' + params;
  }
  function render() {
    heading.textContent = tr('title');
    intro.textContent = tr('intro');
    labelText.textContent = tr('choose');
    upload.textContent = tr('upload');
    upload.disabled = pending || !catalogue || !input.files.length;
    input.disabled = pending;
    status.textContent = pending ? tr('loading') : tr(message);
    const rows = catalogue?.files.map(file => {
      const meta = file.metadata;
      const row = node('div', '', 'native-row');
      const name = node('strong',file.name);
      const format = (raw, places) => /^\d+$/.test(raw || '')
        ? (Number(raw) / (10 ** places)).toFixed(places) : '—';
      const subtitle = [
        tr('firmware') + ' ' + format(meta.firmware, 2),
        tr('system') + ' ' + format(meta.systemRaw, 1),
        meta.parameters + ' ' + tr('entries'),
        meta.image && tr('image') + ' ' + meta.image.bytes + ' B',
      ].filter(Boolean).join(' · ');
      row.append(name, node('p',subtitle,'muted'));
      if (file.comment) row.append(node('p', file.comment, 'muted config-file-comment'));
      const buttons = node('div','','native-buttons');
      const download = node('a',tr('download'));
      download.download = '';
      download.href = endpoint + '/' + file.id + '/file' + siteQuery();
      buttons.append(download);
      if (meta.matchesProfile && meta.consistent) {
        const compare = node('button',tr('compare'));
        compare.type = 'button';
        compare.onclick = () => window.dispatchEvent(new CustomEvent('trovis-native-preview', {
          detail: {nativeId:file.id, name:file.name},
        }));
        buttons.append(compare);
      } else {
        row.append(node('p',tr('mismatch'),'config-omitted'));
      }
      appendConfigFileActions(buttons, {
        ...file, label: file.name, kind: 'native', site: catalogue.site, reload: refresh,
      });
      row.append(buttons, entries(file));
      return row;
    });
    saved.replaceChildren(...(rows?.length ? rows : [node('p', catalogue ? tr('noFiles') : '', 'muted')]));
  }
  function entries(file) {
    const detail = node('details');
    const content = node('div', '', 'config-table-wrap');
    detail.append(node('summary',tr('items')), content);
    const limit = 40;
    let loaded = false;
    const load = async offset => {
      content.textContent = tr('loading');
      try {
        const page = await request(endpoint + '/' + file.id + siteQuery() + '&offset=' + offset + '&limit=' + limit);
        const table = node('table', '', 'config-table');
        const header = table.createTHead().insertRow();
        for (const key of ['itemId','value','state']) header.append(node('th',tr(key)));
        const body = table.createTBody();
        for (const field of page.rows) {
          const row = body.insertRow();
          for (const value of [field.item, field.value, field.state]) row.append(node('td',value ?? '—'));
        }
        const controls = node('div','','native-buttons');
        for (const [shift,key] of [[-limit,'previous'],[limit,'next']]) {
          const button = node('button',tr(key));
          button.type = 'button';
          button.disabled = offset + shift < 0 || offset + shift >= page.total;
          button.onclick = () => load(offset+shift);
          controls.append(button);
        }
        content.replaceChildren(table,controls);
      } catch (error) {
        loaded = false;
        content.textContent = tr(error.message);
      }
    };
    detail.ontoggle = () => {
      if (detail.open && !loaded) {
        loaded = true;
        load(0);
      }
    };
    return detail;
  }
  async function refresh() {
    const current = ++epoch;
    try {
      const result = await request(endpoint);
      if (current === epoch) catalogue = result;
    } catch (error) {
      if (current === epoch) message = error.message;
    }
    if (current === epoch) render();
  }
  input.onchange = () => {upload.disabled = pending || !catalogue || !input.files.length;};
  form.onsubmit = async event => {
    event.preventDefault();
    const file = input.files[0];
    if (!file || pending || !catalogue) return;
    const current = epoch;
    pending = true;
    message = '';
    render();
    try {
      if (!file.size || file.size > 1048576) throw Error('NATIVE_FILE_SIZE');
      await request(endpoint+siteQuery(file.name), {
        method: 'POST', headers: {'Content-Type': 'application/octet-stream'}, body: file,
      });
      if (current !== epoch) return;
      input.value = '';
      message = 'stored';
      await refresh();
    } catch (error) {
      if (current === epoch) message = error.message;
    } finally {
      pending = false;
      render();
    }
  };
  window.addEventListener('trovis-profile-changed', () => {
    input.value = '';
    catalogue = null;
    message = '';
    render();
    refresh();
  });
  new MutationObserver(render).observe(document.documentElement, {attributes:true, attributeFilter:['lang']});
  render();
})();

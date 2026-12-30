/* apps.rutoso.de/windows – ergänzt jeden Eintrag um die Angaben aus <Ordner>/version.json.
   Ohne Skript oder version.json führen die Knöpfe auf die Seite des Programms. */
(function () {
  // windows.html leitet auf /windows/index.html weiter: in der Adresszeile wieder kurz machen
  if (/\/windows\/index\.html$/.test(location.pathname)) history.replaceState(null, '', '/windows/' + location.hash);

  const handy = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const groesse = b => !b ? '' : b < 1048576 ? Math.max(1, Math.round(b / 1024)) + ' KB' : (b / 1048576).toLocaleString('de-DE', {maximumFractionDigits: 1}) + ' MB';
  const datum = d => /^\d{4}-\d\d-\d\d$/.test(d || '') ? d.split('-').reverse().join('.') : '';

  if (handy) document.getElementById('handy-hinweis').hidden = false;

  document.querySelectorAll('[data-ordner]').forEach(async el => {
    const ordner = el.dataset.ordner, knopf = el.querySelector('a.laden'), store = ordner === '.';
    if (handy) knopf.outerHTML = '<span class="laden aus" aria-disabled="true">Nur für Windows</span>';
    let w = null;
    try { const r = await fetch(ordner + '/version.json', {cache: 'no-cache'}); if (r.ok) w = await r.json(); } catch {}
    if (!w || !w.datei) return;

    if (!handy) {
      knopf.href = ordner + '/' + encodeURIComponent(w.datei);
      knopf.setAttribute('download', '');
      if (!store) knopf.setAttribute('aria-label', el.querySelector('h3').textContent.trim() + ' herunterladen');
    }
    const info = ['Version ' + w.version, groesse(w.groesse), datum(w.datum)].filter(Boolean).join(' · ');
    const mehr = (w.neuigkeiten && w.neuigkeiten.length ? `<details><summary>Neuigkeiten</summary><pre><strong>${esc(w.version)}</strong>\n${w.neuigkeiten.map(n => '- ' + esc(n)).join('\n')}</pre></details>` : '')
      + (w.sha256 ? `<details class="pruefen"><summary>Datei prüfen</summary><p>SHA-256-Prüfsumme der Datei:<br><code>${esc(w.sha256)}</code></p><p>In PowerShell: <code>Get-FileHash .\\${esc(w.datei)}</code></p></details>` : '');
    if (store) {
      el.querySelector('.v-info').textContent = info + ' · ';
      el.querySelector('.mehr').innerHTML = mehr;
    } else {
      el.querySelector('.zeile-text').insertAdjacentHTML('beforeend', `<p class="version">${esc(info)}</p>${mehr}`);
    }
  });

  // Nach dem Download: kurze Hilfe zum ersten Start
  document.addEventListener('click', e => {
    const a = e.target.closest('a.laden[download]');
    if (!a) return;
    const el = a.closest('[data-ordner]'), d = document.getElementById(el.dataset.hilfe || 'exehilfe');
    if (d.id === 'exehilfe') {
      d.querySelector('.app-name').textContent = el.querySelector('h3').textContent.trim();
      d.querySelector('.app-link').href = el.dataset.ordner + '/';
    }
    setTimeout(() => { if (typeof d.showModal === 'function') d.showModal(); else d.setAttribute('open', ''); }, 600);
  });
  document.querySelectorAll('dialog.hilfe .schliessen').forEach(k => k.addEventListener('click', () => {
    const d = k.closest('dialog');
    if (d.close) d.close(); else d.removeAttribute('open');
  }));
})();

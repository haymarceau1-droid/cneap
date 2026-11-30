/* CNEAP — module cookies « semis » (consentement sans dépendance) */
(() => {
  const KEY = 'cneap-cookies';
  const read = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch (e) { return null; } };
  const save = (v) => { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) { /* stockage indisponible : le choix vaut pour la page */ } };

  const SPROUT = '<svg viewBox="0 0 34 34" aria-hidden="true"><path class="stem" d="M17 31V15"/><path class="leaf leaf--l" d="M17 17C9 17 6 11 6 6c6 0 11 3 11 11z"/><path class="leaf leaf--r" d="M17 14c0-6 4-9 11-9 0 6-4 9-11 9z"/></svg>';
  const FURROWS = '<svg class="ck__furrows" viewBox="0 0 420 30" preserveAspectRatio="none" aria-hidden="true"><path d="M0 8c35-10 70 10 105 0s70-10 105 0 70 10 105 0 70-10 105 0"/><path d="M0 18c35-10 70 10 105 0s70-10 105 0 70 10 105 0 70-10 105 0"/><path d="M0 28c35-10 70 10 105 0s70-10 105 0 70 10 105 0 70-10 105 0"/></svg>';
  const ICO = {
    soil: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M3 18c3-2 6 2 9 0s6-2 9 0M3 13c3-2 6 2 9 0s6-2 9 0M12 3v6m0 0c-2 0-3-1.5-3-3.5 2 0 3 1.5 3 3.5zm0 0c0-2 1-3.500 3-3.500 0 2-1 3.500-3 3.500z"/></svg>',
    sun: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/></svg>',
    field: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M2 20 8 8h8l6 12zM9 14h6M7 17h10"/></svg>'
  };

  const root = document.createElement('div');
  root.innerHTML = `
  <section class="ck" role="dialog" aria-labelledby="ck-title" aria-describedby="ck-desc" aria-live="polite">
    <div class="ck__body">
      <div class="ck__head"><span class="ck__sprout">${SPROUT}</span><h2 id="ck-title">On sème quelques cookies&nbsp;?</h2></div>
      <p id="ck-desc">Pour comprendre comment le site est utilisé et l’améliorer, nous aimerions déposer quelques graines. Vous choisissez ce qui pousse&nbsp;: rien ne germe sans votre accord.</p>
      <div class="ck__panel" id="ck-panel">
        <div class="ck-seed"><span class="ck-seed__ico">${ICO.soil}</span><b>La terre</b><label><input type="checkbox" checked disabled aria-label="La terre : toujours actif"><span class="ck-sw"></span></label><span>Indispensable au fonctionnement du site. Elle garde en mémoire votre choix.</span></div>
        <div class="ck-seed"><span class="ck-seed__ico">${ICO.sun}</span><b>La météo du site</b><label><input type="checkbox" data-k="audience" aria-label="La météo du site : mesure d’audience"><span class="ck-sw"></span></label><span>Mesure d’audience anonyme : combien de visites, quelles pages. Sans vous suivre à la trace.</span></div>
        <div class="ck-seed"><span class="ck-seed__ico">${ICO.field}</span><b>Les prairies</b><label><input type="checkbox" data-k="media" aria-label="Les prairies : contenus externes"><span class="ck-sw"></span></label><span>Vidéos et réseaux sociaux venus d’ailleurs (YouTube, LinkedIn…), qui peuvent déposer leurs propres cookies.</span></div>
      </div>
      <div class="ck__actions">
        <button type="button" class="ck__btn ck__btn--fill" data-ck="all">Tout semer</button>
        <button type="button" class="ck__btn ck__btn--line" data-ck="none">Rien planter</button>
        <button type="button" class="ck__btn ck__btn--fill" data-ck="save" hidden>Enregistrer mes semis</button>
      </div>
      <button type="button" class="ck__link" data-ck="detail" aria-expanded="false" aria-controls="ck-panel">Choisir mes graines</button>
    </div>
    ${FURROWS}
  </section>
  <button type="button" class="ck-open" aria-label="Gérer mes cookies" data-cookie-settings><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21V11"/><path d="M12 13c-5 0-7-3.500-7-7 4 0 7 2 7 7z"/><path d="M12 11c0-4 2.500-6 7-6 0 4-2.500 6-7 6z"/><path d="M5 21h14"/></svg></button>
  <div class="ck-thanks" role="status" aria-live="polite"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21V11"/><path d="M12 13c-5 0-7-3.500-7-7 4 0 7 2 7 7z"/><path d="M12 11c0-4 2.500-6 7-6 0 4-2.500 6-7 6z"/></svg><span data-msg>C’est semé, merci&nbsp;!</span></div>`;
  while (root.firstChild) document.body.appendChild(root.firstChild);

  const $ = (s) => document.querySelector(s);
  const card = $('.ck'), opener = $('.ck-open'), thanks = $('.ck-thanks');
  const boxes = [...card.querySelectorAll('input[data-k]')];
  const saveBtn = $('[data-ck="save"]'), allBtn = $('[data-ck="all"]'), noneBtn = $('[data-ck="none"]'), detailBtn = $('[data-ck="detail"]');
  let lastFocus = null, tt;

  const setDetail = (on) => {
    card.classList.toggle('is-detail', on);
    saveBtn.hidden = !on; allBtn.hidden = on; noneBtn.hidden = on;
    detailBtn.setAttribute('aria-expanded', String(on));
    if (on) { const f = boxes[0]; f && f.focus(); }
  };
  const open = (detail = false) => {
    lastFocus = document.activeElement;
    const c = read() || {};
    boxes.forEach(b => b.checked = !!c[b.dataset.k]);
    opener.classList.remove('is-on');
    card.classList.add('is-open');
    setDetail(detail);
    if (!detail) setTimeout(() => allBtn.focus({ preventScroll: true }), 80);
  };
  const close = (msg) => {
    card.classList.remove('is-open');
    opener.classList.add('is-on');
    if (msg) { thanks.querySelector('[data-msg]').textContent = msg; thanks.classList.add('is-on'); clearTimeout(tt); tt = setTimeout(() => thanks.classList.remove('is-on'), 2200); }
    if (lastFocus && document.contains(lastFocus)) lastFocus.focus({ preventScroll: true });
  };
  const choose = (v, msg) => {
    save({ ...v, t: Date.now() });
    window.dispatchEvent(new CustomEvent('cneap:consent', { detail: v }));
    close(msg);
  };

  card.addEventListener('click', (e) => {
    const a = e.target.closest('[data-ck]'); if (!a) return;
    const k = a.dataset.ck;
    if (k === 'all') choose({ audience: true, media: true }, 'C’est semé, merci !');
    if (k === 'none') choose({ audience: false, media: false }, 'Rien n’a été planté.');
    if (k === 'detail') setDetail(true);
    if (k === 'save') choose(Object.fromEntries(boxes.map(b => [b.dataset.k, b.checked])), 'Vos semis sont enregistrés.');
  });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && card.classList.contains('is-open') && read()) close(); });
  document.addEventListener('click', (e) => { if (e.target.closest('[data-cookie-settings]')) { e.preventDefault(); open(true); } });

  window.cneapConsent = { get: () => read() || { audience: false, media: false }, open };
  if (read()) opener.classList.add('is-on'); else setTimeout(() => open(false), 900);
})();

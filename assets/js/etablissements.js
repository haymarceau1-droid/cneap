/* CNEAP — carte et recherche des établissements (SVG, sans service externe) */
(() => {
  const D = window.CNEAP_MAP;
  const root = document.querySelector('[data-finder]');
  if (!D || !root) return;
  const $ = (s, c = root) => c.querySelector(s);
  const $$ = (s, c = root) => [...c.querySelectorAll(s)];
  const NS = 'http://www.w3.org/2000/svg';
  const mk = (n, a = {}) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); return e; };
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');

  const map = $('[data-map]'), stage = $('.map__stage', map), tip = $('.map__tip', map), resetBtn = $('[data-map-reset]', map);
  const list = $('[data-list]'), items = $$('.etab', list), count = $('[data-result-count]'), empty = $('[data-empty]');
  const input = $('input[type=search]'), chips = $$('[data-region-chip]');
  const byId = new Map(items.map(li => [+li.dataset.i, li]));
  const info = i => { const li = byId.get(i); return { n: $('h3', li).textContent, t: $('p', li).textContent, r: $('small', li).textContent }; };

  /* ---------- Dessin ---------- */
  const svg = mk('svg', { viewBox: `0 0 ${D.w} ${D.h}`, role: 'group', 'aria-label': 'Carte de France des établissements' });
  const withEtab = new Set(items.map(li => li.dataset.region));
  const gReg = mk('g'), gPts = mk('g'), regEls = {};
  D.regions.forEach(r => {
    const p = mk('path', { d: r.d, class: 'map__reg' + (withEtab.has(r.id) ? '' : ' map__reg--none') });
    p.dataset.id = r.id; regEls[r.id] = p; gReg.appendChild(p);
  });
  const ptEls = new Map();
  const addPt = (i, x, y) => {
    const c = mk('circle', { cx: x, cy: y, r: 3.3, class: 'map__pt', tabindex: 0, role: 'button' });
    const m = info(i); c.setAttribute('aria-label', `${m.n}, ${m.t}`);
    c.dataset.i = i; ptEls.set(i, c); gPts.appendChild(c);
  };
  D.points.forEach(p => addPt(p.i, p.x, p.y));

  // Outre-mer : encart (positions symboliques)
  const om = items.filter(li => li.dataset.region === 'om').map(li => +li.dataset.i);
  const ix = 10, iy = D.h - 70, inset = mk('g', { class: 'map__inset' });
  inset.appendChild(mk('rect', { x: ix, y: iy, width: 150, height: 60, rx: 2 }));
  const lab = mk('text', { x: ix + 10, y: iy + 15 }); lab.textContent = 'Outre-mer'; inset.appendChild(lab);
  svg.append(gReg, inset, gPts);
  om.forEach((i, k) => addPt(i, ix + 20 + k * 27, iy + 38));
  stage.appendChild(svg);

  /* ---------- Zoom animé (viewBox) ---------- */
  let vb = [0, 0, D.w, D.h], anim;
  const setVB = v => { svg.setAttribute('viewBox', v.map(n => +n.toFixed(2)).join(' ')); svg.style.setProperty('--k', (v[2] / D.w).toFixed(3)); };
  const zoomTo = (target) => {
    cancelAnimationFrame(anim);
    if (reduce) { vb = target; setVB(vb); return; }
    const from = vb.slice(), t0 = performance.now(), dur = 650;
    const step = t => {
      const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      vb = from.map((v, k) => v + (target[k] - v) * e); setVB(vb);
      if (p < 1) anim = requestAnimationFrame(step);
    };
    anim = requestAnimationFrame(step);
  };
  const fit = (pts, pad = 30, min = 150) => {
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    let x0 = Math.min(...xs) - pad, x1 = Math.max(...xs) + pad, y0 = Math.min(...ys) - pad, y1 = Math.max(...ys) + pad;
    let w = Math.max(x1 - x0, min), h = Math.max(y1 - y0, min * D.h / D.w);
    const r = D.w / D.h; if (w / h > r) h = w / r; else w = h * r;
    return [(x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2, w, h];
  };

  /* ---------- État : région + recherche ---------- */
  let region = 'all', q = '', selected = null;
  const slugToCode = Object.fromEntries(chips.filter(c => c.dataset.slug).map(c => [c.dataset.slug, c.dataset.region || c.dataset.regionChip]));
  const render = (opts = {}) => {
    let n = 0;
    items.forEach(li => {
      const ok = (region === 'all' || li.dataset.region === region) && (!q || norm(li.textContent.replace('Voir sur la carte', '')).includes(q));
      li.hidden = !ok; if (ok) n++;
      ptEls.get(+li.dataset.i)?.classList.toggle('is-off', !ok);
    });
    count.textContent = n + (n > 1 ? ' établissements' : ' établissement');
    empty.hidden = n > 0;
    chips.forEach(c => c.classList.toggle('is-on', c.dataset.regionChip === region));
    map.classList.toggle('has-sel', region !== 'all' && region !== 'om');
    Object.entries(regEls).forEach(([id, el]) => el.classList.toggle('is-sel', id === region));
    resetBtn.hidden = region === 'all';
    if (opts.zoom) {
      if (region === 'all') zoomTo([0, 0, D.w, D.h]);
      else if (region === 'om') zoomTo(fit([[ix, iy], [ix + 150, iy + 60]], 60, 330));
      else {
        const pts = D.points.filter(p => items[p.i]?.dataset.region === region).map(p => [p.x, p.y]);
        if (pts.length) zoomTo(fit(pts));
      }
    }
  };
  chips.forEach(c => c.addEventListener('click', () => { region = c.dataset.regionChip; selectItem(null); render({ zoom: true }); }));
  resetBtn.addEventListener('click', () => { region = 'all'; selectItem(null); render({ zoom: true }); });
  input.addEventListener('input', () => { q = norm(input.value.trim()); render(); });
  $('form', root).addEventListener('submit', e => { e.preventDefault(); render(); });
  gReg.addEventListener('click', e => { const id = e.target.dataset?.id; if (id && withEtab.has(id)) { region = id; selectItem(null); render({ zoom: true }); } });
  gReg.addEventListener('mouseover', e => { const id = e.target.dataset?.id; Object.values(regEls).forEach(el => el.classList.toggle('is-hov', el === e.target && withEtab.has(id))); });
  gReg.addEventListener('mouseleave', () => Object.values(regEls).forEach(el => el.classList.remove('is-hov')));

  /* ---------- Sélection, infobulle ---------- */
  function selectItem(i, { scroll = false, zoom = false } = {}) {
    if (selected != null) { byId.get(selected)?.classList.remove('is-sel'); ptEls.get(selected)?.classList.remove('is-sel'); }
    selected = i;
    if (i == null) return;
    const li = byId.get(i), pt = ptEls.get(i);
    li.classList.add('is-sel'); pt.classList.add('is-sel'); pt.classList.remove('is-pulse'); void pt.getBoundingClientRect(); pt.classList.add('is-pulse');
    gPts.appendChild(pt); // au premier plan
    if (scroll) { const top = li.offsetTop - list.clientHeight / 2 + li.offsetHeight / 2; list.scrollTo({ top, behavior: reduce ? 'auto' : 'smooth' }); }
    if (zoom) {
      const cx = +pt.getAttribute('cx'), cy = +pt.getAttribute('cy');
      zoomTo(fit([[cx - 1, cy - 1], [cx + 1, cy + 1]], 40, 130));
      resetBtn.hidden = false;
    }
  }
  const showTip = (i) => {
    const pt = ptEls.get(i), m = info(i), r = pt.getBoundingClientRect(), b = map.getBoundingClientRect();
    tip.innerHTML = `<b></b><span></span>`; $('b', tip).textContent = m.n; $('span', tip).textContent = `${m.t} · ${m.r}`;
    tip.hidden = false;
    tip.style.left = Math.min(Math.max(r.left - b.left + r.width / 2, 90), b.width - 90) + 'px';
    tip.style.top = (r.top - b.top) + 'px';
  };
  const hideTip = () => { tip.hidden = true; };
  gPts.addEventListener('mouseover', e => { const i = e.target.dataset?.i; if (i != null) { showTip(+i); byId.get(+i)?.classList.add('is-sel'); } });
  gPts.addEventListener('mouseout', e => { const i = e.target.dataset?.i; hideTip(); if (i != null && +i !== selected) byId.get(+i)?.classList.remove('is-sel'); });
  gPts.addEventListener('focusin', e => { const i = e.target.dataset?.i; if (i != null) showTip(+i); });
  gPts.addEventListener('focusout', hideTip);
  gPts.addEventListener('click', e => {
    const i = e.target.dataset?.i; if (i == null) return;
    const li = byId.get(+i);
    if (li.hidden) return;
    selectItem(+i, { scroll: true });
  });
  gPts.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.dataset?.i != null) { e.preventDefault(); e.target.dispatchEvent(new MouseEvent('click', { bubbles: true })); } });
  list.addEventListener('click', e => {
    const li = e.target.closest('.etab'); if (!li) return;
    const loc = e.target.closest('.etab__loc');
    selectItem(+li.dataset.i, { zoom: !!loc });
    if (loc && matchMedia('(max-width:1100px)').matches) map.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
  });
  list.addEventListener('mouseover', e => { const li = e.target.closest('.etab'); if (li) ptEls.get(+li.dataset.i)?.classList.add('is-pulse'); });
  list.addEventListener('mouseout', e => { const li = e.target.closest('.etab'); if (li) ptEls.get(+li.dataset.i)?.classList.remove('is-pulse'); });

  /* ---------- Paramètre d'URL ?region=… ---------- */
  const qr = new URLSearchParams(location.search).get('region');
  if (qr && slugToCode[qr]) region = slugToCode[qr];
  const qq = new URLSearchParams(location.search).get('q');
  if (qq && input) { input.value = qq; input.dispatchEvent(new Event('input')); }
  render({ zoom: region !== 'all' });
})();

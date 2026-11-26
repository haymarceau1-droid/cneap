/* CNEAP — interactions (sans dépendance) */
(() => {
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Découpage du texte en mots ---------- */
  const split = (el) => {
    const lines = el.innerHTML.split(/<br\s*\/?>/i);
    const label = lines.map(l => { const d = document.createElement('div'); d.innerHTML = l; return d.textContent.trim(); }).join(' ');
    let i = 0;
    el.innerHTML = lines.map(line => {
      const tmp = document.createElement('div'); tmp.innerHTML = line;
      return tmp.textContent.trim().split(/\s+/).filter(Boolean)
        .map(w => `<span class="w"><span class="wi" style="--i:${i++}">${w}</span></span>`).join(' ');
    }).join('<br>');
    el.setAttribute('aria-label', label);
    $$('.w', el).forEach(w => w.setAttribute('aria-hidden', 'true'));
  };
  $$('[data-split]').forEach(split);

  /* ---------- Texte qui roule dans les boutons ---------- */
  $$('.btn, .pills a, .tabs button').forEach(el => {
    if (el.querySelector('svg')) return;
    const t = el.textContent.trim();
    el.innerHTML = `<span class="roll"><span>${t}</span><span aria-hidden="true">${t}</span></span>`;
  });

  /* ---------- Menu plein écran + sous-menus ---------- */
  const menu = $('#menu');
  const openers = $$('[data-menu-open]');
  const burger = $('.topbar .burger');
  const list = $('.menu__list');
  let lastFocus = null;

  const showPanel = (name) => {
    $$('.panel', menu).forEach(p => p.classList.toggle('is-on', p.dataset.for === name));
    $$('.menu__list button', menu).forEach(b => b.classList.toggle('is-active', b.dataset.panel === name));
    list.classList.toggle('has-active', name !== 'home');
  };

  const openMenu = (panel = 'home') => {
    lastFocus = document.activeElement;
    menu.hidden = false;
    requestAnimationFrame(() => menu.classList.add('is-open'));
    document.body.classList.add('menu-open');
    burger.setAttribute('aria-expanded', 'true');
    showPanel(panel);
    setTimeout(() => $('[data-menu-close]', menu).focus(), 50);
  };
  const closeMenu = () => {
    menu.classList.remove('is-open');
    document.body.classList.remove('menu-open');
    burger.setAttribute('aria-expanded', 'false');
    setTimeout(() => { if (!menu.classList.contains('is-open')) menu.hidden = true; }, reduce ? 0 : 700);
    lastFocus && lastFocus.focus();
  };

  openers.forEach(el => el.addEventListener('click', e => {
    if (el.closest('#menu')) return;
    e.preventDefault();
    openMenu(el.dataset.panel || 'home');
  }));
  $$('[data-menu-close]', menu).forEach(el => el.addEventListener('click', closeMenu));
  $$('.menu__list button', menu).forEach(b => {
    b.addEventListener('click', () => showPanel(b.dataset.panel));
    b.addEventListener('mouseenter', () => { if (matchMedia('(min-width:1101px)').matches) showPanel(b.dataset.panel); });
  });
  document.addEventListener('keydown', e => {
    if (!menu.classList.contains('is-open')) return;
    if (e.key === 'Escape') closeMenu();
    if (e.key === 'Tab') { // piège à focus
      const f = $$('a[href],button,input', menu).filter(x => x.offsetParent !== null);
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  /* ---------- Slider ---------- */
  const slides = $$('.slide');
  const bars = $$('.slider__progress i');
  const title = $('.slider__title');
  const count = $('[data-count]');
  let idx = 0, timer;
  const go = (n) => {
    idx = (n + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle('is-active', i === idx));
    bars.forEach((b, i) => { b.classList.remove('is-on'); b.classList.toggle('is-done', i < idx); });
    void bars[idx]?.offsetWidth; bars[idx]?.classList.add('is-on');
    title.classList.remove('is-in'); title.innerHTML = slides[idx].dataset.title; split(title);
    requestAnimationFrame(() => requestAnimationFrame(() => title.classList.add('is-in')));
    count.textContent = `${String(idx + 1).padStart(2, '0')} / ${String(slides.length).padStart(2, '0')}`;
    clearTimeout(timer);
    if (!reduce) timer = setTimeout(() => go(idx + 1), 6000);
  };
  $('[data-next]')?.addEventListener('click', () => go(idx + 1));
  $('[data-prev]')?.addEventListener('click', () => go(idx - 1));
  if (slides.length) go(0);

  /* ---------- Filtres actualités ---------- */
  $$('.tabs button').forEach(t => t.addEventListener('click', () => {
    $$('.tabs button').forEach(x => x.classList.toggle('is-on', x === t));
    $$('.post').forEach(p => p.classList.toggle('is-hidden', t.dataset.filter !== 'all' && p.dataset.cat !== t.dataset.filter));
  }));

  /* ---------- Révélations + compteurs ---------- */
  const fmt = (n) => n.toLocaleString('fr-FR').replace(/ | /g, ' ');
  const countUp = (el) => {
    const to = +el.dataset.countTo, suf = el.dataset.suffix || '';
    if (reduce) return;
    const t0 = performance.now(), d = 1400;
    const step = (t) => { const p = Math.min(1, (t - t0) / d); el.textContent = fmt(Math.round(to * (1 - Math.pow(1 - p, 3)))) + suf; if (p < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  };
  const io = new IntersectionObserver((entries) => entries.forEach(en => {
    if (!en.isIntersecting) return;
    en.target.classList.add('is-in');
    if (en.target.dataset.countTo) countUp(en.target);
    io.unobserve(en.target);
  }), { threshold: .15 });
  $$('.reveal, [data-count-to], [data-split]').forEach(el => { if (!el.closest('.slider')) io.observe(el); });

  /* ---------- Curseur « Voir » ---------- */
  if (matchMedia('(hover:hover) and (pointer:fine)').matches && !reduce) {
    const cur = document.createElement('div'); cur.className = 'cursor'; cur.setAttribute('aria-hidden', 'true'); document.body.appendChild(cur);
    let mx = -200, my = -200;
    addEventListener('mousemove', e => { mx = e.clientX; my = e.clientY; cur.style.setProperty('--x', mx + 'px'); cur.style.setProperty('--y', my + 'px'); }, { passive: true });
    addEventListener('scroll', () => { // le contenu bouge sous la souris
      const t = document.elementFromPoint(mx, my)?.closest('[data-cursor]');
      if (t) { cur.textContent = t.dataset.cursor; cur.classList.add('is-on'); } else cur.classList.remove('is-on');
    }, { passive: true });
    $$('[data-cursor]').forEach(el => {
      el.addEventListener('mouseenter', () => { cur.textContent = el.dataset.cursor; cur.classList.add('is-on'); });
      el.addEventListener('mouseleave', () => cur.classList.remove('is-on'));
    });
  }

  /* ---------- Recherche (ouvre le panneau établissements) ---------- */
  $('[data-search-open]')?.addEventListener('click', () => { openMenu('etablissements'); setTimeout(() => $('.panel-search input').focus(), 400); });
})();

  // ===================================================================
  // V86 (16 dez 2026): microinterações (pedido do Bruno, «atualização premium de UI/UX», 1-9):
  //  1 compressão ao carregar (CSS) · 2 segurar para confirmar (apagar, limpar, repor, «já ativei», bloquear)
  //  3 botões magnéticos (só rato) · 4 pílula que desliza nos separadores, botões de escolha e troca de equipa
  //  5 esqueleto enquanto carregam as partes pesadas · 6 botões «Calcular» e «Atualizar agora» que viram progresso
  //  7 menus (Definições, resultados da pesquisa) a abrir de quem os abriu, sem sair do ecrã
  //  8 pesquisa compacta que se expande (computador) · 9 inclinação dos cartões principais (só rato)
  // Respeita prefers-reduced-motion (sem movimento: só opacidade) e o toque (sem magnético nem inclinação).
  // ===================================================================
  var V86 = {fine: false, rm: false, busy: new Map(), mem: new Map(), raf: 0, hb: null, ht: 0, done: 0};
  try { V86.fine = matchMedia('(hover: hover) and (pointer: fine)').matches; V86.rm = matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  // ---------- 2. segurar para confirmar ----------
  var V86_HOLD = '[data-lab="del"], #plan-clear, [data-v74chip], [data-v74reset], [data-nuvem^="sai:"], #sim-clear, #fsim-clear';
  var V86_HOLD_MS = 900;
  function v86HoldDecorate() {
    document.querySelectorAll(V86_HOLD).forEach(b => {
      if (b.classList.contains('v86-hold')) return;
      b.classList.add('v86-hold'); b.style.setProperty('--v86-hold-ms', V86_HOLD_MS + 'ms');
      b.title = 'Mantém carregado para confirmar'; b.setAttribute('aria-description', 'Mantém carregado (cerca de 1 segundo) para confirmar');
    });
  }
  function v86Hint() { try { v74Toast('✋ <b>Mantém carregado</b> cerca de 1 segundo para confirmar (assim não acontece sem querer).', 2600); } catch (e) {} }
  function v86HoldStart(b) {
    v86HoldStop(); V86.hb = b;
    b.classList.remove('v86-holding', 'v86-held'); void b.offsetWidth; b.classList.add('v86-holding');
    V86.ht = setTimeout(() => {
      const x = V86.hb; V86.hb = null; if (!x || !x.isConnected) return;
      x.classList.remove('v86-holding'); x.classList.add('v86-held'); V86.done = Date.now();
      try { navigator.vibrate && navigator.vibrate(12); } catch (e) {}
      x.dataset.v86ok = '1'; try { x.click(); } finally { delete x.dataset.v86ok; setTimeout(() => x.classList.remove('v86-held'), 700); }
    }, V86_HOLD_MS);
  }
  function v86HoldStop() { clearTimeout(V86.ht); const b = V86.hb; V86.hb = null; if (b) b.classList.remove('v86-holding'); }
  window.addEventListener('click', ev => {
    const b = ev.target && ev.target.closest && ev.target.closest(V86_HOLD); if (!b || b.dataset.v86ok === '1') return;
    ev.preventDefault(); ev.stopImmediatePropagation();
    if (Date.now() - V86.done > 1200) v86Hint();
  }, true);
  window.addEventListener('pointerdown', ev => { if (ev.button !== 0) return; const b = ev.target && ev.target.closest && ev.target.closest(V86_HOLD); if (b && !b.disabled) v86HoldStart(b); }, true);
  ['pointerup', 'pointercancel'].forEach(t => window.addEventListener(t, () => { if (V86.hb) v86HoldStop(); }, true));
  window.addEventListener('pointerout', ev => { if (V86.hb && ev.target === V86.hb && !V86.hb.contains(ev.relatedTarget)) v86HoldStop(); }, true);
  window.addEventListener('keydown', ev => {
    if (ev.key !== 'Enter' && ev.key !== ' ') return; const b = ev.target && ev.target.closest && ev.target.closest(V86_HOLD); if (!b) return;
    ev.preventDefault(); if (!ev.repeat && !V86.hb) v86HoldStart(b);
  }, true);
  window.addEventListener('keyup', ev => { if ((ev.key === 'Enter' || ev.key === ' ') && V86.hb) { ev.preventDefault(); v86HoldStop(); } }, true);
  document.addEventListener('contextmenu', ev => { if (ev.target && ev.target.closest && ev.target.closest('.v86-hold')) ev.preventDefault(); });

  // ---------- 4. pílula que desliza ----------
  var V86_GSEL = '.subtabs, .seg, .manager-switch';
  function v86Act(c) {
    for (const ch of c.children) if (ch.getAttribute('aria-selected') === 'true' || ch.getAttribute('aria-pressed') === 'true' || (ch.classList.contains('mswitch-btn') && ch.classList.contains('active'))) return ch;
    return null;
  }
  function v86GlideOne(c) {
    if (!c.offsetWidth) return;   // escondido
    const a = v86Act(c);
    if (!c.classList.contains('v86-g')) {
      if (!a) return;
      const tr0 = a.style.transition; a.style.transition = 'none';   // ler a cor final, não a meio de uma transição
      const cs = getComputedStyle(a), bg = cs.backgroundImage && cs.backgroundImage !== 'none' ? cs.backgroundImage : cs.backgroundColor;
      if (!bg || bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') { a.style.transition = tr0; return; }   // sem fundo próprio: não é uma pílula
      c.style.setProperty('--v86-pbg', bg); c.style.setProperty('--v86-pr', cs.borderRadius);
      if (cs.boxShadow && cs.boxShadow !== 'none') c.style.setProperty('--v86-psh', cs.boxShadow);
      a.style.transition = tr0;
      c.classList.add('v86-g');
    }
    c.classList.toggle('v86-noact', !a); if (!a) return;
    const pos = {x: a.offsetLeft, y: a.offsetTop, w: a.offsetWidth, h: a.offsetHeight};
    const key = ((c.closest('[data-part]') || {}).dataset || {}).part + '|' + (c.getAttribute('aria-label') || c.className.replace(/\bv86-\S+/g, '')) + '|' + (c.id || '');
    const set = p => { c.style.setProperty('--v86-px', p.x + 'px'); c.style.setProperty('--v86-py', p.y + 'px'); c.style.setProperty('--v86-pw', p.w + 'px'); c.style.setProperty('--v86-ph', p.h + 'px'); };
    const cur = c.style.getPropertyValue('--v86-pw');
    if (!cur) {
      const old = V86.mem.get(key);
      c.classList.remove('v86-anim');
      if (old && !V86.rm && (old.x !== pos.x || old.w !== pos.w)) { set(old); void c.offsetWidth; c.classList.add('v86-anim'); }
      set(pos);
      if (!c.classList.contains('v86-anim')) requestAnimationFrame(() => c.classList.add('v86-anim'));
    } else if (cur !== pos.w + 'px' || c.style.getPropertyValue('--v86-px') !== pos.x + 'px' || c.style.getPropertyValue('--v86-py') !== pos.y + 'px') set(pos);
    V86.mem.set(key, pos);
  }
  function v86GlideReset() {
    document.querySelectorAll('.v86-g').forEach(c => { c.classList.remove('v86-g', 'v86-anim', 'v86-noact'); ['--v86-pbg', '--v86-pr', '--v86-psh', '--v86-px', '--v86-py', '--v86-pw', '--v86-ph'].forEach(k => c.style.removeProperty(k)); });
    v86Schedule();
  }

  // ---------- 6. botões que viram progresso ----------
  var V86_PROG = ['ap-go', 'idl-go', 'fsim-auto'];
  function v86Done(b, ok) {
    if (!b || b.querySelector('.v86-ok')) return;
    b.classList.remove('v86-prog'); b.classList.add(ok === false ? 'v86-err' : 'v86-done');
    if (ok !== false) b.insertAdjacentHTML('afterbegin', '<span class="v86-ok" aria-hidden="true">✓</span>');
    setTimeout(() => { b.classList.remove('v86-done', 'v86-err'); const o = b.querySelector('.v86-ok'); if (o) o.remove(); }, 1600);
  }
  function v86ProgScan() {
    V86_PROG.forEach(id => {
      const b = document.getElementById(id); if (!b) return;
      const busy = /^(✓\s*)?A calcular/.test(b.textContent.trim());
      if (busy !== b.classList.contains('v86-prog')) b.classList.toggle('v86-prog', busy);
      if (busy) { if (b.getAttribute('aria-busy') !== 'true') b.setAttribute('aria-busy', 'true'); V86.busy.set(id, true); }
      else { if (b.hasAttribute('aria-busy')) b.removeAttribute('aria-busy'); if (V86.busy.get(id)) { V86.busy.set(id, false); v86Done(b, true); } }
    });
  }
  (function v86Nuvem() {
    if (typeof NUVEM === 'undefined' || !NUVEM || typeof NUVEM.puxa !== 'function' || NUVEM.__v86) return;
    const o = NUVEM.puxa; NUVEM.__v86 = true;
    const btn = () => document.querySelector('[data-nuvem="puxa:"]');
    NUVEM.puxa = function () {
      const manual = !arguments.length, b0 = manual ? btn() : null;
      if (b0) { b0.classList.add('v86-prog'); b0.setAttribute('aria-busy', 'true'); }
      return Promise.resolve(o.apply(this, arguments)).then(r => { if (manual) setTimeout(() => v86Done(btn(), r !== false), 40); return r; },
        err => { if (manual) setTimeout(() => { const b = btn(); if (b) { v86Done(b, false); b.textContent = 'Falhou — tentar de novo'; } }, 40); throw err; });
    };
  })();

  // ---------- 7. menus a partir de quem os abriu ----------
  var V86_POP = {'set-pop': 'set-btn', 'srch-res': 'srch-q'};
  function v86PopOpen(pop) {
    const trig = document.getElementById(V86_POP[pop.id]); if (!trig || pop.hidden) return;
    ['top', 'bottom', 'margin-left'].forEach(k => pop.style.removeProperty(k));
    const fixed = getComputedStyle(pop).position === 'fixed', vw = innerWidth, vh = innerHeight, t = trig.getBoundingClientRect();
    let r = pop.getBoundingClientRect();
    if (!fixed) {
      if (r.bottom > vh - 8 && t.top > vh - t.bottom && t.top - 12 > r.height * .6) { pop.style.top = 'auto'; pop.style.bottom = 'calc(100% + 6px)'; r = pop.getBoundingClientRect(); }
      let dx = 0; if (r.right > vw - 8) dx = vw - 8 - r.right; if (r.left + dx < 8) dx = 8 - r.left;
      if (dx) { pop.style.marginLeft = Math.round(dx) + 'px'; r = pop.getBoundingClientRect(); }
    }
    const ox = Math.max(0, Math.min(r.width, t.left + t.width / 2 - r.left)), oy = Math.max(0, Math.min(r.height, t.top + t.height / 2 - r.top));
    pop.style.transformOrigin = `${Math.round(ox)}px ${Math.round(oy)}px`;
    pop.classList.remove('v86-pop-in'); void pop.offsetWidth; pop.classList.add('v86-pop-in');
  }

  // ---------- 8. pesquisa que se expande ----------
  (function v86Search() {
    const box = document.getElementById('srch'), q = document.getElementById('srch-q'); if (!box || !q) return;
    const open = () => box.classList.add('v86-open');
    q.addEventListener('focus', open);
    q.addEventListener('input', open);
    q.addEventListener('blur', () => setTimeout(() => { if (document.activeElement !== q && !q.value.trim()) box.classList.remove('v86-open'); }, 160));
    q.addEventListener('keydown', ev => { if (ev.key === 'Escape') { q.value = ''; box.classList.remove('v86-open'); } });
    if (document.activeElement === q) open();
  })();

  // ---------- 3. magnético e 9. inclinação (só com rato) ----------
  var V86_TILT = '.sug-hero, .v74-placar, .jesp-me > div, .ept-b1, .duel-card, .kpi';
  (function v86Pointer() {
    if (!V86.fine || V86.rm) return;
    let mb = null, tl = null, last = null, raf = 0, px = 0, pt = 0, vx = 0;
    const MSEL = '.btn, .theme-btn';
    const resetM = () => { if (mb) { mb.style.removeProperty('--v86-mx'); mb.style.removeProperty('--v86-my'); mb = null; } };
    const resetT = () => { if (tl) { const e = tl; e.classList.remove('v86-tilting'); e.style.transform = ''; setTimeout(() => { if (e !== tl) e.classList.remove('v86-tilt'); }, 600); tl = null; } };
    const step = () => {
      raf = 0; const ev = last; if (!ev) return;
      const tg = ev.target && ev.target.closest ? ev.target : null;
      // 3. magnético
      const b = tg && tg.closest(MSEL);
      if (b !== mb) resetM();
      if (b && !b.disabled && !b.classList.contains('v86-prog') && !b.closest('.v86-g') && !b.closest('.dp')) {
        const r = b.getBoundingClientRect(), dx = (ev.clientX - (r.left + r.width / 2)) / Math.max(20, r.width / 2), dy = (ev.clientY - (r.top + r.height / 2)) / Math.max(12, r.height / 2);
        const k = b.classList.contains('primary') ? 4 : 2.5;
        b.style.setProperty('--v86-mx', (Math.max(-1, Math.min(1, dx)) * k).toFixed(2) + 'px'); b.style.setProperty('--v86-my', (Math.max(-1, Math.min(1, dy)) * k * .7).toFixed(2) + 'px'); mb = b;
      }
      // 9. inclinação, mais forte quando o rato anda depressa
      const c = tg && tg.closest(V86_TILT);
      if (c !== tl) resetT();
      if (c && !c.closest('.tsheet, .v74-ps')) {
        const r = c.getBoundingClientRect(), rx = (ev.clientX - r.left) / r.width - .5, ry = (ev.clientY - r.top) / r.height - .5;
        const now = performance.now(); if (pt) vx = .8 * vx + .2 * ((ev.clientX - px) / Math.max(8, now - pt)); px = ev.clientX; pt = now;
        const k = Math.min(1, 460 / r.width), rotY = (rx * 3.2 + Math.max(-1.4, Math.min(1.4, vx * 1.6))) * k, rotX = -ry * 2.6 * k;
        c.classList.add('v86-tilt', 'v86-tilting'); c.style.transform = `perspective(1000px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg)`; tl = c;
      }
    };
    document.addEventListener('pointermove', ev => { if (ev.pointerType !== 'mouse') return; last = ev; if (!raf) raf = requestAnimationFrame(step); }, {passive: true});
    document.addEventListener('mouseout', ev => { if (!ev.relatedTarget) { last = null; resetM(); resetT(); } });
    window.addEventListener('blur', () => { resetM(); resetT(); });
  })();

  // ---------- 5. esqueleto nas partes pesadas ----------
  var V86_SK = {renderJesp: 'jesp-root', renderCapH2H: 'caph2h-main', renderEpTab: 'ept-root'};
  var V86F = new WeakMap(), v86LR = lazyRender;
  function v86SkHtml() { return '<div class="v86-sk" aria-busy="true" aria-label="A carregar"><i class="h"></i><i class="s"></i><i class="b"></i><i class="r"></i><i class="r"></i><i class="s"></i></div>'; }
  lazyRender = function (view, fn) {
    const id = fn && V86_SK[fn.name]; if (!id) return v86LR(view, fn);
    let w = V86F.get(fn);
    if (!w) {
      w = function () {
        const el = document.getElementById(id);
        if (!el || el.textContent.trim() || el.children.length) { fn(); return; }
        el.innerHTML = v86SkHtml();
        requestAnimationFrame(() => setTimeout(() => {
          try { fn(); } finally { const e2 = document.getElementById(id); if (e2) { e2.classList.remove('v86-in'); void e2.offsetWidth; e2.classList.add('v86-in'); } }
        }, 0));
      };
      V86F.set(fn, w);
    }
    try { if (window.__LAZY && window.__LAZY[view]) window.__LAZY[view].delete(fn); } catch (e) {}
    return v86LR(view, w);
  };

  // o que já estava à espera de ser aberto (registado antes da V86) passa também a ter o esqueleto
  try { Object.keys(window.__LAZY || {}).forEach(v => { [...window.__LAZY[v]].forEach(fn => { if (fn && V86_SK[fn.name]) lazyRender(v, fn); }); }); } catch (e) { console.error(e); }
  // ---------- observar a página (sem trabalho a mais: uma vez por fotograma) ----------
  function v86Scan() {
    V86.raf = 0;
    try { document.querySelectorAll(V86_GSEL).forEach(v86GlideOne); } catch (e) { console.error(e); }
    try { v86HoldDecorate(); v86ProgScan(); } catch (e) { console.error(e); }
  }
  function v86Schedule() { if (!V86.raf) V86.raf = requestAnimationFrame(v86Scan); }
  new MutationObserver(ms => {
    for (const m of ms) if (m.type === 'attributes' && m.attributeName === 'hidden' && V86_POP[m.target.id] && !m.target.hidden) { try { v86PopOpen(m.target); } catch (e) { console.error(e); } }
    v86Schedule();
  }).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['aria-selected', 'aria-pressed', 'class', 'hidden']});
  new MutationObserver(() => v86GlideReset()).observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
  window.addEventListener('resize', () => { document.querySelectorAll('.v86-g').forEach(c => c.classList.remove('v86-anim')); v86Schedule(); });
  function v86Refresh() { v86Schedule(); }
  var V86_READY = true;
  v86Scan();

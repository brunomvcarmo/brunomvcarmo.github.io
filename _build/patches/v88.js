  // ===================================================================
  // V88 (17 dez 2026): confiança (/impeccable critique). Um só número de pontos esperados para cada equipa,
  // calculado num só sítio (jespTeams → jespCalc): topo, Onze, placar do H2H, Frente a frente, Jornada esperada,
  // Capitão para o H2H, Duelo e Acerto mostram o mesmo. Aviso quando os dados frescos não chegam, contagem do
  // deadline no cartão da jornada, lista das trocas do Wildcard/Free Hit e palavras de programador fora dos textos.
  // ===================================================================
  var V88 = window.V88 || (window.V88 = {fail: {}, ok: {}, adv: null});
  // a chip de equipa (Wildcard/Free Hit) que a app sugere para a próxima jornada, se houver
  function v88ChipK(m) {
    const M = SUGGESTED_MOVES[m] || {}, cp = (typeof chipPlanFor === 'function' ? chipPlanFor(m) : CHIP_PLAN)[GW_META.next] || {};
    return (cp.chip === 'fh' || cp.chip === 'wc') && !cp.used && Array.isArray(M[cp.chip]) && M[cp.chip].length === 15 ? cp.chip : null;
  }
  // a equipa que a app sugere (antes do deadline) ou a real (depois): {sq = plantel de agora, team, mv, chip, real}
  function v88Squad(m) {
    const sq = squadOf(m).filter(Boolean), M = SUGGESTED_MOVES[m] || {};
    if (v52After()) return {sq, team: sq, mv: [], chip: null, real: true};
    const k = v88ChipK(m);
    if (k) { const t = M[k].map(id => FULL_POOL_BY_ID[id]).filter(Boolean); if (t.length === 15) return {sq, team: t, mv: [], chip: k, real: false}; }
    const mv = (M.transfers || []).filter(x => sq.some(p => p.id === x.out));
    return {sq, team: applyMoves(sq, mv), mv, chip: null, real: false};
  }
  // o onze dessa equipa: o da app, ou o que o gestor mudou no Onze; capitão escolhido > capitão sugerido > mais pontos esperados
  function v88Line(m) {
    const S = v88Squad(m), M = SUGGESTED_MOVES[m] || {}, r0 = v74PX(S.team, 0);
    let r = null; try { if (!S.real) r = v74Custom(S.team, r0, m); } catch (e) { r = null; }
    const X = r || r0, by = new Map(X.xi.map(p => [p.id, p])), ep = p => epAt(p, 0);
    let cap = X.cap, vice = X.vice;
    if (!S.real && !(r && r.capMine)) {
      if (M.cap && by.has(M.cap)) cap = by.get(M.cap);
      if (M.vice && by.has(M.vice) && M.vice !== cap.id) vice = by.get(M.vice);
    }
    if (!vice || vice === cap) vice = X.xi.filter(p => p !== cap).sort((a, b) => ep(b) - ep(a))[0];
    const st = SQUAD_STATE[m] || {}, hits = S.real ? 0 : Math.max(0, S.mv.length - (st.ft || 0)) * 4;
    const base = X.xi.reduce((s, p) => s + ep(p), 0);
    return {S, X, xi: X.xi, bench: [...X.benchGk, ...X.benchOut], cap, vice, hits, base, total: base + ep(cap) - hits, custom: !!(r && r.custom)};
  }
  // v74Custom passa a aceitar o gestor (antes usava sempre o que está aberto)
  v74Custom = function (players, r0, mm) {
    if (!r0 || r0.real || players.length !== 15) return null;
    const m = mm || curMgr(), g = GW_META.next, X = v74Of(V74_XI, m, g), cf = v74Of(V74_CF, m, g) || {};
    let xi = r0.xi;
    if (X && Array.isArray(X.xi) && X.xi.length === 11) { const by = new Map(players.map(p => [p.id, p])), c = X.xi.map(id => by.get(id)); if (c.every(Boolean) && v74FormOk(c)) xi = c; }
    const capC = cf.cap ? xi.find(p => p.id === cf.cap) : null, custom = xi !== r0.xi;
    if (!custom && (!capC || capC === r0.cap)) return null;
    const v = p => epAt(p, 0), order = xi.slice().sort((a, b) => v(b) - v(a));
    const cap = capC || (custom ? order[0] : r0.cap);
    const vice = !custom && r0.vice !== cap ? r0.vice : order.find(p => p !== cap);
    const inXi = new Set(xi.map(p => p.id)), base = xi.reduce((s, p) => s + v(p), 0), cnt = c => xi.filter(p => p.cls === c).length;
    return {xi, base, form: [cnt('def'), cnt('mid'), cnt('fwd')], cap, vice, benchGk: players.filter(p => !inXi.has(p.id) && p.cls === 'gk'),
            benchOut: players.filter(p => !inXi.has(p.id) && p.cls !== 'gk').sort((a, b) => v(b) - v(a)), total: base + v(cap), custom, capMine: !!capC};
  };
  // o Onze («Com a troca») mostra a mesma equipa: com o Wildcard/Free Hit, a equipa do chip
  v74PitchSquad = function (m) { return PITCH_MODE[m] === 'sug' ? v88Squad(m).team : squadOf(m).filter(Boolean); };
  // Jornada esperada: o Bruno e o Marco, antes do deadline, com a equipa que a app sugere (a mesma do topo)
  var v88JT = jespTeams;
  jespTeams = function () {
    const T = v88JT(); if (v52After()) return T;
    ['bruno', 'marco'].forEach(m => {
      const t = T.find(x => x.e === CMP_ENTRY[m]); if (!t) return;
      let L = null; try { L = v88Line(m); } catch (e) { console.error(e); } if (!L) return;
      const X = Object.assign({}, L.X, {cap: L.cap, vice: L.vice, base: L.base, total: L.total});
      Object.assign(t, {X, xi: L.xi, bench: L.bench, cap: L.cap, vice: L.vice, chip: null, hit: L.hits, ep: L.total, v88: m});
    });
    return T;
  };
  function v88T(e) { if (typeof JESP === 'undefined' || !JESP || typeof V88_READY === 'undefined' || !V88_READY) return null; try { return jespCalc().T.find(t => t.e === +e) || null; } catch (err) { console.error(err); return null; } }
  // pickXi-like (xi, banco, capitão, vice, total) de uma equipa da Jornada esperada
  function v88X(t) { return t ? {xi: t.X.xi, benchGk: t.X.benchGk || [], benchOut: t.X.benchOut || [], cap: t.cap, vice: t.vice, base: t.X.base, total: t.ep, real: !!t.real} : null; }
  // % de ganhar entre duas equipas, com as mesmas simulações da Jornada esperada
  function v88VsT(A, B) {
    if (!A || !B || !A.sim || !B.sim) return null;
    let w = 0, d = 0; const N = A.sim.length;
    for (let s = 0; s < N; s++) { const x = (A.sim[s] + A.adj) - (B.sim[s] + B.adj); if (Math.abs(x) < 0.5) d++; else if (x > 0) w++; }
    return {pw: w / N, pd: d / N, pl: 1 - (w + d) / N};
  }
  function v88Vs(eA, eB) {
    const A = v88T(eA), B = v88T(eB); if (!A || !B) return null;
    const q = v88VsT(A, B);
    return Object.assign({a: A.ep, b: B.ep, A, B}, q || {pw: null, pd: null, pl: null});
  }
  function v88MeEp(m) { const t = v88T(CMP_ENTRY[m]); return t ? t.ep : null; }
  // o que a equipa sugerida tem: para os textos
  function v88What(m) {
    if (v52After()) return 'equipa real';
    const S = v88Squad(m);
    return S.chip === 'wc' ? 'com o Wildcard' : S.chip === 'fh' ? 'com o Free Hit' : S.mv.length ? (S.mv.length === 1 ? 'com a troca sugerida' : 'com as trocas sugeridas') : 'plantel atual';
  }
  // pontos a mais da equipa do chip face a não mexer (o mesmo cálculo do topo)
  function v88Gain(m) { const L = v88Line(m), X0 = v74PX(L.S.sq, 0); return L.total - X0.total; }

  // ---------- topo: «Pts esp.» ----------
  v87EpHero = function () {
    try {
      const el = document.getElementById('ep-hero'); if (!el) return;
      const v = v88MeEp(curMgr()); if (v == null || !isFinite(v)) return;
      el.textContent = '≈' + f1(v);
    } catch (e) { console.error(e); }
  };

  // ---------- Frente a frente ----------
  var v88V76M = v76Mine;
  v76Mine = function (m) { const X = v88X(v88T(CMP_ENTRY[m])); return X || v88V76M(m); };

  // ---------- Duelo (Bruno vs Marco) ----------
  var v88DP = duelPreview;
  duelPreview = function (g) {
    const gi = Math.max(0, HZ.indexOf(g)); if (gi !== 0) return v88DP(g);
    const ta = v88T(CMP_ENTRY.bruno), tb = v88T(CMP_ENTRY.marco); if (!ta || !tb) return v88DP(g);
    const XA = v88X(ta), XB = v88X(tb), q = v88VsT(ta, tb);
    const A = [...XA.xi, ...XA.benchGk, ...XA.benchOut], B = [...XB.xi, ...XB.benchGk, ...XB.benchOut];
    const ia = new Set(A.map(p => p.id)), ib = new Set(B.map(p => p.id));
    const by = (L, set) => L.filter(p => !set.has(p.id)).sort((x, y) => epAt(y, 0) - epAt(x, 0));
    return {gi, XA, XB, eA: ta.ep, eB: tb.ep, pw: q ? {b: q.pw, d: q.pd, m: q.pl} : null, onlyA: by(A, ib), onlyB: by(B, ia), both: A.filter(p => ib.has(p.id)).length};
  };

  // ---------- Onze: o botão diz o que muda (troca, Wildcard, Free Hit) e some quando não muda nada ----------
  function v88PitchMode() {
    const pm = document.getElementById('pitch-mode'); if (!pm) return;
    const m = curMgr(), S = v88Squad(m), b = pm.querySelector('.seg-btn[data-mode="sug"]');
    const diff = !S.real && (S.chip || S.mv.length);
    pm.hidden = !diff;
    if (!diff && PITCH_MODE[m] !== 'sug') { PITCH_MODE[m] = 'sug'; }
    if (b) b.textContent = S.chip === 'wc' ? 'Com o Wildcard' : S.chip === 'fh' ? 'Com o Free Hit' : S.mv.length === 1 ? 'Com a troca' : 'Com as trocas';
  }
  var v88RP = renderPitch;
  renderPitch = function () { try { v88PitchMode(); } catch (e) { console.error(e); } const x = v88RP.apply(this, arguments); try { v88PitchMode(); } catch (e) { console.error(e); } return x; };

  // ---------- Wildcard / Free Hit: a lista das trocas a fazer no site, por posição ----------
  var V88_WCK = 'fpl-v88-wc';
  function v88ChipMoves(m) {
    const S = v88Squad(m); if (!S.chip) return null;
    const st = SQUAD_STATE[m] || {}, inT = new Set(S.team.map(p => p.id)), inS = new Set(S.sq.map(p => p.id));
    const sell = p => { const q = (st.players || []).find(x => x.id === p.id); return q && q.sell ? q.sell : p.price; };
    const pairs = [];
    ['gk', 'def', 'mid', 'fwd'].forEach(c => {
      const o = S.sq.filter(p => p.cls === c && !inT.has(p.id)).sort((a, b) => b.price - a.price);
      const n = S.team.filter(p => p.cls === c && !inS.has(p.id)).sort((a, b) => b.price - a.price);
      o.forEach((p, i) => { if (n[i]) pairs.push({o: p, n: n[i], so: sell(p)}); });
    });
    const bank = (st.bank || 0) + pairs.reduce((s, x) => s + x.so - x.n.price, 0);
    return {S, pairs, bank};
  }
  function v88ChipList(hero) {
    const m = curMgr(), C = v88ChipMoves(m); if (!C || !C.pairs.length) return;
    const g = GW_META.next, done = new Set((((lsGet(V88_WCK) || {})[m] || {})[g]) || []);
    const nm = C.S.chip === 'wc' ? 'Wildcard' : 'Free Hit';
    const row = x => `<li><label class="v88-mv${done.has(x.n.id) ? ' done' : ''}"><input type="checkbox" data-v88wc="${x.n.id}"${done.has(x.n.id) ? ' checked' : ''}>
      <span class="o"><span class="k">sai</span><span class="player-name" data-pid="${x.o.id}">${nwEsc(shortName(x.o.name))}</span><small>£${x.so.toFixed(1)}M</small></span>
      <span class="a" aria-hidden="true">→</span>
      <span class="n"><span class="k">entra</span><span class="player-name" data-pid="${x.n.id}">${nwEsc(shortName(x.n.name))}</span><small>£${x.n.price.toFixed(1)}M</small></span></label></li>`;
    const html = `<details class="v88-wc"${hero.id === 'sug-hero-t' ? ' open' : ''}><summary>As ${C.pairs.length} trocas do ${nm}, uma a uma <span class="c">${done.size ? done.size + ' de ' + C.pairs.length + ' feitas' : ''}</span></summary>
      <ol class="v88-wcl">${C.pairs.map(row).join('')}</ol>
      <p class="note">No fim ficam £${C.bank.toFixed(1)}M no banco. Marca cada troca quando a fizeres no site da FPL: é só uma lista para te orientares — a app só muda o teu plantel quando registares o que fizeste ou depois do deadline.</p></details>`;
    const after = hero.querySelector('.v85-hero') || hero.querySelector('.sh-rows');
    if (after) after.insertAdjacentHTML('afterend', html);
  }
  document.addEventListener('change', ev => {
    const c = ev.target.closest('[data-v88wc]'); if (!c) return;
    const m = curMgr(), g = GW_META.next, all = lsGet(V88_WCK) || {}, M = all[m] || (all[m] = {}), L = new Set(M[g] || []), id = +c.dataset.v88wc;
    if (c.checked) L.add(id); else L.delete(id);
    M[g] = [...L]; lsSet(V88_WCK, all);
    document.querySelectorAll(`[data-v88wc="${id}"]`).forEach(x => { x.checked = c.checked; const l = x.closest('.v88-mv'); if (l) l.classList.toggle('done', c.checked); });
    const C = v88ChipMoves(m), n = C ? C.pairs.filter(x => L.has(x.n.id)).length : 0;
    document.querySelectorAll('.v88-wc .c').forEach(s => { s.textContent = n && C ? `${n} de ${C.pairs.length} feitas` : ''; });
  });

  // ---------- cartão da jornada: contagem do deadline e a lista do chip ----------
  function v88Left() {
    const ms = Date.parse(GW_META.deadline) - Date.now(); if (!(ms > 0)) return null;
    const d = Math.floor(ms / 864e5), h = Math.floor(ms % 864e5 / 36e5), mi = Math.floor(ms % 36e5 / 6e4);
    return {txt: d ? `faltam ${d} d ${h} h` : h ? `faltam ${h} h ${mi} min` : `faltam ${mi} min`, urg: ms < 864e5};
  }
  function v88Countdown() {
    const L = v88Left();
    document.querySelectorAll('.v88-dl').forEach(s => { if (!L) { s.remove(); return; } s.textContent = L.txt; s.classList.toggle('urg', L.urg); });
  }
  function v88Hero() {
    const L = v88Left();
    document.querySelectorAll('.sug-hero').forEach(hero => {
      const eye = hero.querySelector('.sh-eye');
      if (eye && L && !eye.querySelector('.v88-dl')) eye.insertAdjacentHTML('beforeend', ` <span class="v88-dl${L.urg ? ' urg' : ''}">${L.txt}</span>`);
      if (!hero.querySelector('.v88-wc')) { try { v88ChipList(hero); } catch (e) { console.error(e); } }
    });
  }
  var v88RSH = renderSugHero;
  renderSugHero = function () { v88RSH(); try { v88Hero(); } catch (e) { console.error(e); } };
  setInterval(v88Countdown, 30000);

  // ---------- dados que não chegaram ----------
  var V88_FAIL_NM = {live: 'classificação, plantéis e preços', rivals: 'equipas e previsões dos rivais', aovivo: 'pontos ao vivo'};
  function v88Fail(k) {
    const S = window.V88 || (window.V88 = {fail: {}, ok: {}});
    S.fail[k] = true; v88Banner();
  }
  function v88Ok(k) {
    const S = window.V88 || (window.V88 = {fail: {}, ok: {}});
    delete S.fail[k]; S.ok[k] = Date.now(); v88Banner();
  }
  function v88Banner() {
    const S = window.V88 || {fail: {}}, ks = Object.keys(S.fail || {}), main = document.querySelector('.main'); if (!main) return;
    let el = document.getElementById('v88-fail');
    if (!ks.length) { if (el) el.hidden = true; return; }
    if (!el) { main.insertAdjacentHTML('afterbegin', '<div class="v88-fail" id="v88-fail" role="alert"></div>'); el = document.getElementById('v88-fail'); }
    el.hidden = false;
    el.innerHTML = `<i class="ic87 i-alerta" aria-hidden="true"></i><span><b>Não consegui ir buscar os dados mais recentes</b> (${ks.map(k => V88_FAIL_NM[k] || k).join(', ')}). Estás a ver os de ${nwEsc(GW_META.dataDate)}.</span><button type="button" class="btn small" data-v88retry>Tentar de novo</button>`;
  }
  document.addEventListener('click', async ev => {
    const b = ev.target.closest('[data-v88retry]'); if (!b) return;
    b.disabled = true; b.textContent = 'A tentar…';
    const S = window.V88 || {fail: {}}, ks = Object.keys(S.fail || {});
    try { await Promise.all(ks.map(k => (k === 'live' ? loadLive() : k === 'rivals' ? loadRivals() : loadAoVivo()))); } catch (e) {}
    const n = document.querySelector('[data-v88retry]'); if (n) { n.disabled = false; n.textContent = 'Tentar de novo'; }
  });

  // ---------- Acerto: o número que a app mostrava, não o do modelo antigo ----------
  // lab/advice.json → gws[g].eps = pontos esperados da app (epAt) de cada jogador antes do deadline
  function v88PredFix() {
    const A = V88.adv || {}; let n = 0;
    const byName = {}; FULL_POOL.forEach(p => { (byName[p.name] = byName[p.name] || []).push(p.id); });
    PRED_LOG.forEach(entry => {
      const E = A[entry.gw]; if (!E || !E.eps) return;
      Object.values(entry.teams || {}).forEach(rows => rows.forEach(r => {
        const id = r.id != null ? r.id : ((byName[r.n] || []).length === 1 ? byName[r.n][0] : null);
        if (id == null || E.eps[id] == null) return;
        if (r.ep0 == null) r.ep0 = r.ep;
        r.ep = +E.eps[id]; n++;
      }));
      entry.v88 = true;
    });
    return n;
  }
  async function v88LoadAdvice() {
    const inj = window.__LAB_DATA;
    let ad = inj && inj.advice ? inj.advice : null;
    if (!ad && /^https?:$/.test(location.protocol) && (/github\.io$/.test(location.hostname) || new URLSearchParams(location.search).has('live'))) {
      try { const r = await fetch('lab/advice.json?t=' + Date.now(), {cache: 'no-store'}); if (r.ok) ad = await r.json(); } catch (e) {}
    }
    if (!ad || !ad.gws) return;
    V88.adv = ad.gws;
    if (v88PredFix()) { try { renderPredictions('bruno'); renderPredictions('marco'); renderModelEval(); } catch (e) { console.error(e); } }
  }

  // ---------- trocar de gestor: o placar do H2H e o Frente a frente também mudam ----------
  var v88RFM = refreshForManager;
  refreshForManager = function () {
    const x = v88RFM.apply(this, arguments);
    try { if (document.getElementById('v74-placar')) v74Placar(); } catch (e) { console.error(e); }
    try { if (typeof v76Refresh === 'function') v76Refresh(); } catch (e) { console.error(e); }
    return x;
  };
  var V88_READY = true;
  try { renderSugHero(); } catch (e) { console.error(e); }
  try { renderPitch(); } catch (e) { console.error(e); }
  try { v87EpHero(); } catch (e) { console.error(e); }
  try { if (typeof renderGlance2 === 'function') renderGlance2(); lazyRender('semana/capitao', renderCapH2H); } catch (e) { console.error(e); }
  try { if (typeof DUELO_READY !== 'undefined' && DUELO_READY) duelRefresh(); } catch (e) { console.error(e); }
  try { renderPredictions('bruno'); renderPredictions('marco'); } catch (e) { console.error(e); }
  v88LoadAdvice();

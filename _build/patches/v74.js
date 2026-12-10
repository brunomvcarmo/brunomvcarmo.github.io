  // ===================================================================
  // V74 (10 dez 2026): mais interativa — cartão da jornada com progresso e «Confirmar capitão» (ao vivo depois do
  // deadline); folha curta ao tocar num jogador; setas ▲▼ desde ontem; placar do H2H e distância na classificação;
  // deslizar entre separadores e puxar para atualizar; arrastar jogadores no Onze; tabela de pontos esperados.
  // Guardado: 'fpl-confirma' {bruno: {"15": {cap, chip}}} e 'fpl-onze' {bruno: {"15": {xi: [11 ids]}}} (nuvem, 'mgr');
  // 'fpl-v74-snap' (fotografia diária por aparelho para as setas). Nada disto mexe no SQUAD_STATE (sexta lição).
  // ===================================================================
  var V74 = {pick: null, drag: null, inPitch: false, upd: Date.now(), prev: null, noClick: 0};
  var V74_CF = 'fpl-confirma', V74_XI = 'fpl-onze', V74_SNAP = 'fpl-v74-snap';
  function v74Get(k) { try { const o = JSON.parse(localStorage.getItem(k) || 'null'); return o && typeof o === 'object' && !Array.isArray(o) ? o : {}; } catch (e) { return {}; } }
  function v74Of(k, m, g) { return (v74Get(k)[m] || {})[g] || null; }
  function v74Put(k, m, g, v) {
    const o = v74Get(k); o[m] = o[m] && typeof o[m] === 'object' ? o[m] : {};
    if (v == null) delete o[m][g]; else o[m][g] = Object.assign({}, v, {t: Date.now()});
    try { localStorage.setItem(k, JSON.stringify(o)); } catch (e) {}
  }
  function v74Passed() { return Date.now() >= Date.parse(GW_META.deadline); }
  function v74Toast(html, ms) {
    let t = document.getElementById('v74-toast');
    if (!t) { document.body.insertAdjacentHTML('beforeend', '<div class="v74-toast" id="v74-toast" role="status" aria-live="polite" hidden></div>'); t = document.getElementById('v74-toast'); }
    t.innerHTML = html; t.hidden = false; t.classList.remove('on'); void t.offsetWidth; t.classList.add('on');
    clearTimeout(V74.tt); V74.tt = setTimeout(() => { t.classList.remove('on'); setTimeout(() => { t.hidden = true; }, 250); }, ms || 3800);
  }
  const v74Nm = p => nwEsc(shortName(p.name));

  // ---------- 3. setas desde ontem: uma fotografia por dia (pontos esperados, preços, posição na liga) ----------
  function v74Day() { try { return new Date().toLocaleDateString('sv-SE', {timeZone: 'Europe/Lisbon'}); } catch (e) { return new Date().toISOString().slice(0, 10); } }
  function v74SnapNow() {
    const ep = {}, pr = {};
    Object.values(FULL_POOL_BY_ID).forEach(p => { if (!p) return; const e = epAt(p, 0); if (e >= 0.3) ep[p.id] = Math.round(e * 10) / 10; pr[p.id] = p.price; });
    const rk = {}; ['bruno', 'marco'].forEach(m => { try { const r = v73Rank(m); if (r) rk[m] = r.rank; } catch (e) {} });
    return {day: v74Day(), gw: GW_META.next, ep, pr, rk};
  }
  function v74Snap() {
    const S = v74Get(V74_SNAP), now = v74SnapNow();
    if (S.cur && S.cur.day && S.cur.day !== now.day) S.prev = S.cur;
    S.cur = now; try { localStorage.setItem(V74_SNAP, JSON.stringify(S)); } catch (e) {}
    V74.prev = S.prev && S.prev.day !== now.day ? S.prev : null;
  }
  function v74dEp(p) { const P = V74.prev; if (!P || P.gw !== GW_META.next || !P.ep) return 0; return Math.round((epAt(p, 0) - (P.ep[p.id] || 0)) * 10) / 10; }
  function v74dPr(p) { const P = V74.prev; if (!P || !P.pr || P.pr[p.id] == null) return 0; return Math.round((p.price - P.pr[p.id]) * 10) / 10; }
  function v74Arr(d, txt, min) { if (!d || Math.abs(d) < (min || 0.1)) return ''; return `<span class="v74-d ${d > 0 ? 'up' : 'dn'}" title="desde ontem">${d > 0 ? '▲' : '▼'}${txt || ''}</span>`; }
  // contexto de um número: onde fica este jogador no teu plantel (ou entre os da posição)
  function v74Ctx(p, sq) {
    const v = x => epAt(x, 0);
    if (sq.some(x => x.id === p.id)) { const i = sq.slice().sort((a, b) => v(b) - v(a)).findIndex(x => x.id === p.id); return i === 0 ? 'o melhor do teu plantel' : `${i + 1}.º do teu plantel`; }
    const i = Object.values(FULL_POOL_BY_ID).filter(x => x && x.cls === p.cls).sort((a, b) => v(b) - v(a)).findIndex(x => x.id === p.id);
    return i >= 0 && i < 20 ? (i === 0 ? `o melhor ${({gk: 'guarda-redes', def: 'defesa', mid: 'médio', fwd: 'avançado'})[p.cls]} da jornada` : `${i + 1}.º entre os ${({gk: 'guarda-redes', def: 'defesas', mid: 'médios', fwd: 'avançados'})[p.cls]}`) : '';
  }
  var v74PT = pitchToken;
  pitchToken = function (p, gi, opts) {
    const h = v74PT(p, gi, opts); if (gi !== 0 || !p) return h;
    const d = v74dEp(p); if (Math.abs(d) < 0.3) return h;
    return h.replace(/<\/button>\s*$/, `<span class="v74-pd ${d > 0 ? 'up' : 'dn'}" title="pontos esperados desde ontem: ${d > 0 ? '+' : ''}${f1(d)}">${d > 0 ? '▲' : '▼'}</span></button>`);
  };
  function v74TopArrow() {
    const sub = document.getElementById('topa-sub'), P = V74.prev; if (!sub || !P || !P.rk) return;
    const m = curMgr(), r = v73Rank(m); if (!r || P.rk[m] == null) return;
    const d = P.rk[m] - r.rank; if (!d) return;
    sub.insertAdjacentHTML('beforeend', ` <span class="v74-d ${d > 0 ? 'up' : 'dn'}" title="desde ontem">${d > 0 ? '▲' : '▼'}${Math.abs(d)}</span>`);
  }

  // ---------- 1. cartão da jornada: progresso, «Confirmar capitão» e, depois do deadline, ao vivo ----------
  function v74Sug(m) {
    const M = SUGGESTED_MOVES[m] || {}, sq = squadOf(m).filter(Boolean), mv0 = M.transfers || [], mv = mv0.filter(x => sq.some(p => p.id === x.out));
    const cp = (typeof chipPlanFor === 'function' ? chipPlanFor(m) : CHIP_PLAN)[GW_META.next] || {};
    const chipK = (cp.chip === 'fh' || cp.chip === 'wc') && !cp.used && Array.isArray(M[cp.chip]) ? cp.chip : null;
    const fh = chipK ? M[chipK].map(id => FULL_POOL_BY_ID[id]).filter(Boolean) : null;
    const team = fh && fh.length === 15 ? fh : applyMoves(sq, mv), X = v74PX(team, 0);
    const cap = (M.cap && FULL_POOL_BY_ID[M.cap]) || X.cap;
    return {sq, mv, done: mv0.length && !mv.length, cp, chipK, team, X, cap};
  }
  function v74Hero() {
    const el = document.getElementById('sug-hero'); if (!el) return;
    const m = curMgr(), g = GW_META.next;
    if (v74Passed()) { v74HeroLive(el, m); return; }
    if (el.hidden || !el.querySelector('.sh-eye')) return;
    const S = v74Sug(m), st = SQUAD_STATE[m] || {}, cf = v74Of(V74_CF, m, g) || {};
    const capC = cf.cap && FULL_POOL_BY_ID[cf.cap] && S.sq.concat(S.team).some(p => p.id === cf.cap) ? FULL_POOL_BY_ID[cf.cap] : null;
    const chipName = S.cp.chip && !S.cp.used ? CHIP_NAMES[S.cp.chip] : null;
    const steps = [];
    if (!S.chipK) steps.push(S.mv.length ? {ok: false, t: S.mv.length === 1 ? 'Troca por fazer' : `${S.mv.length} trocas por fazer`}
      : {ok: true, t: S.done || !st.ft ? 'Troca feita' : 'Grátis guardada' + (st.ft > 1 ? 's' : '')});
    steps.push(capC ? {ok: true, t: `Capitão ${v74Nm(capC)}${capC.id !== S.cap.id ? ` <small>(app: ${v74Nm(S.cap)})</small>` : ''}`} : {ok: false, t: 'Capitão por confirmar'});
    steps.push(chipName ? (cf.chip === S.cp.chip ? {ok: true, t: `${chipName} ativado`} : {ok: false, t: `${chipName} por ativar`}) : {ok: true, t: 'Sem chip'});
    const nOk = steps.filter(s => s.ok).length;
    const prog = `<div class="v74-prog" role="group" aria-label="Esta jornada: ${nOk} de ${steps.length} feitos"><div class="v74-bar"><i style="width:${Math.round(nOk / steps.length * 100)}%"></i></div>
      <div class="v74-steps">${steps.map(s => `<span class="v74-st${s.ok ? ' ok' : ''}"><b aria-hidden="true">${s.ok ? '✓' : '○'}</b>${s.t}</span>`).join('')}</div></div>`;
    const old = el.querySelector('.v74-prog'); if (old) old.remove();
    const h2 = el.querySelector('h2'); if (h2) h2.insertAdjacentHTML('afterend', prog);
    // contexto do capitão sugerido: «o melhor do teu plantel» e a seta desde ontem
    el.querySelectorAll('.sh-row').forEach(r => {
      const k = r.querySelector('.sh-k'); if (!k || k.textContent.trim() !== 'Capitão') return;
      const ep = r.querySelector('.sh-p .ep'); if (!ep || ep.querySelector('.v74-c')) return;
      const c = v74Ctx(S.cap, S.X.xi); ep.insertAdjacentHTML('beforeend', `${v74Arr(v74dEp(S.cap), '', 0.3)}${c ? `<span class="v74-c"> · ${c.replace('do teu plantel', 'do onze')}</span>` : ''}`);
    });
    // «Ver o onze» passa a «Confirmar <capitão> (C)»
    const acts = el.querySelector('.sh-acts'), onze = acts && acts.querySelector('[data-goto-sub="onze"]');
    if (acts) {
      acts.querySelectorAll('.v74-b').forEach(b => b.remove());
      const primary = !acts.querySelector('.btn.primary');
      const capBtn = capC ? `<button type="button" class="btn v74-b" data-v74go="semana/onze">✓ ${v74Nm(capC)} (C) · Ver o onze</button>`
        : `<button type="button" class="btn v74-b${primary ? ' primary' : ''}" data-v74cap="${S.cap.id}">Confirmar ${v74Nm(S.cap)} (C)</button>`;
      if (onze) onze.insertAdjacentHTML('beforebegin', capBtn); else acts.insertAdjacentHTML('afterbegin', capBtn);
      if (onze) onze.remove();
      if (chipName && cf.chip !== S.cp.chip) acts.insertAdjacentHTML('beforeend', `<button type="button" class="btn v74-b" data-v74chip="${S.cp.chip}">Já ativei o ${chipName}</button>`);
    }
  }
  function v74HeroLive(el, m) {
    const d = AV.d, g = GW_META.next;
    let t = null; if (d && d.event === g) { try { t = avTeam(CMP_ENTRY[m]); } catch (e) { t = null; } }
    el.hidden = false;
    if (!t) {
      el.innerHTML = `<div class="sh-eye">J${g} · o deadline já passou</div><h2>A jornada está quase a começar</h2>
        <p class="v74-lt">Os pontos ao vivo aparecem aqui assim que os jogos começarem (atualizam de 15 em 15 minutos).</p>
        <div class="sh-acts"><button type="button" class="btn primary" data-v74go="jogos/aovivo">Ao vivo</button><button type="button" class="btn" data-v74go="jogos/jornada">Jogos</button></div>`;
      return;
    }
    const live = avIsLive(), fin = !!d.finished, cap = t.active || t.cap, total = t.count.length;
    const left = t.toPlay, now = t.playing;
    el.innerHTML = `<div class="sh-eye">J${g} ${fin ? '· acabou' : live ? '· a decorrer' : '· em curso'}${m === 'marco' ? ' · Xarola Team' : ''}</div>
      <div class="v74-live"><span class="sh-big">${t.net}</span><span>pts${t.cost ? ` <small>(−${t.cost} de hits)</small>` : ''}</span></div>
      <div class="v74-bar"><i style="width:${Math.round((total - left - now) / Math.max(1, total) * 100)}%"></i></div>
      <div class="sh-rows">
        <div class="sh-row"><span class="sh-k">Capitão</span><span class="sh-v">${cap ? `<button type="button" class="sh-p" data-pid="${cap.id}">${shirtSvg(cap.team, cap.cls)}<span><span class="nm">${nwEsc(cap.name)}</span><br><span class="ep">${(cap.pts + cap.bp) * (cap.x || t.capMult)} pts (${t.capMult === 3 ? 'TC' : 'C'})</span></span></button>` : '—'}</span></div>
        <div class="sh-row"><span class="sh-k">Faltam</span><span class="sh-v"><b>${fin || (!left && !now) ? 'Já jogaram todos' : `${left} por jogar${now ? ` · ${now} a jogar` : ''}`}</b></span></div>
      </div>
      <div class="sh-acts"><button type="button" class="btn primary" data-v74go="jogos/aovivo">Ver ao vivo</button><button type="button" class="btn" data-v74go="competicao/duelo">Duelo</button></div>`;
  }
  var v74RSH = renderSugHero;
  renderSugHero = function () { v74RSH(); try { v74Hero(); } catch (e) { console.error(e); } };
  function v74SetCap(id) {
    const m = curMgr(), g = GW_META.next, p = FULL_POOL_BY_ID[id]; if (!p || v74Passed()) return;
    const cf = Object.assign({}, v74Of(V74_CF, m, g) || {}); cf.cap = id; v74Put(V74_CF, m, g, cf);
    const r = v74Lineup(m), bench = r && !r.xi.some(x => x.id === id);
    v74Toast(`<b>Capitão: ${v74Nm(p)} ✓</b><br>${bench ? 'Atenção: está no banco no teu onze. ' : ''}Põe-no também como capitão no site da FPL — a app não mexe no site.`);
    v74Refresh(true);
  }

  // ---------- 2. folha curta do jogador (Ver mais = a ficha completa) ----------
  function v74Sheet(id, from) {
    const p = FULL_POOL_BY_ID[id]; if (!p) return;
    let s = document.getElementById('v74-ps');
    if (!s) {
      document.body.insertAdjacentHTML('beforeend', '<div class="tsheet v74-ps" id="v74-ps" hidden><div class="tsheet-bg" data-v74ps="close"></div><div class="v74-psbox" role="dialog" aria-modal="true" aria-labelledby="v74-ps-t" tabindex="-1"></div></div>');
      s = document.getElementById('v74-ps');
    }
    const m = curMgr(), sq = squadOf(m).filter(Boolean), mine = sq.some(x => x.id === id), g = HZ[0], fx = fxLabel(p, g), e = epAt(p, 0);
    const [stTxt, stCls] = STATUS_TXT[p.status] || ['', 'alt'];
    const cf = v74Of(V74_CF, m, GW_META.next) || {}, isCap = cf.cap === id, open = !v74Passed();
    const onPitch = open && v64PartVisible('semana/onze') === true && v74PitchSquad(m).some(x => x.id === id);
    const ctx = v74Ctx(p, sq), dP = v74dPr(p);
    s.querySelector('.v74-psbox').innerHTML = `
      <div class="v74-grab" aria-hidden="true"></div>
      <div class="v74-ps-h">${shirtSvg(p.team, p.cls)}<div><h2 id="v74-ps-t">${nwEsc(p.name)}</h2>
        <div class="note">${nwEsc(TEAMS[p.team])} · ${POS_LONG[p.cls]} · <b>£${p.price.toFixed(1)}M</b>${v74Arr(dP, '£' + Math.abs(dP).toFixed(1))}</div></div>
        <button type="button" class="v74-x" data-v74ps="close" aria-label="Fechar">×</button></div>
      <div class="v74-ps-k">
        <div><span class="l">Próximo · J${g}</span><b class="fx" style="background:var(--fdr-${fx.d});color:var(--fdr-${fx.d}-ink)">${fx.txt}</b></div>
        <div><span class="l">Pts esperados</span><b>${f1(e)}${v74Arr(v74dEp(p), '', 0.3)}</b>${ctx ? `<span class="c">${ctx}</span>` : ''}</div>
        <div><span class="l">Pts na época</span><b>${p.total}</b><span class="c">${(p.own || 0).toFixed(1)}% na FPL</span></div>
      </div>
      ${(p.status && p.status !== 'a') || mine ? `<div class="v74-ps-tags">${p.status && p.status !== 'a' ? `<span class="status-chip ${stCls}">${stTxt}${p.status === 'd' && p.chance != null ? ' ' + p.chance + '%' : ''}</span>` : ''}${mine ? `<span class="status-chip insquad">No ${m === 'marco' ? 'plantel do Marco' : 'teu plantel'}</span>` : ''}${isCap ? '<span class="status-chip watch">O teu capitão</span>' : ''}</div>` : ''}
      ${p.news ? `<p class="note" style="margin:0">${nwEsc(p.news)}</p>` : ''}
      <div class="v74-ps-a">
        ${mine ? `<button type="button" class="btn" data-act="subs" data-id="${id}">Trocar</button>` : `<button type="button" class="btn" data-act="plan" data-id="${id}">Pôr no plano</button>`}
        ${mine && open ? `<button type="button" class="btn${isCap ? ' on' : ''}" data-v74cap="${id}" aria-pressed="${isCap}">${isCap ? '✓ Capitão' : 'Capitão'}</button>` : ''}
        ${onPitch ? `<button type="button" class="btn" data-v74swap="${id}">Mudar no onze</button>` : ''}
        <button type="button" class="btn" data-act="cmp" data-id="${id}">Comparar</button>
        <button type="button" class="btn primary" data-v74more="${id}">Ver mais</button>
      </div>`;
    V74.psFrom = from || document.activeElement; V74.psId = id;
    s.hidden = false; s.querySelector('.v74-psbox').focus();
  }
  function v74SheetClose(keepFocus) {
    const s = document.getElementById('v74-ps'); if (!s || s.hidden) return;
    s.hidden = true; if (!keepFocus && V74.psFrom && V74.psFrom.focus) try { V74.psFrom.focus(); } catch (e) {}
  }
  var v74OP = openPlayer;
  openPlayer = function (id, from, full) { if (full) { v74SheetClose(true); return v74OP(id, from); } v74Sheet(id, from); };
  var v74CP = closePlayer;
  closePlayer = function () { v74SheetClose(true); v74CP(); };

  // ---------- 7. arrastar jogadores entre o banco e o onze ----------
  function v74PitchSquad(m) {
    const cur = squadOf(m).filter(Boolean), mv = (SUGGESTED_MOVES[m] || {}).transfers || [];
    return PITCH_MODE[m] === 'sug' ? applyMoves(cur, mv) : cur;
  }
  function v74FormOk(xi) { const n = c => xi.filter(p => p.cls === c).length; return xi.length === 11 && n('gk') === 1 && n('def') >= 3 && n('mid') >= 2 && n('fwd') >= 1; }
  function v74Custom(players, r0) {
    if (!r0 || r0.real || players.length !== 15) return null;
    const m = curMgr(), g = GW_META.next, X = v74Of(V74_XI, m, g), cf = v74Of(V74_CF, m, g) || {};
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
  }
  var v74PX = pickXi;
  pickXi = function (players, gi) { const r = v74PX(players, gi); if (V74.inPitch && gi === 0) { try { return v74Custom(players, r) || r; } catch (e) { console.error(e); } } return r; };
  function v74Lineup(m) { const sq = v74PitchSquad(m), r0 = v74PX(sq, 0); let r = null; try { r = v74Custom(sq, r0); } catch (e) {} return {r0, r: r || r0, xi: (r || r0).xi, custom: !!(r && r.custom), sq}; }
  var v74RP = renderPitch;
  renderPitch = function () {
    V74.inPitch = true; try { v74RP(); } finally { V74.inPitch = false; }
    try { v74PitchUi(); } catch (e) { console.error(e); }
  };
  function v74PitchUi() {
    const root = document.getElementById('pitch-root'); if (!root || !root.querySelector('.pitch')) return;
    v74DragInit(root);
    const m = curMgr(), L = v74Lineup(m); if (L.r0.real || v74Passed()) return;
    const pk = V74.pick && FULL_POOL_BY_ID[V74.pick];
    root.insertAdjacentHTML('afterbegin', `<div class="v74-pbar${pk ? ' pick' : ''}">${pk
      ? `<span>Toca no jogador que troca com o <b>${v74Nm(pk)}</b>.</span><button type="button" class="btn small" data-v74cancel>Cancelar</button>`
      : `<span><b>Arrasta</b> um jogador do banco para cima de um titular (no telemóvel: carrega uns instantes e arrasta).</span>${L.custom || L.r.capMine ? '<button type="button" class="btn small" data-v74reset>Repor o onze da app</button>' : ''}`}</div>
      ${L.custom ? `<p class="note v74-pnote">Onze escolhido por ti: <b>${f1(L.r.total)}</b> pts esperados (o da app: ${f1(L.r0.total)}, ${sgn(L.r.total - L.r0.total)}). Muda também no site da FPL.</p>` : ''}`);
    if (pk) { const t = root.querySelector(`.pp[data-pid="${pk.id}"]`); if (t) t.classList.add('v74-pick'); }
  }
  function v74Swap(a, b) {
    V74.pick = null;
    const m = curMgr(), L = v74Lineup(m), inXi = new Set(L.xi.map(p => p.id)), A = FULL_POOL_BY_ID[a], B = FULL_POOL_BY_ID[b];
    if (!A || !B || a === b) { renderPitch(); return; }
    if (inXi.has(a) === inXi.has(b)) { renderPitch(); v74Toast(inXi.has(a) ? 'Os dois já jogam. Arrasta um do <b>banco</b> para cima de um titular (ou o contrário).' : 'Os dois estão no banco. A ordem do banco é escolhida sozinha, a pensar nas substituições automáticas.'); return; }
    const out = inXi.has(a) ? A : B, inn = inXi.has(a) ? B : A;
    if ((out.cls === 'gk') !== (inn.cls === 'gk')) { renderPitch(); v74Toast('Guarda-redes só troca com guarda-redes.'); return; }
    const xi = L.xi.filter(p => p.id !== out.id).concat(inn), n = c => xi.filter(p => p.cls === c).length;
    if (!v74FormOk(xi)) { renderPitch(); v74Toast(`Assim ficavas com ${n('def')} defesas, ${n('mid')} médios e ${n('fwd')} avançados — a FPL pede pelo menos 3, 2 e 1.`); return; }
    const same = xi.every(p => L.r0.xi.some(q => q.id === p.id));
    v74Put(V74_XI, m, GW_META.next, same ? null : {xi: xi.map(p => p.id)});
    renderPitch();
    const L2 = v74Lineup(m);
    v74Toast(`<b>${v74Nm(inn)}</b> entra, <b>${v74Nm(out)}</b> vai para o banco · ${f1(L2.r.total)} pts esperados (${sgn(L2.r.total - L2.r0.total)} face ao onze da app).`);
    try { if (typeof SH_READY !== 'undefined' && SH_READY) renderSugHero(); } catch (e) {}
  }
  function v74DragInit(root) {
    if (root._v74) return; root._v74 = 1;
    let st = null, ghost = null, over = null;
    const locked = () => v74Passed() || !root.querySelector('.v74-pbar');
    const clean = () => { if (st && st.timer) clearTimeout(st.timer); if (ghost) ghost.remove(); ghost = null; if (over) over.classList.remove('v74-over'); over = null;
      root.querySelectorAll('.v74-src').forEach(x => x.classList.remove('v74-src')); document.body.classList.remove('v74-dragging'); st = null; V74.drag = null; };
    const begin = () => {
      if (!st) return; st.on = true; V74.drag = st;
      const r = st.tok.getBoundingClientRect(); ghost = st.tok.cloneNode(true); ghost.className = 'pp v74-ghost'; ghost.removeAttribute('data-pid');
      ghost.style.width = r.width + 'px'; ghost.style.left = '0px'; ghost.style.top = '0px'; document.body.appendChild(ghost);
      st.ox = st.x - r.left; st.oy = st.y - r.top; place(st.x, st.y);
      st.tok.classList.add('v74-src'); document.body.classList.add('v74-dragging'); try { navigator.vibrate && navigator.vibrate(12); } catch (e) {}
    };
    const place = (x, y) => { if (ghost) ghost.style.transform = `translate(${x - st.ox}px, ${y - st.oy}px) scale(1.08)`; };
    const move = (x, y, ev) => {
      if (!st) return;
      if (!st.on) { if (Math.hypot(x - st.x, y - st.y) > 8) { if (st.touch) { clean(); return; } begin(); } else return; }
      if (ev.cancelable) ev.preventDefault(); place(x, y);
      const t = document.elementFromPoint(x, y), tok = t && t.closest('#pitch-root .pp');
      if (over && over !== tok) over.classList.remove('v74-over');
      over = tok && tok !== st.tok ? tok : null; if (over) over.classList.add('v74-over');
    };
    const end = () => { if (!st) return; const s = st, o = over; const on = s.on; clean(); if (on) { V74.noClick = Date.now(); if (o) v74Swap(s.id, +o.dataset.pid); } };
    const start = (x, y, target, touch) => {
      const tok = target.closest && target.closest('.pp'); if (!tok || !root.contains(tok) || locked()) return;
      st = {x, y, tok, id: +tok.dataset.pid, on: false, touch};
      if (touch) st.timer = setTimeout(() => { if (st && !st.on) begin(); }, 280);
    };
    root.addEventListener('mousedown', ev => { if (ev.button === 0) start(ev.clientX, ev.clientY, ev.target, false); });
    window.addEventListener('mousemove', ev => { if (st) move(ev.clientX, ev.clientY, ev); });
    window.addEventListener('mouseup', () => end());
    root.addEventListener('touchstart', ev => { if (ev.touches.length === 1) start(ev.touches[0].clientX, ev.touches[0].clientY, ev.target, true); }, {passive: true});
    window.addEventListener('touchmove', ev => { if (st && ev.touches.length === 1) move(ev.touches[0].clientX, ev.touches[0].clientY, ev); }, {passive: false});
    window.addEventListener('touchend', () => end());
    window.addEventListener('touchcancel', () => clean());
    root.addEventListener('contextmenu', ev => { if (ev.target.closest('.pp')) ev.preventDefault(); });
  }

  // ---------- 5. Rivais: placar do H2H e distância para ti na classificação ----------
  function v74Gaps() {
    const body = document.getElementById('liga-standings-body'); if (!body) return;
    const rows = body.querySelectorAll('tbody tr'), m = curMgr(), me = LEAGUE_STANDINGS.find(r => m === 'marco' ? r.marco : r.mine);
    if (!rows.length || !me) return;
    const mx = Math.max(1, ...LEAGUE_STANDINGS.map(r => Math.abs(r.pts - me.pts)));
    rows.forEach((tr, i) => {
      const r = LEAGUE_STANDINGS[i], td = tr.children[1]; if (!r || !td) return;
      const o = td.querySelector('.v74-gap'); if (o) o.remove();
      const d = r.pts - me.pts, w = (Math.sqrt(Math.abs(d) / mx) * 50).toFixed(1);
      td.insertAdjacentHTML('beforeend', `<span class="v74-gap ${r === me ? 'me' : d > 0 ? 'ahead' : 'behind'}"><span class="v74-gbar" aria-hidden="true">${r === me ? '' : `<i style="${d >= 0 ? 'left' : 'right'}:50%;width:${w}%"></i>`}</span><span class="v74-gt">${r === me ? 'tu' : d > 0 ? `+${d} à frente` : d < 0 ? `−${-d} atrás` : 'empatado'}</span></span>`);
    });
  }
  var v74RL = renderLiga;
  renderLiga = function () { v74RL(); try { v74Gaps(); } catch (e) { console.error(e); } };
  function v74Placar() {
    let el = document.getElementById('v74-placar');
    if (!el) { const a = document.getElementById('liga-stats'); if (!a) return; a.insertAdjacentHTML('beforebegin', '<section class="card v74-placar" id="v74-placar" hidden></section>'); el = document.getElementById('v74-placar'); }
    const m = curMgr(), oe = h2hOppEntry(m), O = oe && LEAGUE_SQUADS[oe]; if (!O) { el.hidden = true; return; }
    const g = GW_META.next, opN = nwEsc(String(O.m || O.tn || 'Adversário').split(' ')[0]), meN = m === 'marco' ? 'Marco' : 'Bruno';
    let a = null, b = null, eye = '', below = '';
    if (v74Passed() && AV.d && AV.d.event === g) {
      try { const A = avTeam(CMP_ENTRY[m]), B = avTeam(oe); if (A && B) { a = A.net; b = B.net; eye = `H2H · J${g} · ${AV.d.finished ? 'final' : 'ao vivo'}`;
        below = `<p class="note v74-pl-n">${AV.d.finished ? (a > b ? 'Ganhaste' : a < b ? 'Perdeste' : 'Empate') : `${A.toPlay + A.playing} teus ainda por jogar · ${B.toPlay + B.playing} dele`}</p>`; } } catch (e) {}
    }
    if (a == null) {
      let D = null; try { D = capH2HData(); } catch (e) { D = null; }
      if (!D) { el.hidden = true; return; }
      const r = D.res[D.best][D.likely];
      a = f1(D.myMean + epAt(D.myCaps[D.best], 0)); b = f1(D.opMean + epAt(D.oppCaps[D.likely].p, 0)); eye = `H2H · J${g} · pontos esperados`;
      below = `<div class="winbar"><span class="w" style="width:${r.pw * 100}%"></span><span class="d" style="width:${r.pd * 100}%"></span><span class="l" style="width:${r.pl * 100}%"></span></div>
        <div class="winlbl"><span>Ganhas ${pctR(r.pw)}</span><span>Empate ${pctR(r.pd)}</span><span>Perdes ${pctR(r.pl)}</span></div>`;
    }
    el.hidden = false;
    el.innerHTML = `<div class="v74-pl-eye">${eye}</div>
      <div class="v74-pl"><div class="s me"><span class="n">${meN}</span><b>${a}</b></div><span class="x">–</span><div class="s op"><b>${b}</b><span class="n">${opN}</span></div></div>
      <div class="v74-pl-t"><span>${m === 'marco' ? 'Xarola Team' : 'Brunorussia FC'}</span><span>${nwEsc(O.tn || '')}</span></div>
      ${below}<button type="button" class="linklike v74-pl-go" data-v74go="competicao/h2h">Ver o confronto →</button>`;
  }

  // ---------- 6. deslizar entre separadores e puxar para atualizar ----------
  function v74Ago() {
    const s = Math.round((Date.now() - V74.upd) / 1000);
    return s < 60 ? 'Atualizado agora' : s < 3600 ? `Atualizado há ${Math.round(s / 60)} min` : `Atualizado há ${Math.round(s / 3600)} h`;
  }
  function v74SwipeTab(dir) {
    const view = document.querySelector('.view:not([hidden])'); if (!view) return;
    const tabs = subsOf(view).filter(t => !t.hidden && t.offsetParent !== null);
    const i = tabs.findIndex(t => t.getAttribute('aria-selected') === 'true'), n = tabs[i + dir];
    if (i < 0 || !n) return;
    showView(view.dataset.view, n.dataset.sub);
    view.classList.remove('v74-in-l', 'v74-in-r'); void view.offsetWidth; view.classList.add(dir > 0 ? 'v74-in-r' : 'v74-in-l');
  }
  function v74Ptr(dy, end) {
    let el = document.getElementById('v74-ptr');
    if (!el) { document.body.insertAdjacentHTML('beforeend', '<div class="v74-ptr" id="v74-ptr" role="status" aria-live="polite" hidden><span class="i" aria-hidden="true">↓</span><span class="tx"><b class="t"></b><span class="s"></span></span></div>'); el = document.getElementById('v74-ptr'); }
    const h = Math.min(96, dy * 0.5), ready = h >= 64;
    if (!end) { el.hidden = false; el.classList.toggle('ready', ready); el.style.transform = `translate(-50%, ${h - 46}px)`; el.querySelector('.t').textContent = ready ? 'Larga para atualizar' : 'Puxa para atualizar'; el.querySelector('.s').textContent = v74Ago(); return; }
    if (ready) v74Reload(); else { el.style.transform = 'translate(-50%, -60px)'; setTimeout(() => { el.hidden = true; }, 200); }
  }
  async function v74Reload() {
    const el = document.getElementById('v74-ptr'); if (V74.busy) return; V74.busy = true;
    if (el) { el.hidden = false; el.classList.add('busy'); el.style.transform = 'translate(-50%, 18px)'; el.querySelector('.t').textContent = 'A atualizar…'; el.querySelector('.s').textContent = 'dados oficiais, rivais e ao vivo'; }
    const jobs = [];
    [() => loadLive(), () => loadRivals(), () => loadAoVivo()].forEach(f => { try { jobs.push(Promise.resolve(f()).catch(() => {})); } catch (e) {} });
    await Promise.all(jobs);
    V74.upd = Date.now();
    try { v74Snap(); refreshForManager(curMgr()); } catch (e) { console.error(e); }
    if (el) { el.classList.remove('busy'); el.querySelector('.t').textContent = 'Atualizado ✓'; el.querySelector('.s').textContent = new Date().toLocaleTimeString('pt-PT', {hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Lisbon'});
      setTimeout(() => { el.style.transform = 'translate(-50%, -60px)'; setTimeout(() => { el.hidden = true; }, 200); }, 1100); }
    V74.busy = false;
  }
  (function v74Gestures() {
    let s = null;
    const mob = () => window.innerWidth <= 960;
    const blocked = el => {
      for (let n = el; n && n !== document.body && n.nodeType === 1; n = n.parentElement) {
        if (n.matches('input, textarea, select, .tsheet, #pc, [role="dialog"], #pitch-root, .v72-segwrap, .subtabs, .ept-wrap')) return true;
        if (n.scrollWidth > n.clientWidth + 4) { const ox = getComputedStyle(n).overflowX; if (ox === 'auto' || ox === 'scroll') return true; }
      }
      return false;
    };
    document.addEventListener('touchstart', ev => {
      s = null; if (!mob() || ev.touches.length !== 1 || V74.drag || document.body.classList.contains('pc-open')) return;
      const t = ev.touches[0]; s = {x: t.clientX, y: t.clientY, t: Date.now(), blk: blocked(ev.target), top: window.scrollY <= 0, pull: 0};
    }, {passive: true});
    document.addEventListener('touchmove', ev => {
      if (!s || V74.drag) return; const t = ev.touches[0], dx = t.clientX - s.x, dy = t.clientY - s.y;
      if (s.top && !s.dir && Math.hypot(dx, dy) > 10) s.dir = Math.abs(dy) > Math.abs(dx) * 1.4 && dy > 0 ? 'pull' : 'x';
      if (s.dir === 'pull' && window.scrollY <= 0) { s.pull = dy; v74Ptr(dy); }
    }, {passive: true});
    document.addEventListener('touchend', ev => {
      if (!s) return; const t = ev.changedTouches[0], dx = t.clientX - s.x, dy = t.clientY - s.y, dt = Date.now() - s.t, S = s; s = null;
      if (S.pull) { v74Ptr(S.pull, true); return; }
      if (!S.blk && !V74.drag && Math.abs(dx) > 70 && Math.abs(dx) > 2 * Math.abs(dy) && dt < 800) v74SwipeTab(dx < 0 ? 1 : -1);
    }, {passive: true});
  })();

  // ---------- 8. tabela de pontos esperados por jornada ----------
  var EPT = {g: 0, pos: 'all', mine: false, n: 30};
  function renderEpTab() {
    const el = document.getElementById('ept-root'); if (!el) return;
    const m = curMgr(), mineIds = new Set(squadOf(m).filter(Boolean).map(p => p.id));
    const sum = p => HZ.reduce((s, g, i) => s + epAt(p, i), 0);
    const val = p => EPT.g === 'sum' ? sum(p) : epAt(p, EPT.g);
    const gi = EPT.g === 'sum' ? 0 : EPT.g, gw = HZ[gi], lbl = EPT.g === 'sum' ? `J${HZ[0]}-J${HZ[HZ.length - 1]}` : `J${gw}`;
    const all = Object.values(FULL_POOL_BY_ID).filter(p => p && p.epH);
    const L = all.filter(p => (EPT.pos === 'all' || p.cls === EPT.pos) && (!EPT.mine || mineIds.has(p.id)) && (EPT.mine || val(p) > 0)).sort((a, b) => val(b) - val(a) || b.total - a.total);
    const best = ['gk', 'def', 'mid', 'fwd'].map(c => all.filter(p => p.cls === c).sort((a, b) => val(b) - val(a))[0]).filter(Boolean);
    const top = all.slice().sort((a, b) => val(b) - val(a))[0];
    const mx = Math.max(1, ...all.map(p => Math.max(...HZ.map((g, i) => epAt(p, i)))));
    const heat = v => `--h:${Math.min(1, Math.max(0, v) / mx).toFixed(2)}`;
    const chip = (k, v, t) => `<button type="button" class="btn small${EPT[k] === v ? ' primary' : ''}" data-ept="${k}" data-v="${v}" aria-pressed="${EPT[k] === v}">${t}</button>`;
    const fxShort = (p, g) => { const f = fxLabel(p, g); return `<span class="ept-fx" style="background:var(--fdr-${f.d});color:var(--fdr-${f.d}-ink)">${f.txt.replace(/ \((C|F)\)/g, ' $1')}</span>`; };
    const rows = L.slice(0, EPT.n).map((p, i) => `<tr class="${mineIds.has(p.id) ? 'mine' : ''}${i === 0 ? ' top' : ''}">
        <td class="r">${i + 1}</td>
        <td class="p"><button type="button" class="ept-p" data-pid="${p.id}">${shirtSvg(p.team, p.cls)}<span><b>${v74Nm(p)}</b><small>${SHORT(p.team)}<span class="dk"> · ${POS_SHORT[p.cls]} · £${p.price.toFixed(1)}</span> ${EPT.g === 'sum' ? '' : fxShort(p, gw)}</small></span></button></td>
        ${HZ.map((g, j) => `<td class="n${EPT.g === j ? ' on' : ''}" style="${heat(epAt(p, j))}">${f1(epAt(p, j))}${j === 0 ? v74Arr(v74dEp(p), '', 0.3) : ''}</td>`).join('')}
        <td class="n s${EPT.g === 'sum' ? ' on' : ''}">${f1(sum(p))}</td></tr>`).join('');
    el.innerHTML = `<div class="card-head"><div><h2>Pontos esperados por jornada</h2><div class="card-sub">Todos os jogadores da Premier League, do que tem mais para o que tem menos. Toca num número do topo para ordenar por essa jornada.</div></div></div>
      ${top ? `<div class="ept-best"><div class="ept-b1"><span class="l">O melhor da ${lbl}</span><button type="button" class="ept-p big" data-pid="${top.id}">${shirtSvg(top.team, top.cls)}<span><b>${nwEsc(top.name)}</b><small>${nwEsc(TEAMS[top.team])} · ${EPT.g === 'sum' ? HZ.length + ' jogos' : fxLabel(top, gw).txt}</small></span></button><span class="v">${f1(val(top))}</span></div>
        <div class="ept-bp">${best.map(p => `<button type="button" class="ept-bpi" data-pid="${p.id}"><span class="l">${({gk: 'GR', def: 'DEF', mid: 'MED', fwd: 'AV'})[p.cls]}</span>${shirtSvg(p.team, p.cls)}<b>${v74Nm(p)}</b><span class="v">${f1(val(p))}</span></button>`).join('')}</div></div>` : ''}
      <div class="ept-f" role="group" aria-label="Jornada">${HZ.map((g, i) => chip('g', i, 'J' + g)).join('')}${chip('g', 'sum', 'As ' + HZ.length)}</div>
      <div class="ept-f" role="group" aria-label="Posição">${chip('pos', 'all', 'Todos')}${chip('pos', 'gk', 'GR')}${chip('pos', 'def', 'DEF')}${chip('pos', 'mid', 'MED')}${chip('pos', 'fwd', 'AV')}<button type="button" class="btn small${EPT.mine ? ' primary' : ''}" data-ept="mine" aria-pressed="${EPT.mine}">Só os meus</button></div>
      <div class="ept-wrap"><table class="ept-tab"><thead><tr><th class="r">#</th><th class="p">Jogador · ${lbl}</th>${HZ.map((g, i) => `<th class="n"><button type="button" data-ept="g" data-v="${i}" aria-pressed="${EPT.g === i}">J${g}</button></th>`).join('')}<th class="n"><button type="button" data-ept="g" data-v="sum" aria-pressed="${EPT.g === 'sum'}">Total</button></th></tr></thead>
        <tbody>${rows || `<tr><td colspan="${HZ.length + 3}" class="note">Nenhum jogador neste filtro.</td></tr>`}</tbody></table></div>
      ${L.length > EPT.n ? `<button type="button" class="gm-more" data-ept="more">Mostrar mais (${L.length - EPT.n})</button>` : ''}
      <p class="note">Pontos esperados do modelo da app (o mesmo do onze e das trocas). Cor mais forte = mais pontos. Os teus estão a roxo, com uma risca à esquerda. ▲▼ = mudou desde ontem neste aparelho. Toca num jogador para ver mais.</p>`;
  }
  document.addEventListener('click', ev => {
    const b = ev.target.closest('[data-ept]'); if (!b || !b.closest('#ept-root')) return;
    const k = b.dataset.ept;
    if (k === 'more') EPT.n += 30;
    else if (k === 'mine') { EPT.mine = !EPT.mine; EPT.n = 30; }
    else if (k === 'g') { EPT.g = b.dataset.v === 'sum' ? 'sum' : +b.dataset.v; EPT.n = 30; }
    else if (k === 'pos') { EPT.pos = b.dataset.v; EPT.n = 30; }
    renderEpTab();
    const n = document.querySelector(`#ept-root [data-ept="${k}"]${b.dataset.v != null ? `[data-v="${b.dataset.v}"]` : ''}`); if (n && k !== 'more') n.focus();
  });

  // ---------- botões e teclas ----------
  document.addEventListener('click', ev => {
    // escolher com quem trocar (depois de «Mudar no onze»)
    if (V74.pick) {
      const t = ev.target.closest('#pitch-root .pp');
      if (t) { ev.preventDefault(); ev.stopPropagation(); v74Swap(V74.pick, +t.dataset.pid); return; }
    }
    if (Date.now() - V74.noClick < 450 && ev.target.closest('#pitch-root .pp')) { ev.preventDefault(); ev.stopPropagation(); }
  }, true);
  document.addEventListener('click', ev => {
    const t = ev.target;
    if (t.closest('[data-v74ps="close"]')) { v74SheetClose(); return; }
    const more = t.closest('[data-v74more]'); if (more) { const id = +more.dataset.v74more; v74SheetClose(true); v74OP(id, V74.psFrom); return; }
    const cap = t.closest('[data-v74cap]'); if (cap) { v74SheetClose(true); v74SetCap(+cap.dataset.v74cap); return; }
    const chip = t.closest('[data-v74chip]'); if (chip) {
      const m = curMgr(), g = GW_META.next, cf = Object.assign({}, v74Of(V74_CF, m, g) || {}); cf.chip = chip.dataset.v74chip; v74Put(V74_CF, m, g, cf);
      v74Toast(`<b>${CHIP_NAMES[cf.chip] || 'Chip'} marcado como ativado ✓</b><br>Só fica a valer se o ativaste mesmo no site da FPL.`); v74Refresh(true); return;
    }
    const sw = t.closest('[data-v74swap]'); if (sw) { v74SheetClose(true); V74.pick = +sw.dataset.v74swap; renderPitch(); const r = document.getElementById('pitch-root'); if (r) r.scrollIntoView({block: 'start', behavior: 'smooth'}); return; }
    if (t.closest('[data-v74cancel]')) { V74.pick = null; renderPitch(); return; }
    if (t.closest('[data-v74reset]')) { const m = curMgr(); v74Put(V74_XI, m, GW_META.next, null); const cf = v74Of(V74_CF, m, GW_META.next); if (cf && cf.cap) v74Put(V74_CF, m, GW_META.next, Object.assign({}, cf, {cap: undefined})); renderPitch(); v74Toast('Voltaste ao onze e ao capitão da app.'); try { renderSugHero(); } catch (e) {} return; }
    const go = t.closest('[data-v74go]'); if (go) { const [v, s] = go.dataset.v74go.split('/'); v74SheetClose(true); showView(v, s); }
  });
  document.addEventListener('keydown', ev => {
    if (ev.key !== 'Escape') return;
    const s = document.getElementById('v74-ps'); if (s && !s.hidden) { v74SheetClose(); return; }
    if (V74.pick) { V74.pick = null; renderPitch(); }
  });
  function v74Refresh(local) {
    if (!local) try { v74Snap(); } catch (e) { console.error(e); }
    try { v74TopArrow(); } catch (e) { console.error(e); }
    try { v74Hero(); } catch (e) { console.error(e); }
    try { v74Gaps(); } catch (e) { console.error(e); }
    try { lazyRender('competicao/classificacao', v74Placar); } catch (e) { console.error(e); }
    try { lazyRender('mercado/eptab', renderEpTab); } catch (e) { console.error(e); }
    try { lazyRender('semana/onze', renderPitch); } catch (e) { console.error(e); }
  }
  var V74_READY = true;
  v74Refresh();

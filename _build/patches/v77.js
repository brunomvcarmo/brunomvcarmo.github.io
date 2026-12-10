  // ===================================================================
  // V77 (10 dez 2026): dados que decidem — probabilidade de jogar ao lado dos pontos (estado oficial da FPL +
  // minutos recentes + onzes prováveis), «O banco que te protege» (quem entra se um titular falhar e quanto perdes)
  // e avisos de preço (comprar antes de subir / vender antes de descer). Não muda os pontos esperados nem as
  // recomendações: só mostra o que já está nos dados.
  // ===================================================================
  var V77 = {xi: null};
  function v77Norm(t) { return String(t || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z ]/g, ' ').replace(/\s+/g, ' ').trim(); }
  // onzes prováveis da próxima jornada (RotoWire, lidos pelo lineups_rw.py): equipa → {xi: [{n, note}], gw}
  function v77Lineups() {
    if (V77.xi) return V77.xi;
    const M = new Map(), fx = (FIX_AHEAD[HZ[0]] || []);
    try {
      (typeof PROBABLE_LINEUPS_GW2 !== 'undefined' ? PROBABLE_LINEUPS_GW2 : []).forEach(f => {
        if (!fx.some(x => x.h === f.h && x.a === f.a)) return;   // só conta se for um jogo da próxima jornada
        [[f.home, f.h], [f.away, f.a]].forEach(([L, t]) => { if (L && Array.isArray(L.xi) && L.xi.length >= 10) M.set(t, L.xi.map(e => { const p = parseXiEntry(e); return {n: v77Norm(p.name), note: p.note || ''}; })); });
      });
    } catch (e) { console.error(e); }
    V77.xi = M; return M;
  }
  // 'xi' (no onze provável), 'fora' (a equipa tem onze provável e ele não está), null (sem onze para a equipa)
  function v77Onze(p) {
    const L = v77Lineups().get(p.team); if (!L) return null;
    const full = v77Norm(p.name), w = full.split(' '), last = w[w.length - 1], sn = v77Norm(shortName(p.name));
    const hit = L.find(x => x.n === full || x.n.endsWith(' ' + last) || x.n === last || (sn.length > 3 && x.n.includes(sn)) || (x.n.split(' ').pop() === last && last.length > 3));
    return hit ? {k: 'xi', note: hit.note} : {k: 'fora'};
  }
  // probabilidade de jogar na próxima jornada (0-1) e porquê
  function v77Play(p) {
    if (!p) return {p: 0, why: ''};
    if (!fixturesFor(p.team, HZ[0]).length) return {p: 0, why: 'sem jogo nesta jornada'};
    let pp = pPlay(p), why = [];
    const O = v77Onze(p), st = p.status;
    if (st === 'd') why.push(`dúvida na FPL (${p.chance != null ? p.chance : 50}%)`);
    else if (['i', 's', 'u', 'n'].includes(st)) why.push(st === 's' ? 'castigado' : 'indisponível na FPL');
    if (O && O.k === 'xi' && !['i', 's', 'u', 'n', 'd'].includes(st)) { pp = Math.max(pp, 0.92); why.push('no onze provável'); }
    else if (O && O.k === 'fora') { pp = Math.min(pp, p.cls === 'gk' ? 0.08 : 0.35); why.push('fora do onze provável'); }
    else if (!why.length) { const m = (p.minsGw || []).slice(-2); if (m.length && m.every(x => x < 45)) why.push(`poucos minutos (${m.join(' e ')})`); }
    return {p: Math.max(0, Math.min(0.99, pp)), why: why.join(' · ')};
  }
  const v77Pct = x => Math.round(x * 100 / 5) * 5 + '%';
  const v77Lvl = x => x >= 0.85 ? 'ok' : x >= 0.6 ? 'mid' : 'low';

  // ---------- 2. «joga X%» no campo, na folha do jogador e na tabela ----------
  var v77PT = pitchToken;
  pitchToken = function (p, gi, opts) {
    const h = v77PT(p, gi, opts); if (gi !== 0 || !p) return h;
    const J = v77Play(p); if (J.p >= 0.85) return h;
    return h.replace(/<\/button>\s*$/, `<span class="v77-pj ${v77Lvl(J.p)}" title="Probabilidade de jogar: ${v77Pct(J.p)}${J.why ? ' — ' + nwEsc(J.why) : ''}">${v77Pct(J.p)}</span></button>`);
  };
  function v77SheetLine() {
    const box = document.querySelector('#v74-ps .v74-psbox'); if (!box || box.querySelector('.v77-ps')) return;
    const p = FULL_POOL_BY_ID[V74.psId]; if (!p) return;
    const J = v77Play(p), pr = pricePressure(p);
    const prTxt = pr.lvl >= 2 ? 'Muita procura: o preço pode subir em breve — se o vais comprar, compra cedo.' : pr.lvl === 1 ? 'Procura alta: o preço pode subir.' : pr.lvl <= -2 ? 'Muitas saídas: o preço pode descer em breve — se o vais vender, vende cedo.' : pr.lvl === -1 ? 'Saídas altas: o preço pode descer.' : '';
    const k = box.querySelector('.v74-ps-k');
    if (k) k.insertAdjacentHTML('afterend', `<div class="v77-ps"><span class="v77-chip ${v77Lvl(J.p)}">Joga ${v77Pct(J.p)}</span><span class="note">${nwEsc(J.why || 'pelos minutos recentes e o estado da FPL')}</span></div>${prTxt ? `<div class="v77-ps"><span class="v77-chip ${pr.lvl > 0 ? 'up' : 'dn'}">${pr.lvl > 0 ? '▲' : '▼'} Preço</span><span class="note">${prTxt}</span></div>` : ''}`);
  }
  var v77SH = v74Sheet;
  v74Sheet = function (id, from) { v77SH(id, from); try { v77SheetLine(); } catch (e) { console.error(e); } };
  var v77ET = renderEpTab;
  renderEpTab = function () {
    v77ET();
    try {
      document.querySelectorAll('#ept-root .ept-tab tbody tr').forEach(tr => {
        const b = tr.querySelector('[data-pid]'), p = b && FULL_POOL_BY_ID[+b.dataset.pid]; if (!p) return;
        const J = v77Play(p), sm = b.querySelector('small'); if (!sm || J.p >= 0.85) return;
        sm.insertAdjacentHTML('afterbegin', `<span class="v77-chip sm ${v77Lvl(J.p)}">${v77Pct(J.p)}</span> `);
      });
      const n = document.querySelector('#ept-root > p.note:last-child');
      if (n && !n.querySelector('.v77-n')) n.insertAdjacentHTML('beforeend', ' <span class="v77-n">A percentagem (só quando é menos de 85%) é a probabilidade de jogar.</span>');
    } catch (e) { console.error(e); }
  };

  // ---------- 3. o banco que te protege ----------
  function v77Cover(r) {
    const J = new Map([...r.xi, ...r.benchGk, ...r.benchOut].map(p => [p.id, v77Play(p)]));
    const okSub = b => J.get(b.id).p >= 0.5;
    const n0 = c => r.xi.filter(p => p.cls === c).length;
    // como na FPL: cada suplente só entra uma vez, pela ordem do banco, mantendo a formação válida
    const used = new Set(), k = {def: n0('def'), mid: n0('mid'), fwd: n0('fwd')};
    const subFor = o => {
      if (o.cls === 'gk') { const g = r.benchGk.find(b => okSub(b) && !used.has(b.id)); if (g) used.add(g.id); return g || null; }
      const b = r.benchOut.find(b => { if (!okSub(b) || used.has(b.id)) return false; const t = Object.assign({}, k); t[o.cls]--; t[b.cls]++; return t.def >= 3 && t.mid >= 2 && t.fwd >= 1; });
      if (b) { used.add(b.id); k[o.cls]--; k[b.cls]++; }
      return b || null;
    };
    const risk = r.xi.map(p => ({p, J: J.get(p.id)})).filter(x => x.J.p < 0.85).sort((a, b) => a.J.p - b.J.p)
      .map(x => { const s = subFor(x.p), gain = s ? epAt(s, 0) : 0; return Object.assign(x, {s, loss: Math.max(0, ppCond(x.p, 0) - gain)}); });
    const bench = [...r.benchGk, ...r.benchOut].map(p => ({p, J: J.get(p.id)}));
    return {J, risk, bench, subFor};
  }
  function v77Bench() {
    let el = document.getElementById('v77-bench');
    const root = document.getElementById('pitch-root'); if (!root) return;
    if (!el) { root.insertAdjacentHTML('afterend', '<div class="v77-cover" id="v77-bench"></div>'); el = document.getElementById('v77-bench'); }
    const m = curMgr(), L = v74Lineup(m), r = L.r;
    if (!r || !r.xi) { el.innerHTML = ''; return; }
    const C = v77Cover(r), cap = r.cap, capJ = C.J.get(cap.id);
    const row = (x) => `<div class="v77-row"><button type="button" class="v77-who" data-pid="${x.p.id}">${shirtSvg(x.p.team, x.p.cls)}<span><b>${v74Nm(x.p)}</b><small>${nwEsc(x.J.why || 'pouco certo')}</small></span></button>
        <span class="v77-chip ${v77Lvl(x.J.p)}">${v77Pct(x.J.p)}</span>
        <span class="v77-then">${x.s ? `entra <b>${v74Nm(x.s)}</b> (≈${f1(epAt(x.s, 0))}) · perdes ≈${f1(x.loss)}` : `<b class="v77-bad">ninguém do banco entra</b> · perdes ≈${f1(x.loss)}`}</span></div>`;
    const benchTxt = C.bench.map((x, i) => `<span class="v77-b ${v77Lvl(x.J.p)}">${x.p.cls === 'gk' ? 'GR' : i}. ${v74Nm(x.p)} ${v77Pct(x.J.p)}</span>`).join('');
    const weakBench = C.bench.filter(x => x.p.cls !== 'gk' && x.J.p < 0.5);
    const tot = C.risk.reduce((s, x) => s + x.loss * (1 - x.J.p), 0);
    el.innerHTML = `<div class="v77-h"><h3>O banco que te protege</h3><span class="note">${C.risk.length ? `${C.risk.length} titular${C.risk.length > 1 ? 'es' : ''} pode${C.risk.length > 1 ? 'm' : ''} falhar · risco ≈${f1(tot)} pts` : 'Todos os titulares devem jogar (85%+)'}</span></div>
      ${C.risk.map(row).join('')}${C.risk.length > 1 ? '<p class="note v77-foot">Se falharem vários, cada suplente só entra uma vez, pela ordem do banco.</p>' : ''}
      ${capJ.p < 0.85 ? `<p class="v77-cap">⚠️ O capitão <b>${v74Nm(cap)}</b> joga ${v77Pct(capJ.p)}: se não jogar, o vice <b>${v74Nm(r.vice)}</b> passa a capitão.</p>` : ''}
      <div class="v77-bl"><span class="note">Banco, por ordem:</span>${benchTxt}</div>
      ${weakBench.length ? `<p class="note v77-warn">${weakBench.map(x => v74Nm(x.p)).join(' e ')} no banco ${weakBench.length > 1 ? 'podem' : 'pode'} não jogar: se precisares ${weakBench.length > 1 ? 'deles' : 'dele'}, passa ao seguinte.</p>` : ''}
      <p class="note v77-foot">Probabilidade de jogar = estado oficial da FPL + minutos das últimas jornadas + onzes prováveis (confirma-os antes do deadline). «Perdes» = os pontos dele se jogar menos os de quem entra.</p>`;
  }
  var v77RP = renderPitch;
  renderPitch = function () { v77RP(); try { v77Bench(); } catch (e) { console.error(e); } };

  // ---------- 4. preços: comprar antes de subir, vender antes de descer ----------
  function v77Price(m) {
    const S = SUGGESTED_MOVES[m] || {}, sq = squadOf(m).filter(Boolean), mine = new Set(sq.map(p => p.id));
    const cp = (typeof chipPlanFor === 'function' ? chipPlanFor(m) : CHIP_PLAN)[GW_META.next] || {};
    const chipIds = (cp.chip === 'fh' || cp.chip === 'wc') && !cp.used && Array.isArray(S[cp.chip]) ? S[cp.chip] : [];
    const mv = [...(S.transfers || []).filter(x => mine.has(x.out)), ...((S.alt || {}).transfers || [])];
    const ins = [...new Set([...mv.map(x => x.in), ...chipIds.filter(id => !mine.has(id))])].map(id => FULL_POOL_BY_ID[id]).filter(Boolean);
    const outs = [...new Set([...mv.map(x => x.out), ...(chipIds.length ? sq.filter(p => !chipIds.includes(p.id)).map(p => p.id) : [])])].map(id => FULL_POOL_BY_ID[id]).filter(p => p && mine.has(p.id));
    return {up: ins.filter(p => pricePressure(p).lvl >= 1).sort((a, b) => pricePressure(b).per1 - pricePressure(a).per1),
            dn: outs.filter(p => pricePressure(p).lvl <= -1).sort((a, b) => pricePressure(a).per1 - pricePressure(b).per1), chip: chipIds.length ? CHIP_NAMES[cp.chip] : null};
  }
  function v77HeroPrice() {
    const el = document.getElementById('sug-hero'); if (!el || el.hidden || v74Passed()) return;
    const o = el.querySelector('.v77-price'); if (o) o.remove();
    const P = v77Price(curMgr()); if (!P.up.length && !P.dn.length) return;
    const nm = L => L.slice(0, 3).map(v74Nm).join(', ') + (L.length > 3 ? ` e mais ${L.length - 3}` : '');
    const parts = [];
    if (P.up.length) parts.push(`<b>${nm(P.up)}</b> ${P.up.length > 1 ? 'podem' : 'pode'} subir em breve (muita procura)${P.chip ? ` — se fizeres o ${P.chip}, fá-lo cedo` : ' — se o vais comprar, compra cedo'}`);
    if (P.dn.length) parts.push(`<b>${nm(P.dn)}</b> ${P.dn.length > 1 ? 'podem' : 'pode'} descer (muitas saídas)${P.chip ? '' : ' — se o vais vender, vende cedo'}`);
    const acts = el.querySelector('.sh-acts');
    const html = `<div class="v77-price"><span aria-hidden="true">💷</span><span>${parts.join('. ')}.</span></div>`;
    if (acts) acts.insertAdjacentHTML('beforebegin', html); else el.insertAdjacentHTML('beforeend', html);
  }
  var v77RSH = renderSugHero;
  renderSugHero = function () { v77RSH(); try { v77HeroPrice(); } catch (e) { console.error(e); } };
  function v77Refresh() {
    V77.xi = null;
    try { v77HeroPrice(); } catch (e) { console.error(e); }
    try { if (document.getElementById('pitch-root') && document.querySelector('#pitch-root .pitch')) v77Bench(); } catch (e) { console.error(e); }
  }
  var V77_READY = true;
  v77Refresh();


  // ===================================================================
  // V71 (10 dez 2026) — ver as diferenças: as tuas decisões (trocas e capitão), «e se tivesse seguido a app»,
  // dois campos frente a frente no Duelo, antes/depois de uma troca e o calendário dos 15 em mapa de calor.
  // Dados: DECISOES (bloco de dados, do rivals.json) ou o rivals.json do site, quando é mais fresco; pontos de cada
  // jogador por jornada pelo pgPlayerPts (V70); o conselho da app pelas fotografias do Laboratório (lab/advice.json).
  // ===================================================================
  var V71 = {ad: {}, cache: {}};
  function dcSrc(m) {
    const e = CMP_ENTRY[m];
    try {
      const R = typeof RIVF !== 'undefined' && RIVF.data && RIVF.data.entries && RIVF.data.entries[e];
      if (R && R.gws && Object.keys(R.gws).length >= Object.keys(DECISOES[m].gws).length)
        return {tr: R.transfers.map(t => t.slice(0, 3)), chips: R.chips, hist: R.history.map(h => [h[0], h[1], h[4], h[5], h[3]]),
                gws: Object.fromEntries(Object.entries(R.gws).map(([g, v]) => [g, [v.c, v.v, v.chip, v.s, v.b]]))};
    } catch (err) {}
    return DECISOES[m];
  }
  const dcChip = (D, g) => (D.gws[g] || [])[2] || null;
  const dcPts = (id, g) => pgPlayerPts(id, g);
  function dcMins(id, g) {
    if (AV.d && +AV.d.event === g) { const a = AV.d.el[id]; return a ? a[1] : 0; }
    const p = FULL_POOL_BY_ID[id]; if (p && p.minsGw && g <= GW_META.last) return p.minsGw[g - 1] || 0;
    try { const h = LAB.hist[g]; if (h && h.points && h.points[id]) return h.points[id][1] || 0; } catch (err) {}
    return null;
  }
  // última jornada fechada com pontos de todos os jogadores
  function dcLast() {
    let g = 0;
    for (let k = 1; k <= 38; k++) {
      const has = k <= GW_META.last || (AV.d && +AV.d.event === k) || (typeof LAB !== 'undefined' && LAB.hist && LAB.hist[k]);
      if (has && pgFinal(k)) g = k; else break;
    }
    return g;
  }
  const dcSgn = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(Math.round(v * 10) / 10).toString().replace('.', ',');
  const dcCls = v => v > 0 ? 'up' : v < 0 ? 'down' : '';
  // ---------- 1. as trocas: o que entrou contra o que saiu, nessa jornada e desde então ----------
  function dcTransfers(m) {
    const D = dcSrc(m), L = dcLast(), out = [];
    D.tr.forEach(([g, i, o]) => {
      const chip = dcChip(D, g); if (chip === 'freehit') return;
      if (g > L) { out.push({g, i, o, chip, pending: true}); return; }
      const sold = D.tr.find(t => t[0] > g && t[2] === i), until = sold ? Math.min(L, sold[0] - 1) : L;
      const d = k => (dcPts(i, k) ?? 0) - (dcPts(o, k) ?? 0);
      let since = 0; for (let k = g; k <= until; k++) if (dcChip(D, k) !== 'freehit') since += d(k);
      out.push({g, i, o, chip, first: d(g), since, until, sold: !!sold});
    });
    const hits = D.hist.filter(h => h[0] <= L && h[2] > 0).map(h => ({g: h[0], cost: h[2]}));
    const done = out.filter(t => !t.pending);
    return {list: out, hits, net: done.reduce((s, t) => s + t.since, 0) - hits.reduce((s, h) => s + h.cost, 0), last: L};
  }
  // ---------- 3. o capitão: o que deu contra o melhor do onze ----------
  function dcCaptains(m) {
    const D = dcSrc(m), L = dcLast(), R = [];
    for (let g = 1; g <= L; g++) {
      const G = D.gws[g]; if (!G) continue;
      const [c, v, chip, s] = G, mult = chip === '3xc' ? 3 : 2, played = id => (dcMins(id, g) || 0) > 0;
      const used = played(c) ? c : played(v) ? v : null, got = used ? (dcPts(used, g) || 0) : 0;
      let best = null, bp = -99; (s || []).forEach(id => { const x = dcPts(id, g); if (x != null && x > bp) { bp = x; best = id; } });
      R.push({g, c, v, used, got, best, bp, mult, lost: Math.max(0, bp - got) * (mult - 1)});
    }
    return {rows: R, lost: R.reduce((s, r) => s + r.lost, 0), hit: R.filter(r => r.lost === 0).length};
  }
  // ---------- 2. e se tivesses seguido a app: jornada a jornada, a partir do plantel real antes de cada deadline,
  // a troca, o onze e o capitão da fotografia do conselho (lab/advice.json), com −4 por troca a mais ----------
  function dcFollow(m) {
    if (typeof LAB === 'undefined' || !LAB.advice) return null;
    const D = dcSrc(m), L = dcLast(), real = labRealHist(m);
    const gs = Object.keys(LAB.advice).map(Number).filter(g => (LAB.advice[g] || {})[m]).sort((a, b) => a - b);
    if (!gs.length || gs[0] > L) return null;
    const key = m + '|' + gs.join(',') + '|' + L;
    if (V71.cache[key]) return V71.cache[key];
    const ftAt = g => { let ft = 1; for (let k = 2; k < g; k++) { const ch = dcChip(D, k); if (ch === 'wildcard' || ch === 'freehit') continue; const r = D.hist.find(q => q[0] === k); ft = Math.min(5, Math.max(0, ft - (r ? r[4] : 0)) + 1); } return ft; };
    const squadBefore = g => { let k = g - 1; if (dcChip(D, k) === 'freehit') k--; const G = D.gws[k]; return G ? [...G[3], ...G[4]] : null; };
    const rows = [];
    for (let g = gs[0]; g <= L; g++) {
      if (real[g] == null) continue;
      const A = (LAB.advice[g] || {})[m], H = labPtsGw(g), base = A && ((A.squad || []).length === 15 ? A.squad : squadBefore(g));
      if (!A || !H || !base || base.length !== 15) { rows.push({g, app: real[g], real: real[g], note: 'sem fotografia', done: []}); continue; }
      const T = {ids: base.slice(), xi: [], bench: [], cap: A.cap, vice: A.vice}, done = [];
      (A.transfers || []).forEach(t => { const i = T.ids.indexOf(t.out); if (i >= 0 && !T.ids.includes(t.in)) { T.ids[i] = t.in; done.push(t); } });
      if (A.xi && A.bench && A.xi.length === 11 && T.ids.every(id => A.xi.includes(id) || A.bench.includes(id))) { T.xi = A.xi.slice(); T.bench = A.bench.slice(); }
      else { const X = pickXi(T.ids.map(id => FULL_POOL_BY_ID[id]).filter(Boolean), 0); T.xi = X.xi.map(p => p.id); T.bench = [...X.benchGk, ...X.benchOut].map(p => p.id); }
      if (!T.xi.includes(T.cap)) T.cap = T.xi[0];
      if (!T.xi.includes(T.vice) || T.vice === T.cap) T.vice = T.xi.find(id => id !== T.cap);
      const hits = Math.max(0, done.length - ftAt(g)) * 4, sc = labScore(T, H);
      rows.push({g, app: sc.total - hits, real: real[g], done, hits, cap: T.cap});
    }
    let ca = 0, cr = 0; rows.forEach(r => { ca += r.app; cr += r.real; r.ca = ca; r.cr = cr; });
    const v = {from: gs[0], rows, app: ca, real: cr, miss: rows.filter(r => r.note).map(r => r.g), better: rows.filter(r => !r.note && r.app > r.real).length, worse: rows.filter(r => !r.note && r.app < r.real).length};
    V71.cache[key] = v; return v;
  }
  function dcChart(F) {
    const R = F.rows; if (R.length < 1) return '';
    const W = 320, H = 150, pad = 26, xs = i => pad + (R.length === 1 ? 0 : i * (W - pad - 30) / (R.length - 1));
    const lo = Math.min(0, ...R.map(r => Math.min(r.ca, r.cr))), hi = Math.max(...R.map(r => Math.max(r.ca, r.cr)), 1);
    const ys = v => H - 18 - (v - lo) * (H - 30) / (hi - lo || 1);
    const line = k => R.map((r, i) => `${i ? 'L' : 'M'}${xs(i).toFixed(1)},${ys(r[k]).toFixed(1)}`).join(' ');
    const last = R[R.length - 1];
    return `<svg class="dc-chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Pontos acumulados desde a J${F.from}: tu ${last.cr}, a app ${last.ca}">
      <line x1="${pad}" y1="${H - 18}" x2="${W - 30}" y2="${H - 18}" class="ax"/>
      ${R.map((r, i) => `<text x="${xs(i).toFixed(1)}" y="${H - 4}" class="lb" text-anchor="middle">J${r.g}</text>`).join('')}
      <path d="${line('cr')}" class="ln-r"/><path d="${line('ca')}" class="ln-a"/>
      ${R.map((r, i) => `<circle cx="${xs(i).toFixed(1)}" cy="${ys(r.cr).toFixed(1)}" r="2.6" class="ln-r"/><circle cx="${xs(i).toFixed(1)}" cy="${ys(r.ca).toFixed(1)}" r="2.6" class="ln-a"/>`).join('')}
      <text x="${(xs(R.length - 1) + 4).toFixed(1)}" y="${ys(last.cr).toFixed(1)}" class="vl ln-r" dominant-baseline="middle">${last.cr}</text>
      <text x="${(xs(R.length - 1) + 4).toFixed(1)}" y="${(ys(last.ca) + (Math.abs(ys(last.ca) - ys(last.cr)) < 11 ? (last.ca >= last.cr ? -10 : 10) : 0)).toFixed(1)}" class="vl ln-a" dominant-baseline="middle">${last.ca}</text>
    </svg>`;
  }
  function renderDecisoes() {
    const root = document.getElementById('dec-root'); if (!root) return;
    // as fotografias do conselho vêm do repositório (só no site): carregar uma vez e redesenhar
    try { if (typeof LAB !== 'undefined' && !LAB.remote && !V71.loading) { V71.loading = 1; labLoadRemote().then(() => { V71.cache = {}; renderDecisoes(); }); } } catch (e) {}
    const m = curMgr(), nm = PG_NM[m], T = dcTransfers(m), C = dcCaptains(m), F = dcFollow(m);
    const n = id => pgN(id);
    const kpi = (l, v, cls, hint) => `<div class="kpi"><div class="label">${l}</div><div class="value ${cls}">${v}</div><div class="hint">${hint}</div></div>`;
    let h = `<div class="kpis dec-kpis">${kpi('As tuas trocas', dcSgn(T.net), dcCls(T.net), `pontos a mais do que sem elas, já com os −4 (até à J${T.last})`)}
      ${kpi('Braçadeira', C.lost ? '−' + C.lost : '0', C.lost ? 'down' : 'up', `perdidos face ao melhor do onze; acertaste ${C.hit} de ${C.rows.length}`)}
      ${F ? kpi('Seguir a app', dcSgn(F.app - F.real), dcCls(F.app - F.real), F.app > F.real ? `a app teria feito mais desde a J${F.from}` : F.app < F.real ? `fizeste mais do que a app desde a J${F.from}` : 'empate com a app') : ''}</div>`;
    // trocas
    const byG = {}; T.list.forEach(t => (byG[t.g] = byG[t.g] || []).push(t));
    const row = t => `<div class="dc-tr"><span class="dc-mv">${n(t.o)} <span class="dc-ar">→</span> <b>${n(t.i)}</b></span>${t.pending ? '<span class="note">ainda por jogar</span>' :
      `<span class="dc-b ${dcCls(t.first)}" title="Na jornada da troca">J${t.g} ${dcSgn(t.first)}</span><span class="dc-b strong ${dcCls(t.since)}" title="Desde a troca">${t.until > t.g ? `J${t.g}-J${t.until}` : 'total'} ${dcSgn(t.since)}</span>${t.sold ? '<span class="note">(já saiu)</span>' : ''}`}</div>`;
    const gsT = Object.keys(byG).map(Number).sort((a, b) => b - a);
    h += `<section class="card" id="dec-trocas"><div class="card-head"><div><h2>E se não tivesses feito as trocas?</h2><div class="card-sub">Pontos de quem entrou menos os de quem saiu, na jornada da troca e desde então (enquanto ficou no plantel). Conta os pontos de cada um, esteja no onze ou no banco. Free Hit fica de fora.</div></div></div>
      ${gsT.length ? gsT.map(g => {
        const L = byG[g], hit = T.hits.find(x => x.g === g), wc = L[0].chip === 'wildcard';
        const sum = L.filter(t => !t.pending).reduce((s, t) => s + t.since, 0) - (hit ? hit.cost : 0);
        const head = `<span class="dc-g">J${g}${wc ? ' · Wildcard' : ''}</span>${hit ? `<span class="dc-b down">−${hit.cost} (hit)</span>` : ''}${L.some(t => !t.pending) ? `<span class="dc-b strong ${dcCls(sum)}">${dcSgn(sum)}</span>` : ''}`;
        return wc ? `<details class="dc-gw"><summary>${head}<span class="note">${L.length} trocas</span></summary>${L.map(row).join('')}</details>` : `<div class="dc-gw"><div class="dc-gh">${head}</div>${L.map(row).join('')}</div>`;
      }).join('') : '<p class="note">Ainda sem trocas esta época.</p>'}
      <p class="note">Somando tudo: <b>${dcSgn(T.net)} pts</b> com as trocas que fizeste${T.hits.length ? ` (já com ${T.hits.reduce((s, x) => s + x.cost, 0)} pts de hits)` : ''}.</p></section>`;
    // capitão
    h += `<section class="card" id="dec-cap"><div class="card-head"><div><h2>Capitão: o que escolheste e o melhor possível</h2><div class="card-sub">O melhor possível é o jogador do teu onze que mais pontuou nessa jornada. Perdido = a diferença que o capitão a dobrar (ou a triplicar) teria dado.</div></div></div>
      <div class="table-scroll"><table class="dc-tab"><thead><tr><th>J</th><th>O teu capitão</th><th>O melhor do onze</th></tr></thead><tbody>
      ${C.rows.slice().reverse().map(r => `<tr><td>J${r.g}${r.mult === 3 ? ' <span class="note">TC</span>' : ''}</td><td>${n(r.c)} <b>${r.got * r.mult}</b>${r.used && r.used !== r.c ? ` <span class="note">(não jogou: contou o vice ${n(r.used)})</span>` : ''}</td><td>${r.lost ? `${n(r.best)} <b>${r.bp * r.mult}</b> <span class="dc-b down">−${r.lost}</span>` : '<span class="dc-ok">✓ acertaste</span>'}</td></tr>`).join('')}
      </tbody></table></div><p class="note">Na época: <b>−${C.lost} pts</b> na braçadeira; acertaste no melhor ${C.hit} de ${C.rows.length} jornadas.</p></section>`;
    // seguir a app
    h += `<section class="card" id="dec-app"><div class="card-head"><div><h2>E se tivesses seguido sempre a app?</h2><div class="card-sub">Em cada jornada, a partir do teu plantel real antes do deadline: a troca, o onze e o capitão que a app aconselhava (com −4 por troca a mais), contra o que fizeste. Acumulado desde a 1.ª fotografia do conselho.</div></div></div>
      ${F ? `${dcChart(F)}<div class="dc-leg"><span class="dl-r">● ${nm} (real): ${F.real}</span><span class="dl-a">● A app: ${F.app}</span></div>
        <div class="table-scroll"><table class="dc-tab"><thead><tr><th>J</th><th class="num">${nm}</th><th class="num">App</th><th>O que a app fez</th></tr></thead><tbody>
        ${F.rows.slice().reverse().map(r => `<tr><td>J${r.g}</td><td class="num${r.real > r.app ? ' up' : ''}">${r.real}</td><td class="num${r.app > r.real ? ' up' : ''}">${r.app}</td><td>${r.note ? '<span class="note">sem fotografia: conta como igual</span>' : `${r.done.length ? r.done.map(x => `${n(x.out)} → ${n(x.in)}`).join(', ') + (r.hits ? ` (−${r.hits})` : '') : 'sem trocas'} · cap. ${n(r.cap)}`}</td></tr>`).join('')}
        </tbody></table></div><p class="note">A app teria feito melhor em ${F.better} jornadas e pior em ${F.worse}.</p>${F.miss.length ? `<p class="note">Jornadas sem fotografia do conselho (a app não foi atualizada a tempo): ${F.miss.map(g => 'J' + g).join(', ')}.</p>` : ''}`
        : `<p class="note">${typeof LAB !== 'undefined' && LAB.remote === 2 ? 'Ainda não há fotografias do conselho da app para este gestor.' : 'A carregar as fotografias do conselho da app… (só existem na app publicada)'}</p>`}
    </section>`;
    root.innerHTML = h;
  }
  // linha no Resumo: a última jornada em duas palavras
  function renderDecLine() {
    const el = document.getElementById('dec-line'); if (!el) return;
    try {
      const m = curMgr(), T = dcTransfers(m), C = dcCaptains(m), g = T.last, r = C.rows.find(x => x.g === g);
      const tg = T.list.filter(t => t.g === g && !t.pending), hit = T.hits.find(x => x.g === g);
      if (!g || !r) { el.hidden = true; return; }
      const tsum = tg.reduce((s, t) => s + t.first, 0) - (hit ? hit.cost : 0);
      el.hidden = false;
      el.innerHTML = `As tuas decisões na J${g}: ${tg.length ? `trocas <b class="${dcCls(tsum)}">${dcSgn(tsum)}</b>` : 'sem trocas'} · capitão ${r.lost ? `<b class="down">−${r.lost}</b> (o melhor era ${pgN(r.best)})` : '<b class="up">✓ o melhor</b>'} <button type="button" class="btn small" data-goto="epoca" data-goto-sub="decisoes">Ver</button>`;
    } catch (e) { console.error(e); el.hidden = true; }
  }
  // ---------- 4. dois campos frente a frente (Duelo) ----------
  function duelPitches(g, P) {
    const live = AV.d && +AV.d.event === g && AV.d.fixtures.some(f => f.s) ? AV.d : null;
    const ia = new Set([...P.XA.xi, ...P.XA.benchGk, ...P.XA.benchOut].map(p => p.id)), ib = new Set([...P.XB.xi, ...P.XB.benchGk, ...P.XB.benchOut].map(p => p.id));
    const val = (p, X) => { if (live) { const a = live.el[p.id]; const v = a ? a[0] + (a[2] || 0) : 0; return p === X.cap ? v * 2 : v; } return f1(epAt(p, P.gi)); };
    const tok = (p, X, other) => `<button type="button" class="dp${other.has(p.id) ? ' same' : ''}" data-pid="${p.id}" aria-label="${nwEsc(p.name)}">${p === X.cap ? '<i class="dp-c">C</i>' : ''}${shirtSvg(p.team, p.cls)}<span class="dp-n">${nwEsc(shortName(p.name))}</span><span class="dp-v">${val(p, X)}</span></button>`;
    const field = (X, other, who) => `<div class="dp-side ${who}"><div class="dp-h">${PG_NM[who]}</div><div class="dp-pitch">${['fwd', 'mid', 'def', 'gk'].map(c => `<div class="dp-row">${X.xi.filter(p => p.cls === c).map(p => tok(p, X, other)).join('')}</div>`).join('')}</div>
      <div class="dp-bench">${[...X.benchGk, ...X.benchOut].map(p => tok(p, X, other)).join('')}</div></div>`;
    return `<section class="card" id="duel-pitches"><div class="card-head"><div><h2>Frente a frente</h2><div class="card-sub">${live ? 'Pontos ao vivo (o capitão já a dobrar).' : `Pontos esperados na J${g}.`} Esbatidos: os ${P.both} que os dois têm (anulam-se). A cores: os que fazem a diferença.</div></div></div>
      <div class="dp-wrap">${field(P.XA, ib, 'bruno')}${field(P.XB, ia, 'marco')}</div></section>`;
  }
  // ---------- 5. antes e depois de uma troca ----------
  function adBest(m) {
    const st = SQUAD_STATE[m], sq = squadOf(m).filter(Boolean), ids = new Set(sq.map(p => p.id)), s5 = p => p.epH.reduce((a, b) => a + b, 0);
    let best = null;
    sq.forEach(o => {
      const money = st.bank + ((st.players.find(x => x.id === o.id) || {}).sell || o.price);
      FULL_POOL.forEach(p => {
        if (p.cls !== o.cls || ids.has(p.id) || p.price > money + 1e-9 || p.status === 'u' || p.status === 'i' || p.status === 's') return;
        if (sq.filter(q => q.team === p.team && q.id !== o.id).length >= 3) return;
        const gn = s5(p) - s5(o); if (!best || gn > best.gn) best = {out: o.id, in: p.id, gn};
      });
    });
    return best;
  }
  function adMove(m) {
    const A = V71.ad[m], sq = squadOf(m).filter(Boolean);
    if (A && sq.some(p => p.id === A.out) && !sq.some(p => p.id === A.in) && FULL_POOL_BY_ID[A.in]) return A;
    const S = SUGGESTED_MOVES[m] || {}, t = (S.transfers || [])[0] || ((S.alt || {}).transfers || [])[0];
    const mv = t && sq.some(p => p.id === t.out) && !sq.some(p => p.id === t.in) ? {out: t.out, in: t.in, src: 'sug'} : Object.assign(adBest(m) || {}, {src: 'best'});
    V71.ad[m] = mv; return mv;
  }
  function renderAntesDepois() {
    const root = document.getElementById('ad-root'); if (!root) return;
    const m = curMgr(), st = SQUAD_STATE[m], sq = squadOf(m).filter(Boolean), A = adMove(m);
    if (!A || !A.out) { root.innerHTML = '<p class="note">Sem trocas possíveis para mostrar.</p>'; return; }
    const o = FULL_POOL_BY_ID[A.out], i = FULL_POOL_BY_ID[A.in], after = applyMoves(sq, [{out: A.out, in: A.in}]);
    const sell = (st.players.find(x => x.id === A.out) || {}).sell || o.price, bankA = st.bank + sell - i.price;
    const Xb = pickXi(sq, 0), Xa = pickXi(after, 0), e5 = L => HZ.reduce((s, g, k) => s + xiValueW(L, k), 0);
    const nums = [['Esperados J' + HZ[0], xiValueW(sq, 0), xiValueW(after, 0), 1], ['Próximas ' + HZ.length, e5(sq), e5(after), 1], ['Banco £M', st.bank, bankA, 0]];
    const pitch = (X, chg) => `<div class="pitch ad-pitch"><span class="box top"></span><span class="box bottom"></span>${['fwd', 'mid', 'def', 'gk'].map(c => `<div class="pitch-row">${X.xi.filter(p => p.cls === c).sort((a, b) => epAt(b, 0) - epAt(a, 0)).map(p => `<div class="ad-t${p.id === chg ? ' chg' : ''}">${pitchToken(p, 0, {cap: p === X.cap, vice: p === X.vice})}</div>`).join('')}</div>`).join('')}
      <div class="ad-bench">Banco: ${[...X.benchGk, ...X.benchOut].map(p => `<span class="${p.id === chg ? 'chg' : ''}">${nwEsc(shortName(p.name))}</span>`).join(' · ')}</div></div>`;
    const ins = FULL_POOL.filter(p => p.cls === o.cls && !sq.some(q => q.id === p.id) && p.status !== 'u').sort((a, b) => b.epH.reduce((x, y) => x + y, 0) - a.epH.reduce((x, y) => x + y, 0)).slice(0, 40);
    if (!ins.includes(i)) ins.unshift(i);
    const t = V71.ad.t != null ? V71.ad.t : 100;
    root.innerHTML = `<div class="card-head"><div><h2>Antes e depois da troca</h2><div class="card-sub">Desliza para ver o teu onze sem e com a troca. ${A.src === 'sug' ? 'Começa na troca sugerida.' : A.src === 'best' ? 'Começa na troca que mais rende nas próximas 5 jornadas.' : ''} É só para ver: não muda a tua equipa.</div></div></div>
      <div class="ad-pick"><label>Sai <select data-ad="out">${sq.slice().sort((a, b) => ['gk', 'def', 'mid', 'fwd'].indexOf(a.cls) - ['gk', 'def', 'mid', 'fwd'].indexOf(b.cls)).map(p => `<option value="${p.id}"${p.id === o.id ? ' selected' : ''}>${nwEsc(shortName(p.name))} (${SHORT(p.team)})</option>`).join('')}</select></label>
        <label>Entra <select data-ad="in">${ins.map(p => `<option value="${p.id}"${p.id === i.id ? ' selected' : ''}>${nwEsc(shortName(p.name))} (${SHORT(p.team)}) · £${p.price.toFixed(1)}M</option>`).join('')}</select></label></div>
      <div class="ad-slide"><span>Antes</span><input type="range" min="0" max="100" value="${t}" data-ad="t" aria-label="Antes ou depois da troca"><span>Depois</span></div>
      <div class="ad-stage" style="--t:${t / 100}"><div class="ad-b">${pitch(Xb, o.id)}</div><div class="ad-a">${pitch(Xa, i.id)}</div></div>
      <div class="table-scroll"><table class="dc-tab ad-nums"><thead><tr><th></th><th class="num">Antes</th><th class="num">Depois</th><th class="num">Dif.</th></tr></thead><tbody>
        ${nums.map(([l, b, a, ep]) => `<tr><td>${l}</td><td class="num">${ep ? '≈' : ''}${f1(b)}</td><td class="num">${ep ? '≈' : ''}${f1(a)}</td><td class="num ${dcCls(a - b)}">${dcSgn(a - b)}</td></tr>`).join('')}
        <tr><td>Capitão</td><td class="num">${pgN(Xb.cap.id)}</td><td class="num">${pgN(Xa.cap.id)}</td><td></td></tr></tbody></table></div>
      ${bankA < 0 ? '<p class="note down">Não cabe no orçamento: faltam £' + (-bankA).toFixed(1) + 'M.</p>' : ''}${st.ft ? '' : '<p class="note">Já não tens transferências grátis esta jornada: esta troca custaria −4.</p>'}`;
  }
  document.addEventListener('input', ev => {
    const r = ev.target.closest('#ad-root [data-ad="t"]'); if (!r) return;
    V71.ad.t = +r.value; const s = document.querySelector('#ad-root .ad-stage'); if (s) s.style.setProperty('--t', r.value / 100);
  });
  document.addEventListener('change', ev => {
    const s = ev.target.closest('#ad-root select[data-ad]'); if (!s) return;
    const m = curMgr(), A = Object.assign({}, V71.ad[m] || {}, {src: 'user'});
    if (s.dataset.ad === 'out') { A.out = +s.value; const o = FULL_POOL_BY_ID[A.out], b = adBest(m); A.in = (FULL_POOL.filter(p => p.cls === o.cls && !squadOf(m).some(q => q && q.id === p.id)).sort((x, y) => y.epH.reduce((a, c) => a + c, 0) - x.epH.reduce((a, c) => a + c, 0))[0] || {}).id; }
    else A.in = +s.value;
    V71.ad[m] = A; renderAntesDepois();
  });
  // ---------- 6. calendário dos 15 em mapa de calor ----------
  function renderCal15() {
    const root = document.getElementById('cal15-root'); if (!root) return;
    const m = curMgr(), sq = squadOf(m).filter(Boolean), ord = ['gk', 'def', 'mid', 'fwd'];
    const ps = sq.slice().sort((a, b) => ord.indexOf(a.cls) - ord.indexOf(b.cls) || b.epH.reduce((x, y) => x + y, 0) - a.epH.reduce((x, y) => x + y, 0));
    const lvl = v => v <= 0.05 ? 'h0' : v < 1.5 ? 'h1' : v < 2.5 ? 'h2' : v < 3.5 ? 'h3' : v < 4.5 ? 'h4' : 'h5';
    const cell = (p, g, k) => { const fx = fixturesFor(p.team, g), v = epAt(p, k);
      return `<td class="hm ${fx.length ? lvl(v) : 'h0'}" title="${nwEsc(shortName(p.name))} J${g}: ${fx.length ? fxLabel(p, g).txt : 'sem jogo'} · ≈${f1(v)}">${fx.length ? `<span class="hm-o">${fx.map(f => SHORT(f.opp) + (f.home ? ' C' : ' F')).join(' + ')}</span><span class="hm-v">${f1(v)}</span>` : '<span class="hm-o">sem jogo</span>'}</td>`; };
    root.innerHTML = `<div class="card-head"><div><h2>O calendário do teu plantel</h2><div class="card-sub">Os teus 15 nas próximas ${HZ.length} jornadas: adversário (C casa, F fora) e pontos esperados. Verde = bom, vermelho = mau. Toca num nome para abrir a ficha.</div></div></div>
      <div class="table-scroll"><table class="hm-tab"><thead><tr><th>Jogador</th>${HZ.map(g => `<th>J${g}</th>`).join('')}<th class="num">Total</th></tr></thead><tbody>
      ${ps.map(p => `<tr><td class="hm-p"><button type="button" class="linkish" data-pid="${p.id}">${nwEsc(shortName(p.name))}</button><span class="note"> ${POS_SHORT[p.cls]} · ${SHORT(p.team)}</span></td>${HZ.map((g, k) => cell(p, g, k)).join('')}<td class="num"><b>${f1(p.epH.reduce((x, y) => x + y, 0))}</b></td></tr>`).join('')}
      <tr class="hm-sum"><td><b>O teu melhor onze</b></td>${HZ.map((g, k) => `<td class="num"><b>≈${f1(xiValueW(sq, k))}</b></td>`).join('')}<td class="num"><b>≈${f1(HZ.reduce((s, g, k) => s + xiValueW(sq, k), 0))}</b></td></tr>
      </tbody></table></div>
      <div class="hm-leg"><span class="hm h1">&lt;1,5</span><span class="hm h2">1,5-2,5</span><span class="hm h3">2,5-3,5</span><span class="hm h4">3,5-4,5</span><span class="hm h5">4,5+</span><span class="note">pontos esperados</span></div>`;
  }
  function v71Refresh() {
    try { renderDecLine(); } catch (e) { console.error(e); }
    try { lazyRender('epoca/decisoes', renderDecisoes); } catch (e) { console.error(e); }
    try { lazyRender('semana/antesdepois', renderAntesDepois); } catch (e) { console.error(e); }
    try { lazyRender('jogos/plantelcal', renderCal15); } catch (e) { console.error(e); }
  }
  var V71_READY = true;
  v71Refresh();

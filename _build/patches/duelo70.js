
  // ===================================================================
  // V70 (10 dez 2026) — Duelo Bruno vs Marco e palpites da jornada. Rivais › Duelo + um cartão no Resumo.
  // Palpites em localStorage 'fpl-palpites' = {bruno: {"15": {win, cap, top, pts, t}}, marco: {…}} — vão para a
  // nuvem (NUVEM.CHAVES, 'mgr'): cada gestor só grava os dele (com o código), e lê os dos dois. Os do outro só
  // aparecem depois do deadline. Corrigidos sozinhos com os dados oficiais (live.json, rivals.json, aovivo.json,
  // ou o bloco de dados): quem fez mais pontos (menos hits), o capitão do outro, o melhor jogador e os teus pontos.
  // ===================================================================
  var PG_KEY = 'fpl-palpites';
  var PG_NM = {bruno: 'Bruno', marco: 'Marco'};
  var PG_PTS = {win: 3, cap: 2, top: 3, topNear: 1, pts: 3, ptsNear: 1};
  function pgOther(m) { return m === 'bruno' ? 'marco' : 'bruno'; }
  function pgLoad() { try { const o = JSON.parse(localStorage.getItem(PG_KEY) || 'null'); return o && typeof o === 'object' && !Array.isArray(o) ? o : {}; } catch (e) { return {}; } }
  function pgOf(m, g) { const o = pgLoad(); return (o[m] || {})[g] || null; }
  function pgSet(m, g, k, v) {
    const o = pgLoad(); o[m] = o[m] && typeof o[m] === 'object' ? o[m] : {};
    const x = Object.assign({}, o[m][g] || {}); if (v === null || v === '' || v === undefined) delete x[k]; else x[k] = v;
    x.t = Date.now(); o[m][g] = x;
    try { localStorage.setItem(PG_KEY, JSON.stringify(o)); } catch (e) {}
  }
  const pgDone = x => !!(x && x.win && x.cap && x.top && x.pts != null);
  function pgDeadline(g) {
    if (g === GW_META.next) return Date.parse(GW_META.deadline);
    const L = window.__LIVE, ev = L && (L.events || []).find(e => e.id === g);
    return ev && ev.deadline ? Date.parse(ev.deadline) : null;
  }
  // a jornada dos palpites: a 1.ª com o deadline ainda por passar (se a app já a conhece)
  function pgTarget() { for (let g = GW_META.next; g <= Math.min(38, GW_META.next + 2); g++) { const d = pgDeadline(g); if (d && d > Date.now()) return g; } return null; }
  function pgOpen(g) { const d = pgDeadline(g); return !!d && d > Date.now(); }
  // a jornada do duelo: a dos palpites, ou a que está a decorrer (deadline passado, ainda sem a seguinte)
  function pgDuelGw() { return pgTarget() || GW_META.next; }
  function pgFinal(g) {
    const L = window.__LIVE, ev = L && (L.events || []).find(e => e.id === g);
    if (ev) return !!ev.finished;
    if (AV.d && +AV.d.event === g) return !!(AV.d.finished && AV.d.checked);
    return g < GW_META.last || (g === GW_META.last && !GW_META.lastProvisional);
  }
  // pontos do gestor na jornada (menos hits); live = ainda a decorrer
  function pgMgrPts(m, g) {
    const e = CMP_ENTRY[m];
    if (AV.d && +AV.d.event === g && AV.d.entries[e] && !(AV.d.finished && AV.d.checked)) { const t = avTeam(e); if (t) return {v: t.net, live: true}; }
    const L = window.__LIVE, x = L && L.entries && L.entries[e];
    const h = x && (x.history || []).find(r => r.event === g);
    if (h) return {v: h.points - (h.event_transfers_cost || 0), live: false};
    if (AV.d && +AV.d.event === g && AV.d.entries[e]) { const t = avTeam(e); if (t) return {v: t.net, live: false}; }
    const H = (m === 'bruno' ? HISTORY : MARCO_HISTORY).find(r => r.gw === g);
    return H && H.points != null ? {v: H.points, live: false} : null;
  }
  function pgCap(m, g) {
    const e = CMP_ENTRY[m];
    try { const R = typeof RIVF !== 'undefined' && RIVF.data && RIVF.data.entries && RIVF.data.entries[e]; if (R && R.gws && R.gws[g]) return R.gws[g].c; } catch (err) {}
    const L = window.__LIVE, x = L && L.entries && L.entries[e];
    if (x && x.picks && x.picks.event === g) return x.picks.captain;
    if (AV.d && +AV.d.event === g && AV.d.entries[e]) { const p = AV.d.entries[e].picks.find(q => q[3]); if (p) return p[0]; }
    if (GW_META.squadsGw === g && LEAGUE_SQUADS[e]) { const p = FULL_POOL_BY_NAME[LEAGUE_SQUADS[e].c]; if (p) return p.id; }
    return null;
  }
  function pgPlayerPts(id, g) {
    if (AV.d && +AV.d.event === g) { const a = AV.d.el[id]; if (a) return a[0] + (a[2] || 0); }
    const p = FULL_POOL_BY_ID[id];
    if (p && g <= GW_META.last && p.ptsGw && p.ptsGw[g - 1] != null) return p.ptsGw[g - 1];
    try { const h = LAB.hist[g]; if (h && h.points && h.points[id]) return h.points[id][0]; } catch (e) {}
    return null;
  }
  function pgTop(g) {
    let best = -1, ids = [];
    const consider = (id, v) => { if (v == null) return; if (v > best) { best = v; ids = [id]; } else if (v === best) ids.push(id); };
    if (AV.d && +AV.d.event === g) Object.keys(AV.d.el).forEach(id => consider(+id, AV.d.el[id][0] + (AV.d.el[id][2] || 0)));
    else if (g <= GW_META.last) FULL_POOL.forEach(p => consider(p.id, p.ptsGw ? p.ptsGw[g - 1] : null));
    else { try { const h = LAB.hist[g]; if (h && h.points) Object.keys(h.points).forEach(id => consider(+id, h.points[id][0])); } catch (e) {} }
    return best >= 0 ? {pts: best, ids} : null;
  }
  // corrige os palpites de m na jornada g (só quando a jornada acabou)
  function pgScore(m, g) {
    const x = pgOf(m, g); if (!x || !pgFinal(g)) return null;
    const o = pgOther(m), pm = pgMgrPts(m, g), po = pgMgrPts(o, g), cap = pgCap(o, g), top = pgTop(g);
    const out = {tot: 0, parts: {}};
    if (x.win && pm && po) { const w = pm.v > po.v ? m : po.v > pm.v ? o : 'empate'; out.parts.win = x.win === w ? PG_PTS.win : 0; }
    if (x.cap && cap) out.parts.cap = +x.cap === +cap ? PG_PTS.cap : 0;
    if (x.top && top) { const v = pgPlayerPts(+x.top, g); out.parts.top = top.ids.includes(+x.top) ? PG_PTS.top : (v != null && v >= 10 ? PG_PTS.topNear : 0); }
    if (x.pts != null && pm) { const d = Math.abs(+x.pts - pm.v); out.parts.pts = d <= 3 ? PG_PTS.pts : d <= 8 ? PG_PTS.ptsNear : 0; }
    out.tot = Object.values(out.parts).reduce((a, b) => a + b, 0);
    return out;
  }
  function pgTable() {
    const o = pgLoad(), gs = [...new Set([...Object.keys(o.bruno || {}), ...Object.keys(o.marco || {})].map(Number))].filter(g => g > 0).sort((a, b) => a - b);
    const rows = gs.map(g => ({g, fin: pgFinal(g), b: pgScore('bruno', g), m: pgScore('marco', g)}));
    const tot = {bruno: 0, marco: 0}; rows.forEach(r => { if (r.b) tot.bruno += r.b.tot; if (r.m) tot.marco += r.m.tot; });
    return {rows, tot};
  }
  // o duelo da época: pontos de cada jornada (menos hits)
  function duelSeason() {
    const R = [];
    for (let g = 1; g <= Math.max(GW_META.last, (AV.d && +AV.d.event) || 0); g++) {
      const b = pgMgrPts('bruno', g), m = pgMgrPts('marco', g); if (!b || !m) continue;
      R.push({g, b: b.v, m: m.v, live: b.live || m.live});
    }
    const done = R.filter(r => !r.live), w = {bruno: 0, marco: 0, empate: 0};
    done.forEach(r => { w[r.b > r.m ? 'bruno' : r.m > r.b ? 'marco' : 'empate']++; });
    return {R, w, totB: done.reduce((s, r) => s + r.b, 0), totM: done.reduce((s, r) => s + r.m, 0)};
  }
  // previsão do duelo (plantéis de agora): pontos esperados, % de ganhar, diferenças
  var DUEL_C = {};
  function duelPreview(g) {
    const gi = Math.max(0, HZ.indexOf(g));
    const A = squadOf('bruno').filter(Boolean), B = squadOf('marco').filter(Boolean);
    const key = g + '|' + A.map(p => p.id).join(',') + '|' + B.map(p => p.id).join(',');
    if (DUEL_C.key === key) return DUEL_C.v;
    const XA = pickXi(A, gi), XB = pickXi(B, gi);
    const T = X => ({xi: X.xi, bench: [...X.benchGk, ...X.benchOut], caps: [{cap: X.cap, vice: X.vice, w: 1}]});
    let pw = null;
    try { if (gi === 0) { const S = labSim([T(XA), T(XB)], 7070); const r = labVs(S[0], S[1]); pw = {b: r.pw, d: r.pd, m: r.pl}; } } catch (e) { console.error(e); }
    const ia = new Set(A.map(p => p.id)), ib = new Set(B.map(p => p.id));
    const by = (L, set) => L.filter(p => !set.has(p.id)).sort((x, y) => epAt(y, gi) - epAt(x, gi));
    const v = {gi, XA, XB, eA: xiValueW(A, gi), eB: xiValueW(B, gi), pw, onlyA: by(A, ib), onlyB: by(B, ia), both: A.filter(p => ib.has(p.id)).length};
    DUEL_C = {key, v}; return v;
  }
  const pgN = id => { const p = FULL_POOL_BY_ID[id]; return p ? nwEsc(shortName(p.name)) : '—'; };
  const pgPct = x => Math.round(x * 100) + '%';
  function pgCloudTxt(m) {
    const N = typeof NUVEM !== 'undefined' && NUVEM.N;
    if (!N || !N.ativo) return 'Guardado neste aparelho.';
    if (N.ok.includes(m)) return '☁️ Guardado — o ' + PG_NM[pgOther(m)] + ' vê-o depois do deadline.';
    return `Fica só neste aparelho até desbloqueares o ${PG_NM[m]} (o ${PG_NM[pgOther(m)]} não o vê). <button type="button" class="btn small" data-pg-unlock="${m}">Desbloquear ${PG_NM[m]}</button>`;
  }
  // ---------- o cartão do duelo (Resumo e topo do separador) ----------
  function duelCardHtml(full) {
    const g = pgDuelGw(), S = duelSeason(), last = S.R.filter(r => !r.live).slice(-1)[0];
    const liveRow = S.R.find(r => r.live && r.g === g);
    let mid;
    if (liveRow) {
      mid = `<div class="duel-vs"><div class="duel-side${liveRow.b > liveRow.m ? ' lead' : ''}"><span class="duel-n">Bruno</span><span class="duel-big">${liveRow.b}</span></div><div class="duel-x"><span class="av-dot">AO VIVO</span></div><div class="duel-side${liveRow.m > liveRow.b ? ' lead' : ''}"><span class="duel-n">Marco</span><span class="duel-big">${liveRow.m}</span></div></div>`;
    } else {
      const P = duelPreview(g);
      mid = `<div class="duel-vs"><div class="duel-side${P.eA > P.eB ? ' lead' : ''}"><span class="duel-n">Bruno</span><span class="duel-big">≈${f1(P.eA)}</span><span class="note">cap. ${pgN(P.XA.cap.id)}</span></div><div class="duel-x">vs</div><div class="duel-side${P.eB > P.eA ? ' lead' : ''}"><span class="duel-n">Marco</span><span class="duel-big">≈${f1(P.eB)}</span><span class="note">cap. ${pgN(P.XB.cap.id)}</span></div></div>`
        + (P.pw ? `<div class="duel-bar" role="img" aria-label="Bruno ganha ${pgPct(P.pw.b)}, Marco ganha ${pgPct(P.pw.m)}"><span class="b" style="width:${(P.pw.b * 100).toFixed(1)}%"></span><span class="d" style="width:${(P.pw.d * 100).toFixed(1)}%"></span><span class="m" style="width:${(P.pw.m * 100).toFixed(1)}%"></span></div><p class="note duel-pw">Bruno ganha ${pgPct(P.pw.b)} das vezes · Marco ${pgPct(P.pw.m)}${P.pw.d >= 0.01 ? ` · empate ${pgPct(P.pw.d)}` : ''} (3 000 simulações, plantéis de agora)</p>` : '');
    }
    const me = curMgr(), tg = pgTarget(), mine = tg ? pgOf(me, tg) : null, his = tg ? pgOf(pgOther(me), tg) : null;
    const pgLine = tg ? `<p class="duel-pg">${pgDone(mine) ? `✓ Os teus palpites da J${tg} estão feitos` : `<b>Faltam os teus palpites da J${tg}</b>`} · o ${PG_NM[pgOther(me)]} ${pgDone(his) ? 'já fez os dele ✓' : 'ainda não fez os dele'}</p>` : '';
    const T = pgTable(), lead = T.tot.bruno === T.tot.marco ? 'empatados' : (T.tot.bruno > T.tot.marco ? 'Bruno' : 'Marco') + ' à frente';
    return `<div class="card-head"><div><h2>⚔️ Duelo Bruno vs Marco · J${g}</h2><div class="card-sub">${liveRow ? 'Pontos ao vivo (menos hits)' : 'Pontos esperados com os plantéis de agora; muda se alguém fizer trocas'}</div></div></div>
      ${mid}
      <p class="duel-season">${last ? `J${last.g}: <b>${last.b > last.m ? 'ganhou o Bruno' : last.m > last.b ? 'ganhou o Marco' : 'empate'}</b>, ${Math.max(last.b, last.m)}-${Math.min(last.b, last.m)}. ` : ''}Na época: Bruno <b>${S.w.bruno}</b> · Marco <b>${S.w.marco}</b>${S.w.empate ? ` · ${S.w.empate} empate${S.w.empate > 1 ? 's' : ''}` : ''} (pontos: ${S.totB}-${S.totM}).${T.rows.some(r => r.b || r.m) ? ` Palpites: Bruno ${T.tot.bruno} · Marco ${T.tot.marco} (${lead}).` : ''}</p>
      ${pgLine}
      ${full ? '' : `<div class="duel-acts"><button type="button" class="btn${tg && !pgDone(mine) ? ' primary' : ''}" data-goto="competicao" data-goto-sub="duelo">${tg && !pgDone(mine) ? 'Fazer os palpites' : 'Ver o duelo e os palpites'}</button></div>`}`;
  }
  function renderDuelResumo() {
    const el = document.getElementById('duelo-resumo'); if (!el) return;
    try { el.innerHTML = duelCardHtml(false); el.hidden = false; } catch (e) { console.error(e); el.hidden = true; }
  }
  // ---------- o formulário dos palpites ----------
  function pgFormHtml(m, g) {
    const o = pgOther(m), x = pgOf(m, g) || {}, gi = Math.max(0, HZ.indexOf(g));
    const ep = p => f1(epAt(p, gi));
    const other = squadOf(o).filter(Boolean).slice().sort((a, b) => epAt(b, gi) - epAt(a, gi));
    const top = FULL_POOL.filter(p => p.status !== 'u' && epAt(p, gi) > 0).sort((a, b) => epAt(b, gi) - epAt(a, gi)).slice(0, 60);
    if (x.top && !top.some(p => p.id === +x.top) && FULL_POOL_BY_ID[x.top]) top.push(FULL_POOL_BY_ID[x.top]);
    const opt = (p, sel) => `<option value="${p.id}"${+sel === p.id ? ' selected' : ''}>${nwEsc(shortName(p.name))} (${SHORT(p.team)}) · ≈${ep(p)}</option>`;
    const seg = ['bruno', 'empate', 'marco'].map(k => `<button type="button" class="seg-btn" data-pg="win" data-v="${k}" aria-pressed="${x.win === k}">${k === 'empate' ? 'Empate' : PG_NM[k]}</button>`).join('');
    return `<div class="pg-form" data-pg-gw="${g}">
      <div class="pg-q"><div class="pg-l"><b>1. Quem faz mais pontos na J${g}?</b><span class="note">${PG_PTS.win} pts · conta com os hits</span></div><div class="seg pg-seg">${seg}</div></div>
      <div class="pg-q"><div class="pg-l"><b>2. Quem vai ser o capitão do ${PG_NM[o]}?</b><span class="note">${PG_PTS.cap} pts</span></div>
        <select class="pg-sel" data-pg="cap"><option value="">Escolhe…</option><optgroup label="Plantel do ${PG_NM[o]} (pontos esperados)">${other.map(p => opt(p, x.cap)).join('')}</optgroup></select></div>
      <div class="pg-q"><div class="pg-l"><b>3. Quem vai ser o melhor jogador da J${g}?</b><span class="note">${PG_PTS.top} pts se fizer mais pontos do que todos (empates contam) · ${PG_PTS.topNear} pt se fizer 10 ou mais</span></div>
        <select class="pg-sel" data-pg="top"><option value="">Escolhe…</option>${top.map(p => opt(p, x.top)).join('')}</select></div>
      <div class="pg-q"><div class="pg-l"><b>4. Quantos pontos vais fazer?</b><span class="note">${PG_PTS.pts} pts se acertares com 3 de diferença · ${PG_PTS.ptsNear} pt com 8</span></div>
        <input class="pg-num" type="number" inputmode="numeric" min="0" max="250" data-pg="pts" value="${x.pts != null ? x.pts : ''}" placeholder="ex.: 55"></div>
      <p class="note pg-cloud">${pgDone(x) ? '✓ Palpites completos. ' : 'Guarda-se sozinho à medida que escolhes. '}${pgCloudTxt(m)} Podes mudar até ao deadline (${nwEsc(GW_META.next === g ? GW_META.deadlineLabel : 'J' + g)}).</p>
    </div>`;
  }
  // os palpites dos dois numa jornada fechada (ou já depois do deadline)
  function pgGwHtml(g) {
    const fin = pgFinal(g), xb = pgOf('bruno', g) || {}, xm = pgOf('marco', g) || {}, sb = pgScore('bruno', g), sm = pgScore('marco', g);
    const pb = pgMgrPts('bruno', g), pm = pgMgrPts('marco', g), top = fin ? pgTop(g) : null;
    const cell = (x, s, k, txt) => `<td>${x[k] != null && x[k] !== '' ? txt : '<span class="note">—</span>'}${s && s.parts[k] != null ? ` <span class="pg-pt${s.parts[k] ? ' ok' : ''}">${s.parts[k] ? '+' + s.parts[k] : '0'}</span>` : ''}</td>`;
    const winTxt = v => v === 'empate' ? 'Empate' : PG_NM[v] || '—';
    const real = {
      win: pb && pm ? (pb.v > pm.v ? 'Bruno' : pm.v > pb.v ? 'Marco' : 'Empate') + ` (${pb.v}-${pm.v}${pb.live ? ', ao vivo' : ''})` : '—',
      capM: (c => c ? pgN(c) : '—')(pgCap('marco', g)), capB: (c => c ? pgN(c) : '—')(pgCap('bruno', g)),
      top: top ? top.ids.slice(0, 3).map(pgN).join(', ') + ` (${top.pts})` : '—'};
    return `<div class="table-scroll"><table class="pg-tab"><thead><tr><th>J${g}</th><th>Bruno</th><th>Marco</th><th>${fin ? 'O que aconteceu' : 'Por agora'}</th></tr></thead><tbody>
      <tr><td>Quem faz mais pontos</td>${cell(xb, sb, 'win', winTxt(xb.win))}${cell(xm, sm, 'win', winTxt(xm.win))}<td>${real.win}</td></tr>
      <tr><td>Capitão do outro</td>${cell(xb, sb, 'cap', pgN(xb.cap) + ' <span class="note">(do Marco)</span>')}${cell(xm, sm, 'cap', pgN(xm.cap) + ' <span class="note">(do Bruno)</span>')}<td>Marco: ${real.capM}<br>Bruno: ${real.capB}</td></tr>
      <tr><td>Melhor jogador</td>${cell(xb, sb, 'top', pgN(xb.top) + (fin && xb.top ? ` <span class="note">(${pgPlayerPts(+xb.top, g) ?? '?'})</span>` : ''))}${cell(xm, sm, 'top', pgN(xm.top) + (fin && xm.top ? ` <span class="note">(${pgPlayerPts(+xm.top, g) ?? '?'})</span>` : ''))}<td>${real.top}</td></tr>
      <tr><td>Pontos do próprio</td>${cell(xb, sb, 'pts', nwEsc(xb.pts))}${cell(xm, sm, 'pts', nwEsc(xm.pts))}<td>Bruno ${pb ? pb.v : '—'} · Marco ${pm ? pm.v : '—'}</td></tr>
      ${fin ? `<tr class="pg-sum"><td><b>Total</b></td><td><b>${sb ? sb.tot : 0}</b></td><td><b>${sm ? sm.tot : 0}</b></td><td></td></tr>` : ''}
    </tbody></table></div>${fin ? '' : '<p class="note">A correção é feita sozinha quando a jornada acabar.</p>'}`;
  }
  function renderDuelo() {
    const root = document.getElementById('duelo-root'); if (!root) return;
    const m = curMgr(), o = pgOther(m), tg = pgTarget(), g = pgDuelGw(), P = duelPreview(g), S = duelSeason(), T = pgTable();
    const cards = (L, set) => L.length ? playerCards(L.slice(0, 3), p => ({note: `≈${f1(epAt(p, P.gi))} pts na J${g}${set && set.has(p.id) ? ' · no onze' : ''}`})) : '<p class="note">Nenhum.</p>';
    const xiA = new Set(P.XA.xi.map(p => p.id)), xiB = new Set(P.XB.xi.map(p => p.id));
    let h = `<section class="card duel-card">${duelCardHtml(true)}</section>`;
    // palpites
    if (tg) {
      const his = pgOf(o, tg);
      h += `<section class="card" id="pg-card"><div class="card-head"><div><h2>Os teus palpites da J${tg} · ${PG_NM[m]}</h2><div class="card-sub">Estás a jogar como <b>${PG_NM[m]}</b> (muda no topo). O ${PG_NM[o]} ${pgDone(his) ? '<b>já fez os dele ✓</b>' : 'ainda não fez os dele'} — vês o que escolheu depois do deadline.</div></div></div>${pgFormHtml(m, tg)}</section>`;
    }
    const shown = [...new Set([...(tg ? [] : [g]), ...T.rows.map(r => r.g)])].filter(x => x !== tg && !pgOpen(x)).sort((a, b) => b - a);
    if (shown.length) {
      const cur = shown[0];
      h += `<section class="card"><div class="card-head"><div><h2>Palpites da J${cur}</h2><div class="card-sub">${pgFinal(cur) ? 'Corrigidos com os dados oficiais da FPL.' : 'O deadline já passou: já se vê o que cada um escolheu.'}</div></div></div>${pgGwHtml(cur)}
        ${shown.length > 1 ? `<details class="pg-old"><summary>Jornadas anteriores</summary>${shown.slice(1).map(pgGwHtml).join('')}</details>` : ''}</section>`;
    }
    // classificação dos palpites
    const rowsF = T.rows.filter(r => r.fin && (r.b || r.m));
    h += `<section class="card"><div class="card-head"><div><h2>Classificação dos palpites</h2><div class="card-sub">Por jornada: quem ganha ${PG_PTS.win} · capitão do outro ${PG_PTS.cap} · melhor jogador ${PG_PTS.top} (ou ${PG_PTS.topNear} se fizer 10+) · os teus pontos ${PG_PTS.pts} (±3) ou ${PG_PTS.ptsNear} (±8). Máximo 11 por jornada.</div></div></div>
      ${rowsF.length ? `<div class="duel-vs small"><div class="duel-side${T.tot.bruno > T.tot.marco ? ' lead' : ''}"><span class="duel-n">Bruno</span><span class="duel-big">${T.tot.bruno}</span></div><div class="duel-x">pts</div><div class="duel-side${T.tot.marco > T.tot.bruno ? ' lead' : ''}"><span class="duel-n">Marco</span><span class="duel-big">${T.tot.marco}</span></div></div>
        <div class="table-scroll"><table class="pg-tab"><thead><tr><th>Jornada</th><th class="num">Bruno</th><th class="num">Marco</th></tr></thead><tbody>${rowsF.slice().reverse().map(r => `<tr><td>J${r.g}</td><td class="num">${r.b ? r.b.tot : '—'}</td><td class="num">${r.m ? r.m.tot : '—'}</td></tr>`).join('')}</tbody></table></div>`
        : `<p class="note">Ainda não há jornadas corrigidas. A primeira conta quando a J${tg || g} acabar.</p>`}</section>`;
    // diferenças
    h += `<section class="card"><div class="card-head"><div><h2>O que decide o duelo da J${g}</h2><div class="card-sub">${P.both} jogadores em comum (esses anulam-se). Os 3 de cada lado que só um tem, por pontos esperados:</div></div></div>
      <div class="duel-cols"><div><h3>Só o Bruno tem</h3>${cards(P.onlyA, xiA)}</div><div><h3>Só o Marco tem</h3>${cards(P.onlyB, xiB)}</div></div></section>`;
    // a época
    h += `<section class="card"><div class="card-head"><div><h2>O duelo na época</h2><div class="card-sub">Pontos de cada jornada, menos hits. Bruno ${S.w.bruno} · Marco ${S.w.marco}${S.w.empate ? ` · ${S.w.empate} empate${S.w.empate > 1 ? 's' : ''}` : ''} · total ${S.totB}-${S.totM}</div></div></div>
      <div class="duel-strip">${S.R.map(r => `<span class="ds ${r.b > r.m ? 'b' : r.m > r.b ? 'm' : 'e'}${r.live ? ' live' : ''}" title="J${r.g}: Bruno ${r.b} - ${r.m} Marco"><i>J${r.g}</i>${r.b}-${r.m}</span>`).join('')}</div>
      <p class="note">Azul: ganhou o Bruno · laranja: ganhou o Marco · cinzento: empate.</p></section>`;
    root.innerHTML = h;
  }
  function duelRefresh() {
    try { renderDuelResumo(); } catch (e) { console.error(e); }
    try { lazyRender('competicao/duelo', renderDuelo); } catch (e) { console.error(e); }
  }
  // gravar os palpites (sem botão: guarda à medida que se escolhe)
  document.addEventListener('click', ev => {
    const u = ev.target.closest('[data-pg-unlock]'); if (u) { try { NUVEM.desbloqueia(u.dataset.pgUnlock).then(() => duelRefresh()); } catch (e) {} return; }
    const b = ev.target.closest('.pg-form [data-pg="win"]'); if (!b) return;
    const g = +b.closest('.pg-form').dataset.pgGw; if (!pgOpen(g)) { duelRefresh(); return; }
    pgSet(curMgr(), g, 'win', b.dataset.v); duelRefresh();
  });
  document.addEventListener('change', ev => {
    const s = ev.target.closest('.pg-form [data-pg]'); if (!s || s.dataset.pg === 'win') return;
    const g = +s.closest('.pg-form').dataset.pgGw; if (!pgOpen(g)) { duelRefresh(); return; }
    let v = s.value; if (s.dataset.pg === 'pts') { v = v === '' ? null : Math.max(0, Math.min(250, Math.round(+v))); if (Number.isNaN(v)) v = null; } else v = v ? +v : null;
    pgSet(curMgr(), g, s.dataset.pg, v); duelRefresh();
  });
  var DUELO_READY = true;
  duelRefresh();

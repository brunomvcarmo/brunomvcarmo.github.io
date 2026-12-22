
  // ===================================================================
  // V93 (22 dez 2026): planeador de trocas e chips juntos. Um só motor (pl93Search) para o plano, o «Usar ou guardar»,
  // o Plano automático e as chips: testa todas as ordens das chips que ainda se podem usar (uma por jornada, até ao prazo
  // da metade da época) e, em cada uma, as trocas jornada a jornada. O resultado vem já feito no bloco `const PLANO`
  // (_build/pool/plano.py, no fim do `atualizar.py gerar`); «Refazer as contas» volta a correr o motor no aparelho.
  // ===================================================================
  var PL93 = {live: {}, busy: false};
  var PL93_TIE = 1;          // duas ordens de chips a menos de 1 pt são um empate
  var PL93_CODE = {wildcard: 'wc', freehit: 'fh', bboost: 'bb', '3xc': 'tc'};
  // chips que ainda se podem usar nesta metade e a última jornada para isso; na 2.ª metade só quando o prazo está à vista
  function pl93Chips(mgr) {
    const n = GW_META.next, end = n <= 19 ? 19 : 38, last = HZ[HZ.length - 1];
    if (last < end) return {chips: [], end};
    let used = []; try { used = (LEAGUE_SQUADS[CMP_ENTRY[mgr]].chips || []).filter(([, g]) => (g <= 19) === (end === 19) && g < n).map(([c]) => PL93_CODE[c]); } catch (e) {}
    return {chips: ['wc', 'fh', 'bb', 'tc'].filter(c => !used.includes(c)), end};
  }
  function pl93Sig(mgr) { const st = SQUAD_STATE[mgr]; return GW_META.next + '|' + st.players.map(x => x.id).sort((a, b) => a - b).join(',') + '|' + st.ft + '|' + pl93Chips(mgr).chips.join(''); }
  // o motor: valores em tabelas simples para ser rápido (no telemóvel também)
  function pl93Engine(mgr, opt) {
    opt = opt || {};
    const st = SQUAD_STATE[mgr], N = HZ.length, K = {gk: 0, def: 1, mid: 2, fwd: 3}, wf = opt.wf || null;
    const EP = new Map(), CL = new Map(), TM = new Map(), PR = new Map();
    const add = p => { if (EP.has(p.id)) return; const e = []; for (let k = 0; k < N; k++) e.push(wf ? wf(p, k) : epAt(p, k)); EP.set(p.id, e); CL.set(p.id, K[p.cls]); TM.set(p.id, p.team); PR.set(p.id, p.price); };
    FULL_POOL.forEach(add); st.players.forEach(x => { const p = FULL_POOL_BY_ID[x.id]; if (p) add(p); });
    const buf = [[], [], [], []];
    // [onze + capitão, soma dos 15, capitão] de um plantel na jornada k
    const val = (ids, k) => {
      buf[0].length = buf[1].length = buf[2].length = buf[3].length = 0; let tot = 0, cap = 0;
      for (let i = 0; i < ids.length; i++) { const v = EP.get(ids[i])[k]; buf[CL.get(ids[i])].push(v); tot += v; }
      for (let c = 0; c < 4; c++) buf[c].sort((a, b) => b - a);
      let best = 0;
      for (let f = 0; f < FORMATIONS.length; f++) {
        const F = FORMATIONS[f]; if (buf[1].length < F[0] || buf[2].length < F[1] || buf[3].length < F[2] || !buf[0].length) continue;
        let s = buf[0][0], m = s;
        for (let c = 0; c < 3; c++) { const a = buf[c + 1]; if (a[0] > m) m = a[0]; for (let i = 0; i < F[c]; i++) s += a[i]; }
        if (s + m > best) { best = s + m; cap = m; }
      }
      return [best, tot, cap];
    };
    // pontos do plantel na jornada k com a chip dessa jornada (o Free Hit usa outra equipa: ver fhTeam)
    const pts = (ids, k, chip) => { const v = val(ids, k); return chip === 'bb' ? v[1] + v[2] : chip === 'tc' ? v[0] + v[2] : v[0]; };
    const okTeam = (ids, budget) => { let c = 0; const cl = {}; for (const id of ids) { c += PR.get(id); const t = TM.get(id); cl[t] = (cl[t] || 0) + 1; if (cl[t] > 3) return false; } return c <= budget + 1e-9; };
    const free = FULL_POOL.filter(p => p.status === 'a' || (p.status === 'd' && (p.chance || 0) >= 75));
    const pool = (gis, extra) => {   // candidatos por posição para uma equipa nova: os melhores, os de melhor valor por milhão e os mais baratos que jogam
      const tv = p => { const e = EP.get(p.id); let s = 0; gis.forEach(k => { s += e[k]; }); return s + (extra != null ? e[extra] : 0); };
      return ['gk', 'def', 'mid', 'fwd'].map(c => {
        const a = free.filter(p => p.cls === c && ((p.mins || 0) >= 150 || EP.get(p.id)[gis[0]] >= 3)), S = new Set();
        a.slice().sort((x, y) => tv(y) - tv(x)).slice(0, 22).forEach(p => S.add(p.id));
        a.slice().sort((x, y) => tv(y) / y.price - tv(x) / x.price).slice(0, 14).forEach(p => S.add(p.id));
        a.slice().sort((x, y) => x.price - y.price || tv(y) - tv(x)).slice(0, 4).forEach(p => S.add(p.id));
        return [...S];
      });
    };
    // melhor equipa de 15 para as jornadas gis (bb = jornada do Bench Boost, onde contam os 15); procura com recomeços sempre iguais
    const teamCache = new Map();
    const bestTeam = (gis, budget, chipOf) => {
      const b10 = Math.floor(budget * 10 + 1e-6) / 10, key = gis.join('') + '|' + b10 + '|' + gis.map(k => chipOf[k] || '').join(',');
      if (teamCache.has(key)) return teamCache.get(key);
      const bbK = gis.find(k => chipOf[k] === 'bb'), C = pool(gis, bbK), V = q => { let s = 0; for (const k of gis) s += pts(q, k, chipOf[k]); return s + 0.02 * val(q, gis[0])[1]; };
      let r = 1517 + gis.length; const rnd = () => { r = (r + 0x6D2B79F5) | 0; let t = Math.imul(r ^ (r >>> 15), 1 | r); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
      const climb = ps => {
        let v = V(ps);
        for (;;) {
          let bq = null, bv = v + 1e-6;
          for (let i = 0; i < 15; i++) { const L = C[CL.get(ps[i])]; for (let j = 0; j < L.length; j++) { if (ps.includes(L[j])) continue; const q = ps.slice(); q[i] = L[j]; if (!okTeam(q, b10)) continue; const x = V(q); if (x > bv) { bv = x; bq = q; } } }
          if (!bq) return [ps, v]; ps = bq; v = bv;
        }
      };
      const start = [st.players.map(x => x.id)].filter(s => okTeam(s, b10)), cheap = [], cnt = [2, 5, 5, 3], cl = {};
      ['gk', 'def', 'mid', 'fwd'].forEach((c, ci) => { let n = 0; FULL_POOL.filter(p => p.cls === c && p.status === 'a').sort((a, b) => a.price - b.price || EP.get(b.id)[gis[0]] - EP.get(a.id)[gis[0]]).forEach(p => { if (n >= cnt[ci] || (cl[p.team] || 0) >= 3) return; cheap.push(p.id); cl[p.team] = (cl[p.team] || 0) + 1; n++; }); });
      if (cheap.length === 15 && okTeam(cheap, b10)) start.push(cheap);
      let B = null; start.forEach(s => { const x = climb(s); if (!B || x[1] > B[1]) B = x; });
      if (!B) { teamCache.set(key, null); return null; }
      for (let n = 0; n < (opt.restarts || 120); n++) {
        const ps = B[0].slice(), m = 2 + Math.floor(rnd() * 3);
        for (let a = 0; a < m; a++) for (let t = 0; t < 25; t++) { const i = Math.floor(rnd() * 15), L = C[CL.get(ps[i])], z = L[Math.floor(rnd() * L.length)]; if (ps.includes(z)) continue; const q = ps.slice(); q[i] = z; if (okTeam(q, b10)) { ps[i] = z; break; } }
        const x = climb(ps); if (x[1] > B[1] + 1e-6) B = x;
      }
      teamCache.set(key, B[0]); return B[0];
    };
    const cand = ['gk', 'def', 'mid', 'fwd'].map(c => { const t = p => EP.get(p.id).reduce((a, b) => a + b, 0); return free.filter(p => p.cls === c).sort((a, b) => t(b) - t(a)).slice(0, 28).map(p => p.id); });
    const ids0 = st.players.map(x => x.id), sell0 = Object.fromEntries(st.players.map(x => [x.id, x.sell]));
    // um cenário: chipOf = {índice da jornada: chip}; firstN = nº de trocas na 1.ª jornada (null = livre)
    const run = (chipOf, firstN) => {
      let beam = [{ids: ids0, sell: sell0, bank: st.bank, ft: st.ft, acc: 0, moves: [], hits: 0, by: [], teams: {}}];
      const worth = s => s.bank + s.ids.reduce((t, id) => t + (s.sell[id] != null ? s.sell[id] : PR.get(id)), 0);
      for (let k = 0; k < N; k++) {
        const chip = chipOf[k], next = [], fut = (ids, a) => { let s = 0; for (let g = a; g < N; g++) if (chipOf[g] !== 'fh') s += pts(ids, g, chipOf[g]); return s; };
        const wcAhead = (() => { for (let g = k + 1; g < N; g++) if (chipOf[g] === 'wc') return g; return -1; })();
        const futH = ids => { if (wcAhead < 0) return fut(ids, k + 1); let s = 0; for (let g = k + 1; g < wcAhead; g++) if (chipOf[g] !== 'fh') s += pts(ids, g, chipOf[g]); return s; };   // depois do Wildcard o plantel é outro
        const push = (s, o) => next.push(Object.assign(o, {h: o.acc + futH(o.ids) + ftKeep(o.ft)}));
        if (chip === 'fh') {
          beam.forEach(s => { const t = bestTeam([k], worth(s), {}); const v = t ? pts(t, k) : pts(s.ids, k); push(s, {ids: s.ids, sell: s.sell, bank: s.bank, ft: s.ft, acc: s.acc + v, moves: s.moves, hits: s.hits, by: [...s.by, v], teams: Object.assign({}, s.teams, {[HZ[k]]: t})}); });
        } else if (chip === 'wc') {
          const gis = []; for (let g = k; g < N; g++) if (chipOf[g] !== 'fh') gis.push(g);
          const ch = Object.assign({}, chipOf); delete ch[k];
          beam.slice(0, 4).forEach(s => { const w = worth(s), t = bestTeam(gis, w, ch); if (!t) return; const v = pts(t, k), sell = {}; t.forEach(id => { sell[id] = PR.get(id); });
            push(s, {ids: t, sell, bank: +(w - t.reduce((a, id) => a + PR.get(id), 0)).toFixed(1), ft: s.ft, acc: s.acc + v, moves: s.moves, hits: s.hits, by: [...s.by, v], teams: Object.assign({}, s.teams, {[HZ[k]]: t})}); });
        } else beam.forEach(s => {
          const clubs = {}; s.ids.forEach(id => { const t = TM.get(id); clubs[t] = (clubs[t] || 0) + 1; });
          const lim = wcAhead < 0 ? N : wcAhead, score = ids => { let a = 0; for (let g = k; g < lim; g++) if (chipOf[g] !== 'fh') a += pts(ids, g, chipOf[g]); return a; };
          const singles = [];
          s.ids.forEach((o, i) => cand[CL.get(o)].forEach(n => {
            if (s.ids.includes(n) || PR.get(n) > s.bank + s.sell[o] + 1e-9 || (TM.get(n) !== TM.get(o) && (clubs[TM.get(n)] || 0) >= 3)) return;
            const ids = s.ids.slice(); ids[i] = n; singles.push({out: o, in: n, ids, cost: PR.get(n) - s.sell[o], v: score(ids)});
          }));
          singles.sort((a, b) => b.v - a.v); const top = singles.slice(0, 7), opts = [{moves: [], ids: s.ids, cost: 0}];
          top.forEach(x => opts.push({moves: [{out: x.out, in: x.in}], ids: x.ids, cost: x.cost}));
          // a 2.ª troca: também as melhores de outro jogador do plantel (senão as 7 podem ser todas do mesmo)
          const alt = []; const seenO = new Set(); singles.forEach(x => { if (alt.length < 7 && !seenO.has(x.out)) { seenO.add(x.out); alt.push(x); } });
          const pair = [...new Set([...top, ...alt])];
          for (let a = 0; a < pair.length; a++) for (let b = a + 1; b < pair.length; b++) {
            const x = pair[a], y = pair[b]; if (x.out === y.out || x.in === y.in || x.cost + y.cost > s.bank + 1e-9) continue;
            const ids = s.ids.slice(); ids[ids.indexOf(x.out)] = x.in; ids[ids.indexOf(y.out)] = y.in;
            const cl = {}; let ok = true; ids.forEach(id => { const t = TM.get(id); cl[t] = (cl[t] || 0) + 1; if (cl[t] > 3) ok = false; });
            if (ok) opts.push({moves: [{out: x.out, in: x.in}, {out: y.out, in: y.in}], ids, cost: x.cost + y.cost});
          }
          opts.filter(o => k > 0 || firstN == null || o.moves.length === firstN).forEach(o => {
            const n = o.moves.length, hit = Math.max(0, n - s.ft) * 4, sell = Object.assign({}, s.sell); o.moves.forEach(m => { delete sell[m.out]; sell[m.in] = PR.get(m.in); });
            const v = pts(o.ids, k, chip) - hit;
            push(s, {ids: o.ids, sell, bank: +(s.bank - o.cost).toFixed(1), ft: Math.min(5, Math.max(0, s.ft - n) + 1), acc: s.acc + v, hits: s.hits + hit, by: [...s.by, v], teams: s.teams,
              moves: n ? [...s.moves, ...o.moves.map(m => ({gw: HZ[k], out: m.out, in: m.in, hit: hit > 0}))] : s.moves});
          });
        });
        const seen = new Set();
        beam = next.sort((a, b) => b.h - a.h).filter(s => { const q = s.ids.slice().sort((a, b) => a - b).join(',') + '|' + s.ft; if (seen.has(q)) return false; seen.add(q); return true; }).slice(0, opt.beam || 24);
        if (!beam.length) return null;
      }
      return beam.sort((a, b) => b.acc + ftKeep(b.ft) - a.acc - ftKeep(a.ft))[0];
    };
    const base = []; for (let k = 0; k < N; k++) base.push(pts(ids0, k));
    return {run, base, pts, val, bestTeam, budget: st.bank + st.players.reduce((t, x) => t + x.sell, 0)};
  }
  // todas as ordens: cada chip numa jornada diferente até ao prazo; se há mais chips do que jornadas, usa-se o máximo que der
  function pl93Orders(mgr) {
    const {chips, end} = pl93Chips(mgr), ks = HZ.map((g, k) => k).filter(k => HZ[k] <= end), max = Math.min(chips.length, ks.length), out = [];
    const rec = (i, m) => { if (i === chips.length) { if (Object.keys(m).length === max) out.push(Object.assign({}, m)); return; } rec(i + 1, m); ks.forEach(k => { if (m[k]) return; m[k] = chips[i]; rec(i + 1, m); delete m[k]; }); };
    rec(0, {}); return out.length ? out : [{}];
  }
  const pl93R = v => Math.round(v * 100) / 100;
  // um cenário com a regra das grátis (cada troca a mais só entra se render mais de FT_RULE): devolve o plano recomendado e as 3 opções
  function pl93Scenario(E, mgr, chipOf) {
    const st = SQUAD_STATE[mgr], b0 = E.base.reduce((a, b) => a + b, 0), first = chipOf[0], fixed = first === 'wc' || first === 'fh', R = [];
    (fixed ? [0] : [0, 1, 2]).forEach(n => {
      const r = E.run(chipOf, fixed ? null : n); if (!r) return;
      R.push({n, first: r.moves.filter(m => m.gw === HZ[0]).map(m => ({out: m.out, in: m.in})), tot: pl93R(r.acc - b0 + ftKeep(r.ft)), gain: pl93R(r.acc - b0), j1: pl93R(r.by[0] - E.base[0]), ftEnd: r.ft,
        hits: Math.max(0, n - st.ft) * 4, next: fixed ? st.ft : Math.min(5, Math.max(0, st.ft - n) + 1), by: r.by.map(pl93R), moves: r.moves, teams: r.teams, bank: r.bank, hitsTot: r.hits});
    });
    let rec = R[0]; R.slice(1).forEach(r => { if (Math.round((r.tot - rec.tot) * 10) / 10 > FT_RULE * (r.n - rec.n)) rec = r; });
    const best = R.reduce((a, r) => (!a || r.tot > a.tot ? r : a), null);
    return {R, rec, best};
  }
  // o plano completo de um gestor. prefer = {jornada: chip} do plano que já estava: num empate fica esse.
  // As ordens comparam-se com as melhores trocas possíveis em cada uma (S.best); a regra dos 2 pts só decide as trocas desta jornada.
  function pl93One(E, mgr, c) { const S = pl93Scenario(E, mgr, c); if (!S.rec) return null; const o = {}; Object.keys(c).forEach(k => { o[HZ[k]] = c[k]; }); return {o, S}; }
  function pl93Finish(E, mgr, L, prefer) {
    L = L.filter(Boolean).sort((a, b) => b.S.best.tot - a.S.best.tot); if (!L.length) return null;
    const same = o => prefer && Object.keys(prefer).length && Object.keys(o).length === Object.keys(prefer).length && Object.keys(o).every(g => prefer[g] === o[g]);
    const kept = L.findIndex(x => same(x.o)), i = kept > 0 && L[0].S.best.tot - L[kept].S.best.tot < PL93_TIE ? kept : 0, W = L[i], r = W.S.rec, C = pl93Chips(mgr);
    const g0 = GW_META.next, big = W.o[g0] === 'wc' || W.o[g0] === 'fh', X = v74PX((big ? r.teams[g0] : SQUAD_STATE[mgr].players.map(x => (r.first.find(q => q.out === x.id) || {in: x.id}).in)).map(id => FULL_POOL_BY_ID[id]), 0);
    return {sig: pl93Sig(mgr), at: new Date().toISOString().slice(0, 16) + ':00Z', gw: GW_META.next, base: E.base.map(pl93R), chips: C.chips, end: C.end, budget: +E.budget.toFixed(1),
      o: W.o, cap: X.cap.id, vice: X.vice.id, tot: r.tot, gain: r.gain, by: r.by, moves: r.moves, teams: r.teams, ftEnd: r.ftEnd, bank: r.bank, hits: r.hitsTot,
      ft: W.S.R.map(x => ({n: x.n, first: x.first, tot: x.tot, j1: x.j1, ftEnd: x.ftEnd, hits: x.hits, next: x.next})), rec: W.S.R.indexOf(r),
      alts: L.map(x => ({o: x.o, tot: x.S.best.tot, gain: x.S.best.gain}))};
  }
  function pl93Search(mgr, opt) { opt = opt || {}; const E = pl93Engine(mgr, opt); return pl93Finish(E, mgr, pl93Orders(mgr).map(c => pl93One(E, mgr, c)), opt.prefer); }

  // ---------- o plano que vale agora: o feito no aparelho, ou o que veio com os dados ----------
  function pl93Plan(m) { const P = (typeof PL93 !== 'undefined' && PL93 && PL93.live[m]) || (typeof PLANO !== 'undefined' && PLANO && PLANO[m]) || null; return P && P.gw === GW_META.next ? P : null; }
  function pl93Fresh(m) { const P = pl93Plan(m); try { return !!P && P.sig === pl93Sig(m); } catch (e) { return false; } }
  function pl93Note(m, k) { const N = typeof NOTAS_J !== 'undefined' && NOTAS_J && NOTAS_J.gw === GW_META.next ? NOTAS_J : null; return (N && (m ? (N[m] || {})[k] : N[k])) || ''; }
  // índice da jornada → chip, do plano (para as contas das trocas)
  function pl93ChipOf(m) { const P = pl93Plan(m), o = {}; if (P) Object.entries(P.o).forEach(([g, c]) => { const k = HZ.indexOf(+g); if (k >= 0) o[k] = c; }); return o; }
  // as sugestões (SUGGESTED_MOVES), as chips (CHIP_PLAN) e a previsão da liga (KNOWN_CHIP_PLAN) saem do plano
  function pl93ApplyMoves() {
    ['bruno', 'marco'].forEach(m => {
      const P = pl93Plan(m), M = SUGGESTED_MOVES[m]; if (!P || !M || M.manual) return;
      const g = GW_META.next, chip = P.o[g], big = chip === 'wc' || chip === 'fh', one = P.ft.find(x => x.n === P.ft[P.rec].n + 1), hand = pl93Note(m, 'alt');
      ['wc', 'fh', 'cap', 'vice', 'alt'].forEach(k => { delete M[k]; });
      M.pcap = P.cap;   // o capitão do plano (para o «O que fizeste» depois do deadline)
      M.transfers = big ? [] : P.ft[P.rec].first.map(x => ({out: x.out, in: x.in})); M.optional = [];
      if (big && P.teams[g]) M[chip] = P.teams[g].slice();
      if (hand) M.alt = hand;
      else if (!big && !M.transfers.length && one && one.first.length)
        M.alt = {why: `Se quiseres trocar já (contra guardar, só ganha ≈+${(Math.round((one.tot - P.ft[P.rec].tot) * 10) / 10).toFixed(1)} em ${GW_META.horizon.length} jornadas, abaixo dos 2 pts por troca que a app pede)`, transfers: one.first.map(x => ({out: x.out, in: x.in})), gain: Math.round((one.tot - P.ft[P.rec].tot) * 10) / 10};
    });
  }
  function pl93ApplyChips() {
    const L = ['bruno', 'marco'].map(m => [m, pl93Plan(m)]); if (!L.every(([, P]) => P) || !L.some(([, P]) => P.chips.length)) return;
    const end = L[0][1].end, gs = GW_META.horizon.filter(g => g <= end); if (!gs.length) return;
    Object.keys(CHIP_PLAN).forEach(k => { delete CHIP_PLAN[k]; });
    gs.forEach(g => { const o = {why: ''}; L.forEach(([m, P]) => { const c = P.o[g]; o[m] = c ? {chip: c, why: pl93Why(P, g)} : g === end ? {end: true, why: pl93Why(P, g)} : {why: pl93Why(P, g)}; }); CHIP_PLAN[g] = o; });
  }
  function pl93ApplyKnown() { const C = {wc: 'wildcard', fh: 'freehit', bb: 'bboost', tc: '3xc'}; [['bruno', 5191766], ['marco', 1973102]].forEach(([m, e]) => { const P = pl93Plan(m); if (!P || !P.chips.length) return; KNOWN_CHIP_PLAN[e] = Object.fromEntries(Object.entries(P.o).map(([g, c]) => [C[c], +g])); }); }
  function pl93Nm(c) { return {fh: 'Free Hit', wc: 'Wildcard', bb: 'Bench Boost', tc: 'Triple Captain'}[c]; }
  function pl93N(v) { const r = Math.round(v * 10) / 10; return (r > 0 ? '+' : r < 0 ? '−' : '') + Math.abs(r).toFixed(1); }
  function pl93Day(iso) {   // «26 dez», hora de Lisboa
    try { const [d, m] = new Date(iso).toLocaleDateString('pt-PT', {day: 'numeric', month: 'numeric', timeZone: 'Europe/Lisbon'}).split('/').map(Number); return d + ' ' + ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'][m - 1]; } catch (e) { return ''; }
  }
  function pl93Seq(o) { return Object.keys(o).map(Number).sort((a, b) => a - b).map(g => `${pl93Nm(o[g])} na J${g}`); }
  function pl93And(L) { return L.length < 2 ? L.join('') : L.slice(0, -1).join(', ') + ' e ' + L[L.length - 1]; }
  function pl93Ties(P) { const T = P.alts.filter(a => P.alts[0].tot - a.tot < 1); return T.filter(a => JSON.stringify(a.o) !== JSON.stringify(P.o)); }
  // o porquê de cada jornada, com os números do plano
  function pl93Why(P, g, short) {
    const k = GW_META.horizon.indexOf(g), c = P.o[g], hz = GW_META.horizon, sp = `J${hz[0]}-J${hz[hz.length - 1]}`, day = pl93Day(P.at), W = P.alts.find(a => JSON.stringify(a.o) === JSON.stringify(P.o)) || P.alts[0];
    const lose = a => Math.round((W.tot - a.tot) * 10) / 10;
    if (P.chips.length === 1) {
      const ch = P.chips[0], at = +Object.keys(P.o)[0], alt = P.alts.find(a => a.o[g] === ch);
      if (c) { const O = P.alts.filter(a => a !== W); return `${short ? 'Nas' : pl93Nm(c) + ': nas'} contas de ${day}, a J${g} é a jornada em que mais rende: dá ≈${pl93N(P.by[k] - P.base[k])} pts face a não mexer${O.length ? `. Contando as J17-J21 inteiras com as melhores trocas, usá-lo ${pl93And(O.map(a => `na J${Object.keys(a.o)[0]} rendia ${lose(a) <= 0 ? 'o mesmo' : `menos ${lose(a).toFixed(1)}`}`))}`.replace('J17-J21', sp) : ''}.`; }
      if (alt) return `Sem chip: usar aqui o ${pl93Nm(ch)} rendia ${lose(alt) <= 0 ? 'o mesmo que' : `menos ${lose(alt).toFixed(1)} pts do que`} na J${at} (contas de ${day}).${g === P.end ? ` É a última jornada para o usar: depois do deadline perde-se.` : ''}`;
    }
    if (c) {
      const T = pl93Ties(P), add = c === 'wc' ? 'Transferências sem custo; a equipa nova fica para as jornadas seguintes' + (Object.values(P.o).includes('bb') && +Object.keys(P.o).find(x => P.o[x] === 'bb') > g ? ' e já foi escolhida a contar com o banco do Bench Boost' : '') : c === 'fh' ? 'Uma equipa só para esta jornada; a tua volta na seguinte' : c === 'bb' ? 'Contam os pontos dos 15 jogadores' : 'O capitão conta a triplicar';
      return `${short ? add : pl93Nm(c) + ': ' + add[0].toLowerCase() + add.slice(1)}. Nesta jornada dá ≈${pl93N(P.by[k] - P.base[k])} pts face a não mexer. O plano todo ${short === 2 ? 'da ' + sp.replace('-', ' à ') : `(${pl93And(pl93Seq(P.o))})`} rende ≈${pl93N(P.gain)}${short === 2 ? '' : ` nas ${sp}`} (contas de ${day})${T.length && short !== 2 ? `; ${pl93And(T.map(a => pl93And(pl93Seq(a.o))))} dá praticamente o mesmo` : ''}.`;
    }
    return P.chips.length ? 'Sem chip nesta jornada.' + (g === P.end ? ' Último prazo das chips desta metade da época: o que sobrar perde-se.' : '') : 'Sem chips por usar nesta metade da época.';
  }

  // ---------- «Usar ou guardar» e Plano automático: o mesmo motor, já com as chips do plano ----------
  function ftCompare(mgr) {
    const P = pl93Plan(mgr), st = SQUAD_STATE[mgr];
    if (P && pl93Fresh(mgr)) return {R: P.ft, rec: P.ft[P.rec], ft: st.ft, o: P.o};
    const S = pl93Scenario(pl93Engine(mgr, {restarts: 25, beam: 24}), mgr, pl93ChipOf(mgr));
    return {R: S.R, rec: S.rec, ft: st.ft, o: P ? P.o : {}};
  }
  function pl93Real(mgr, chipOf, r) {   // pontos «normais» de um plano (o modo estratégia escolhe com outros pesos)
    const E = pl93Engine(mgr, {}), st = SQUAD_STATE[mgr]; let ids = st.players.map(x => x.id), a = 0, j1 = 0;
    HZ.forEach((g, k) => { r.moves.filter(m => m.gw === g).forEach(m => { ids = ids.map(i => (i === m.out ? m.in : i)); }); if (chipOf[k] === 'wc' && r.teams[g]) ids = r.teams[g]; const v = E.pts(chipOf[k] === 'fh' && r.teams[g] ? r.teams[g] : ids, k, chipOf[k]); a += v; if (!k) j1 = v - E.base[0]; });
    return {gain: a - r.hits - E.base.reduce((x, y) => x + y, 0), j1};
  }
  function autoPlan(mgr, mode, opt) {
    opt = opt || {}; const P = pl93Plan(mgr);
    if (mode !== 'estrategia' && P && pl93Fresh(mgr) && (opt.firstN == null || opt.firstN === P.ft[P.rec].n))
      return {moves: P.moves, gain: P.gain, hits: P.hits, bank: P.bank, mode, ftEnd: P.ftEnd, keep: ftKeep(P.ftEnd), j1: P.ft[P.rec].j1, first: P.moves.filter(m => m.gw === HZ[0]), o: P.o};
    const c = pl93ChipOf(mgr), strat = mode === 'estrategia' ? stratFor(mgr) : null, big = c[0] === 'wc' || c[0] === 'fh';
    const E = pl93Engine(mgr, {restarts: 25, beam: 24, wf: strat ? (p, gi) => stratWeight(p, gi, strat) : null}), r = E.run(c, big || opt.firstN == null ? null : opt.firstN), V = pl93Real(mgr, c, r);
    return {moves: r.moves, gain: V.gain, hits: r.hits, bank: r.bank, mode, ftEnd: r.ft, keep: ftKeep(r.ft), j1: V.j1, first: r.moves.filter(m => m.gw === HZ[0]), o: P ? P.o : {}};
  }
  var v93RAP = renderAutoPlan;
  renderAutoPlan = function () {
    const m = curMgr(), key = m + '|' + AUTO.mode;
    try { if (!AUTO.res[key] && !AUTO.busy && AUTO.mode === 'pontos' && pl93Fresh(m)) AUTO.res[key] = autoPlan(m, 'pontos'); } catch (e) { console.error(e); }
    v93RAP();
    const el = document.getElementById('auto-plan'), r = AUTO.res[key]; if (!el || !r || !r.o) return;
    el.querySelectorAll('.ap-gw').forEach(d => { const g = +((d.querySelector('b') || {}).textContent || '').slice(1), c = r.o[g]; if (c) { d.querySelector('b').insertAdjacentHTML('afterend', ` <span class="cp-tag ${c}">${pl93Nm(c)}</span>`); if (c === 'wc') d.querySelectorAll('.note').forEach(n => { n.textContent = 'plantel novo (ver Chips)'; }); } });
    if (Object.values(r.o).includes('wc')) { const a = el.querySelector('.plan-actions'); if (a) a.innerHTML = '<span class="note">Com o Wildcard o plantel é refeito: a equipa está no cartão da jornada e em Chips.</span>'; }
    const h = el.querySelector('.card-sub'); if (h && Object.keys(r.o).length) h.insertAdjacentText('beforeend', ` Já conta com ${pl93And(pl93Seq(r.o))}.`);
  };

  // ---------- Chips: o cartão do plano ----------
  function pl93Pitch(P, g, m) {
    const k = HZ.indexOf(g), T = (P.teams[g] || []).map(id => FULL_POOL_BY_ID[id]).filter(Boolean); if (T.length !== 15) return '';
    const X = v74PX(T, k), ids = new Set(SQUAD_STATE[m].players.map(x => x.id));
    return v85Side({title: '', cls: m, xi: X.xi, bench: [...X.benchGk, ...X.benchOut], cap: X.cap, vice: X.vice, val: p => f1(epAt(p, k)), mark: p => !ids.has(p.id)});
  }
  function pl93Row(P, k, m) {
    const g = HZ[k], c = P.o[g], mv = P.moves.filter(x => x.gw === g), nm = id => `<span class="player-name" data-pid="${id}">${shortName(FULL_POOL_BY_ID[id].name)}</span>`;
    const st = SQUAD_STATE[m]; let ft = st.ft; for (let j = 0; j < k; j++) { const cj = P.o[HZ[j]]; if (cj !== 'wc' && cj !== 'fh') ft = Math.min(5, Math.max(0, ft - P.moves.filter(x => x.gw === HZ[j]).length) + 1); }
    let t = mv.length ? mv.map(x => `${nm(x.out)} → <b>${nm(x.in)}</b>`).join('<br>') : c === 'wc' ? `Plantel novo: entram ${(P.teams[g] || []).filter(id => !st.players.some(x => x.id === id)).length}` : c === 'fh' ? 'Uma equipa só para esta jornada' : `Sem trocas${ft ? ` (guarda ${ft === 1 ? 'a grátis' : 'as ' + ft})` : ''}`;
    if (c === 'bb') t += '<br>Contam os 15 jogadores'; if (c === 'tc') t += '<br>O capitão conta a triplicar';
    if (mv.some(x => x.hit)) t += ' <span class="note">(custa pontos)</span>';
    const d = P.by[k] - P.base[k];
    return `<li><span class="pl93-g"><b>J${g}</b><span>${pl93Day((FIX_AHEAD[g] || []).map(f => f.k).sort()[0])}</span></span><span class="pl93-t">${c ? `<span class="cp-tag ${c}">${pl93Nm(c)}</span>` : ''}<span>${t}</span></span><span class="pl93-p"><b>≈${f1(P.by[k])}</b><span class="${d > 0.05 ? 'up' : ''}">${Math.abs(d) < 0.05 ? 'igual' : pl93N(d)}</span></span></li>`;
  }
  function pl93Render() {
    const chip = document.getElementById('chip-plan'); if (!chip) return;
    let el = document.getElementById('pl93'); if (!el) { el = document.createElement('section'); el.className = 'card'; el.id = 'pl93'; const v = document.getElementById('v89-chipv'); if (v) v.after(el); else (chip.closest('details') || chip).before(el); }
    if (v52After()) { el.hidden = true; return; } el.hidden = false;
    const m = curMgr(), P = pl93Plan(m), fresh = pl93Fresh(m), hz = `J${HZ[0]} à J${HZ[HZ.length - 1]}`;
    const go = `<div class="pl93-go"><button type="button" class="btn${P && fresh ? '' : ' primary'}" id="pl93-go"${PL93.busy ? ' disabled' : ''}>${PL93.busy ? PL93.busy : 'Refazer as contas'}</button><span class="note">${P ? `Contas de ${fmtQuando(P.at)}.` : 'Ainda não há contas para esta jornada.'} Refazer usa os preços, as lesões e o plantel de agora${P && P.alts.length > 3 ? ' (demora um pouco no telemóvel)' : ''}.</span></div>`;
    if (!P) { el.innerHTML = `<div class="card-head"><div><h2>Trocas e chips num só plano</h2></div></div>${go}`; return; }
    const n = P.alts.length, top = P.alts[0].tot, seq = o => HZ.filter(g => g <= P.end).map(g => `<span class="pl93-s"><small>J${g}</small>${o[g] ? `<span class="cp-tag ${o[g]}">${CHIP_ABBR[o[g]]}</span>` : '<span class="cp-tag none">—</span>'}</span>`).join('');
    const teams = Object.keys(P.teams).map(Number).filter(g => g !== GW_META.next);
    el.innerHTML = `<div class="card-head"><div><h2>Trocas e chips num só plano</h2><div class="card-sub">${P.chips.length ? `A app experimentou ${n === 1 ? 'a única ordem possível' : `as ${n} ordens possíveis`} ${P.chips.length === 1 ? `para o ${pl93Nm(P.chips[0])}` : 'das tuas chips'}, com e sem trocas, da ${hz}.` : `As melhores trocas da ${hz}. Sem chips por usar para já.`}</div></div></div>
      ${fresh ? '' : '<p class="pl93-old">O plantel mudou desde estas contas. Refaz para o plano contar com ele.</p>'}
      <ol class="pl93-l">${HZ.map((g, k) => pl93Row(P, k, m)).join('')}</ol>
      <p class="pl93-tot"><b>≈${pl93N(P.gain)} pts</b> da ${hz}, face a não mexer. Acabas com ${P.ftEnd} ${P.ftEnd === 1 ? 'troca grátis' : 'trocas grátis'}. Só a J${HZ[0]} é para decidir agora; o resto muda com as notícias.</p>
      ${teams.map(g => `<details class="pl93-team"><summary>Ver a equipa do ${pl93Nm(P.o[g])} (J${g}), com os dados de hoje</summary>${pl93Pitch(P, g, m)}<p class="note">Contorno amarelo = não está no teu plantel. Números = pontos esperados na J${g}.</p></details>`).join('')}
      ${n > 1 ? `<h3>E por outra ordem?</h3><ul class="pl93-a">${P.alts.slice(0, 6).map(a => { const d = Math.round((top - a.tot) * 10) / 10, on = JSON.stringify(a.o) === JSON.stringify(P.o); return `<li class="${on ? 'on' : ''}"><span class="pl93-sq">${seq(a.o)}</span><span class="pl93-d">${on ? '<b>a escolhida</b>' : d < PL93_TIE ? 'empate' : `menos ${d.toFixed(1)} pts`}</span></li>`; }).join('')}</ul>
        <p class="note">Cada ordem foi comparada com as melhores trocas possíveis nela. Menos de 1 ponto é um empate: aí a app mantém o plano que já tinha.</p>` : ''}${go}`;
  }
  async function pl93Redo(m) {
    if (PL93.busy) return; const sleep = () => new Promise(r => setTimeout(r, 30)), O = pl93Orders(m), L = [];
    const say = t => { PL93.busy = t; const b = document.getElementById('pl93-go'); if (b) { b.textContent = t; b.disabled = true; } };
    say('A calcular…'); await sleep();
    try {
      const E = pl93Engine(m, {restarts: 40, beam: 24});
      for (let i = 0; i < O.length; i++) { say(`A calcular… ${i + 1} de ${O.length}`); await sleep(); L.push(pl93One(E, m, O[i])); }
      const old = pl93Plan(m); PL93.live[m] = pl93Finish(E, m, L, old && old.o);
      pl93ApplyMoves(); pl93ApplyChips(); pl93ApplyKnown(); SUG_ORIG[m] = JSON.parse(JSON.stringify(SUGGESTED_MOVES[m])); AUTO.res = {}; FTC = {};
    } catch (e) { console.error(e); }
    PL93.busy = false; try { v53Texts(); } catch (e) { console.error(e); } refreshForManager(curMgr());
  }
  document.addEventListener('click', ev => { if (ev.target.closest('#pl93-go')) pl93Redo(curMgr()); });

  // ---------- textos com contas: tudo do plano; o que é opinião ou notícia vem de _build/research/notas_jornada.json ----------
  function pl93H2h(m) { const R = ((GW_META.h2h[m] || {}).results || []).find(r => r.gw === GW_META.last); return R ? ` No H2H ${R.mine > R.theirs ? 'ganhaste' : R.mine < R.theirs ? 'perdeste' : 'empataste'} ${R.mine}-${R.theirs} com o ${R.opp}.` : ''; }
  function pl93Past(m) {
    const L = GW_META.last, H = (m === 'marco' ? MARCO_HISTORY : HISTORY).find(h => h.gw === L) || {}, D = DECISOES[m] || {}, G = (D.gws || {})[L] || [], tr = (D.tr || []).filter(t => t[0] === L), nm = id => shortName((FULL_POOL_BY_ID[id] || {}).name || String(id)), pt = id => ((FULL_POOL_BY_ID[id] || {}).ptsGw || [])[L - 1];
    const ch = {wildcard: 'Wildcard', freehit: 'Free Hit', bboost: 'Bench Boost', '3xc': 'Triple Captain'}[G[2]], x = G[2] === '3xc' ? 3 : 2;
    return `${H.points} pts (média ${H.avgPoints})${ch ? ` com o ${ch}` : ''}. ${tr.length ? (tr.length > 4 ? `Fizeste ${tr.length} trocas` : `Fizeste ${pl93And(tr.map(t => `${nm(t[2])} → ${nm(t[1])}`))}`) : 'Não fizeste trocas'}; capitão ${nm(G[0])} (${pt(G[0])} pts, ${pt(G[0]) * x} ${x === 3 ? 'a triplicar' : 'a dobrar'}).${pl93Note(m, 'passado') ? ' ' + pl93Note(m, 'passado') : ''}${pl93H2h(m)}`;
  }
  function pl93Texts() {
    const g = GW_META.next, set = (id, h, txt) => { const e = document.getElementById(id); if (e) { if (txt) e.textContent = h; else e.innerHTML = h; } }, nm = id => shortName(FULL_POOL_BY_ID[id].name), e1 = id => f1(epAt(FULL_POOL_BY_ID[id], 0)), mvT = L => pl93And(L.map(x => `${nm(x.out)} → ${nm(x.in)}`));
    ['bruno', 'marco'].forEach(m => {
      const P = pl93Plan(m), st = SQUAD_STATE[m];
      if (!P) { set(m + '-todo-list', `<li><b>O plano da J${g} ainda não está feito.</b><span>Em Chips, «Refazer as contas» faz as contas das trocas e das chips no teu aparelho.</span></li>`); return; }
      const chip = P.o[g], big = chip === 'wc' || chip === 'fh', team = (big && P.teams[g] ? P.teams[g].map(id => FULL_POOL_BY_ID[id]) : applyMoves(squadOf(m).filter(Boolean), (SUGGESTED_MOVES[m] || {}).transfers || [])).filter(Boolean), X = pickXi(team, 0);
      const ks = (FIX_AHEAD[g] || []).slice().sort((a, b) => a.k < b.k ? -1 : 1), nx = (FIX_AHEAD[g + 1] || []).map(f => f.k).sort()[0], R = P.ft, r0 = R[0], rec = R[P.rec], r1 = R.find(x => x.n === 1), r2 = R.find(x => x.n === 2), n5 = HZ.length, note = k => (pl93Note(m, k) ? ' ' + pl93Note(m, k) : '');
      const nFt = st.ft === 1 ? 'a grátis' : `as ${st.ft} grátis`, nxt = rec.next, wcN = big ? team.filter(p => !st.players.some(x => x.id === p.id)).length : 0;
      const others = P.chips.length > 1 ? `Tens ${P.chips.length} chips (${pl93And(P.chips.map(pl93Nm))}) até à J${P.end} e só cabe uma por jornada. ` : '';
      const when = `<li><b>Quando: até ${GW_META.deadlineLabel} (hora de Lisboa).</b><span>${ks.length ? `A J${g} começa ${fmtQuando(ks[0].k)} (${TEAMS[ks[0].h]}-${TEAMS[ks[0].a]}) e o último jogo é ${fmtQuando(ks[ks.length - 1].k)}.` : ''}${nx ? ` A J${g + 1} fecha ${fmtQuando(new Date(new Date(nx) - 90 * 60e3).toISOString())}.` : ''}${note('quando')}</span></li>`;
      const trade = big ? `<li><b>Chip: ${pl93Nm(chip)} nesta jornada.</b><span>${others}${pl93Why(P, g, true)}${note('chip')}</span></li>
          <li><b>A equipa (£${team.reduce((t, p) => t + p.price, 0).toFixed(1)}M de £${P.budget.toFixed(1)}M, ${wcN} novos):</b><span>${X.xi.map(p => shortName(p.name)).join(', ')}; banco ${[...X.benchGk, ...X.benchOut].map(p => shortName(p.name)).join(', ')}. Volta a ver a app na véspera, porque muda com as notícias.${note('troca')}</span></li>`
        : rec.n === 0 ? `<li><b>Transferências: ${st.ft ? `guarda ${nFt} (ficas com ${nxt} na J${g + 1})` : 'sem mais trocas'}.</b><span>${r1 && r1.first.length ? `A melhor troca, ${mvT(r1.first)} (≈${e1(r1.first[0].in)} contra ≈${e1(r1.first[0].out)} nesta jornada), ganha ≈${pl93N(r1.tot - r0.tot)} em ${n5} jornadas contra guardar` : ''}${r2 && r2.first.length ? `; com duas, ${mvT(r2.first)}, ficam ≈${pl93N(r2.tot - r0.tot)} pelas duas` : ''}. Pedimos mais de 2 pts por cada troca, por isso guarda.${note('troca')}</span></li>`
        : `<li><b>Transferências: ${mvT(rec.first)}${st.ft > rec.n ? `, e guarda ${st.ft - rec.n === 1 ? 'a outra grátis' : `as outras ${st.ft - rec.n}`}` : ''}.</b><span>Contra guardar, ganha ≈${pl93N(rec.tot - r0.tot)} em ${n5} jornadas, acima dos 2 pts que pedimos por cada troca. Ficas com ${nxt} na J${g + 1}.${note('troca')}</span></li>`;
      const cap = `<li><b>Capitão: ${shortName(X.cap.name)} (≈${f1(epAt(X.cap, 0))}), vice ${shortName(X.vice.name)} (≈${f1(epAt(X.vice, 0))}).</b><span>É o de mais pontos esperados do onze: joga ${fixturesFor(X.cap.team, g).map(f => `${f.home ? 'em casa com o' : 'fora com o'} ${TEAMS[f.opp]}`).join(' e ')}.${note('capitao')}</span></li>`;
      const bench = big ? '' : `<li><b>Banco: ${[...X.benchGk, ...X.benchOut].map(p => shortName(p.name)).join(' → ')}.</b><span>Pela ordem dos pontos esperados.${note('onze')}</span></li>`;
      const rest = Object.keys(P.o).map(Number).filter(x => x > g).sort((a, b) => a - b), after = rest.length ? `<li><b>Depois: ${pl93And(rest.map(x => `${pl93Nm(P.o[x])} na J${x}`))}.</b><span>${rest.length === 1 && !chip ? pl93Why(P, rest[0], true) : `A ordem das chips e as contas estão em Chips.`}</span></li>` : '';
      set(m + '-todo-list', when + trade + cap + bench + after);
      set(m + '-todo-note', `Deadline: ${GW_META.deadlineLabel} em Lisboa. ${big ? `${pl93Nm(chip)} nesta jornada` : rec.n ? mvT(rec.first) : st.ft ? `Guarda ${nFt} (${nxt} na J${g + 1})` : 'Sem mais trocas'}${rest.length ? `; plano: ${pl93And(rest.map(x => `${pl93Nm(P.o[x])} na J${x}`))}` : ''}.${P.chips.length ? ` As chips desta metade perdem-se depois da J${P.end}.` : ''}`, true);
      if (m === 'bruno') {
        SUBS = pl93Subs(); { const c0 = ((DECISOES.bruno.gws || {})[GW_META.last] || [])[0]; CAPTAIN_CHANGE = c0 && c0 !== X.cap.id && FULL_POOL_BY_ID[c0] ? {out: FULL_POOL_BY_ID[c0].name, in: X.cap.name, note: `≈${f1(epAt(X.cap, 0))} pts esperados contra ≈${e1(c0)}.`} : null; } renderSubs();
        set('transfer-advice', `Tens <b>${st.ft} ${st.ft === 1 ? 'transferência grátis' : 'transferências grátis'}</b> para a J${g}. ${big ? `Sugestão: <b>${pl93Nm(chip)}</b>, por isso as grátis ficam guardadas.` : rec.n === 0 ? `Sugestão: <b>guardar${st.ft > 1 ? (st.ft === 2 ? ' as duas' : ' todas') : ''}</b> — chegas à J${g + 1} com ${nxt}. ${r1 && r1.first.length ? `A melhor troca, ${mvT(r1.first)}, só ganha ≈${pl93N(r1.tot - r0.tot)} em ${n5} jornadas, contando com o que vale ter mais uma grátis guardada${Object.keys(P.o).length ? ` e com o ${pl93And(pl93Seq(P.o))}` : ''}.` : ''}` : `Sugestão: <b>${mvT(rec.first)}</b> — ganha ≈${pl93N(rec.tot - r0.tot)} em ${n5} jornadas contra guardar.`} «Usar ou guardar? Comparar», no cartão da jornada, mostra as opções lado a lado.`);
        set('gw2-suggestion', `<b>O que aconteceu na J${GW_META.last}:</b> ${pl93Past(m)}<br><br><b>Para a J${g} (deadline ${GW_META.deadlineLabel} em Lisboa):</b> no H2H defrontas o ${(GW_META.h2h.bruno || {}).next || '—'}.<br><br>A app sugere: <b>${big ? pl93Nm(chip) : rec.n ? mvT(rec.first) : st.ft ? 'guardar ' + nFt : 'sem mais trocas'}</b>; capitão <b>${shortName(X.cap.name)}</b>; ${chip ? `<b>${pl93Nm(chip)}</b>` : `<b>sem chip</b>${rest.length ? ` (${pl93And(rest.map(x => `${pl93Nm(P.o[x])} na J${x}`))})` : ''}`}.`);
      } else set('marco-subs-note', `<b>O que aconteceu na J${GW_META.last} (confirmado no site da FPL):</b> ${pl93Past(m)} Na J${g} defrontas o ${(GW_META.h2h.marco || {}).next || '—'}.${pl93Note(m, 'vigiar') ? ` <b>A vigiar:</b> ${pl93Note(m, 'vigiar')}` : ''}`);
    });
  }
  function pl93Subs() {
    const P = pl93Plan('bruno'); if (!P || P.o[GW_META.next] === 'wc' || P.o[GW_META.next] === 'fh') return [];
    const r = P.ft[P.rec], d = r.n ? (r.tot - P.ft[0].tot) / r.n : 0;
    return r.first.map(x => ({type: 'transfer', out: FULL_POOL_BY_ID[x.out].name, in: FULL_POOL_BY_ID[x.in].name, note: `≈${pl93N(d)} pts por troca em ${GW_META.horizon.length} jornadas, contra guardar a grátis.${pl93Note('bruno', 'troca') ? ' ' + pl93Note('bruno', 'troca') : ''}`}));
  }

  // ---------- conselho guardado (Laboratório e «E se tivesses seguido a app?»): passa a levar a chip e a equipa dela ----------
  var v93LA = labLiveAdvice;
  labLiveAdvice = function (mgr) {
    const a = v93LA(mgr); if (!a) return a;
    try {
      const cp = (chipPlanFor(mgr) || {})[GW_META.next] || {}, c = cp.chip && !cp.used ? cp.chip : null, ids = c && (SUGGESTED_MOVES[mgr] || {})[c];
      if (c === 'bb' || c === 'tc') a.ch = {c};
      else if (c && Array.isArray(ids) && ids.length === 15) { const T = labTeamOf({ids: ids.slice(), auto: true}); if (T) a.ch = {c, team: ids.slice(), xi: T.L.xi.map(p => p.id), bench: T.L.bench.map(p => p.id), cap: T.L.cap.id, vice: T.L.vice.id}; }
    } catch (e) { console.error(e); }
    return a;
  };
  var v93LS = labScore;
  labScore = function (T, H) {
    const r = v93LS(T, H), P = id => H.get(id) || [0, 0];
    if (T.chip === 'bb') { const all = [...T.xi, ...T.bench], c = P(T.cap)[1] > 0 || !H.final ? T.cap : P(T.vice)[1] > 0 ? T.vice : null; return {total: all.reduce((s, id) => s + P(id)[0], 0) + (c != null ? P(c)[0] : 0), subs: [], capUsed: c, capPts: c != null ? P(c)[0] : 0}; }
    if (T.chip === 'tc') return Object.assign({}, r, {total: r.total + r.capPts});
    return r;
  };
  // põe em T a chip que a app aconselhava (A.ch), uma vez por metade da época (U = as já usadas): se a app a voltou a sugerir
  // mais tarde, por não ter sido usada, essa já não conta. Devolve {c, old} (old = a equipa a repor depois do Free Hit) ou null
  function pl93Use(T, A, U, g) {
    T.chip = null; const H = A && A.ch, k = H && H.c + (g <= 19 ? 1 : 2); if (!H || U.has(k)) return null;
    if (H.c === 'bb' || H.c === 'tc') { U.add(k); T.chip = H.c; return {c: H.c}; }
    if ((H.team || []).length !== 15 || !H.xi || !H.bench) return null;
    U.add(k); const old = {ids: T.ids.slice(), xi: T.xi.slice(), bench: T.bench.slice(), cap: T.cap, vice: T.vice}, pr = L => L.reduce((s, id) => s + ((FULL_POOL_BY_ID[id] || {}).price || 0), 0);
    if (H.c === 'wc' && T.bank != null) T.bank = Math.max(0, +(T.bank + pr(T.ids) - pr(H.team)).toFixed(1));
    T.ids = H.team.slice(); T.xi = H.xi.slice(); T.bench = H.bench.slice(); T.cap = H.cap; T.vice = H.vice;
    return {c: H.c, old};
  }

  var v93VC = v89Chips;
  v89Chips = function () {   // a resposta do topo já com o porquê
    v93VC(); const n = document.querySelector('#v89-chipv .note'), P = pl93Plan(curMgr()); if (!n || !P || v52After()) return;
    const g = GW_META.next, rest = Object.keys(P.o).map(Number).filter(x => x > g).sort((a, b) => a - b);
    n.innerHTML = `${P.o[g] ? pl93Why(P, g, 2) : rest.length ? `A seguir: <b>${pl93And(rest.map(x => `${pl93Nm(P.o[x])} na J${x}`))}</b>. ${pl93Why(P, rest[0], 2)}` : 'Sem chips por usar para já nesta metade da época.'}${P.chips.length ? ` As chips desta metade perdem-se depois do deadline da J${P.end}.` : ''}`;
  };
  try { v72Wrap([document.getElementById('chip-plan')], 'v93-cp', 'Os jogos do plantel nas jornadas das chips', 'A dificuldade de cada jornada para os teus 15'); } catch (e) { console.error(e); }
  function v93Refresh() { pl93Render(); v89Chips(); }
  var V93_READY = true;
  try { v93Refresh(); renderAutoPlan(); } catch (e) { console.error(e); }

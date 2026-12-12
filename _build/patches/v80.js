  // ===================================================================
  // V80 (12 dez 2026): Rivais › Classificação › «Jornada esperada» — quem deve fazer mais pontos nesta jornada e como
  // fica a classificação no fim dela. Equipas reais depois do deadline (onze, capitão, chip); antes, o onze e o
  // capitão prováveis do plantel atual. 3000 simulações (labSim). Com jogos a decorrer: pontos ao vivo + pontos
  // esperados de quem ainda não jogou.
  // ===================================================================
  var JESP = {cache: null, key: ''};
  function jespTeams() {
    const g = HZ[0], after = v52After();
    return Object.keys(LEAGUE_SQUADS).map(Number).map(e => {
      const L = LEAGUE_SQUADS[e], sq = [...L.s, ...L.b].map(id => FULL_POOL_BY_ID[id]).filter(Boolean);
      const X = pickXi(sq, 0), real = !!X.real, chip = real ? (L['chip' + g] || null) : null;
      let cap = X.cap, vice = X.vice;
      if (!real) { try { const C = rivfCaps(e, X.xi); if (C.caps[0]) { cap = C.caps.slice().sort((a, b) => b.w - a.w)[0].cap; vice = X.xi.filter(p => p !== cap).sort((a, b) => epAt(b, 0) - epAt(a, 0))[0]; } } catch (err) {} }
      const bench = [...X.benchGk, ...X.benchOut], bb = chip === 'bboost';
      const xi = bb ? [...X.xi, ...bench] : X.xi, mult = chip === '3xc' ? 3 : 2;
      const ep = xi.reduce((s, p) => s + epAt(p, 0), 0) + epAt(cap, 0) * (mult - 1);
      const row = LEAGUE_STANDINGS.find(r => r.team === L.tn) || {};
      let hit = 0; try { const H = (((RIVF.data || {}).entries || {})[e] || {}).history || []; const h = H.find(r => r[0] === g); if (real && h) hit = +h[4] || 0; } catch (err) {}
      return {e, L, X, xi, bench: bb ? [] : bench, cap, vice, chip, hit, ep: ep - hit, now: row.pts != null ? row.pts : (L.tot || 0), nowRank: row.rank || 0, real, after};
    });
  }
  function jespCalc() {
    const T = jespTeams(), key = T.map(t => t.e + ':' + t.xi.map(p => p.id).join('.') + ':' + t.cap.id + ':' + t.now + ':' + t.hit).join('|') + '|' + (AV.d ? AV.d.generated : '');
    if (JESP.key === key && JESP.cache) return JESP.cache;
    const g = HZ[0], live = AV.d && +AV.d.event === g && AV.d.fixtures.some(f => f.s) ? AV.d : null;
    const n = T.length;
    T.forEach(t => { t.pTop = 0; t.rkG = new Array(n + 1).fill(0); t.rkT = new Array(n + 1).fill(0); });
    if (live) {
      // ao vivo: pontos de agora + pontos esperados de quem ainda não jogou (o capitão a dobrar)
      T.forEach(t => {
        let A = null; try { A = avTeam(t.e); } catch (err) {}
        if (!A) { t.gw = t.ep; t.liveNow = null; return; }
        const rest = A.count.filter(p => p.st === 1).reduce((s, p) => s + epAt(FULL_POOL_BY_ID[p.id], 0) * (p.x || 1), 0);
        t.liveNow = A.net; t.toPlay = A.toPlay + A.playing; t.gw = A.net + rest;
      });
      const byG = T.slice().sort((a, b) => b.gw - a.gw), byT = T.slice().sort((a, b) => (b.now + b.gw) - (a.now + a.gw));
      T.forEach(t => { t.gRank = byG.indexOf(t) + 1; t.tRank = byT.indexOf(t) + 1; t.pTop = t.gRank === 1 ? 1 : 0; t.mean = t.gw; t.expTRank = t.tRank; });
    } else {
      const S = labSim(T.map(t => ({xi: t.xi, bench: t.bench, caps: [{cap: t.cap, vice: t.vice, w: 1}]})), 1515);
      const N = S[0].length;
      for (let s = 0; s < N; s++) {
        const v = T.map((t, i) => S[i][s] + (t.chip === '3xc' ? epAt(t.cap, 0) : 0) - t.hit);
        const ordG = v.map((x, i) => [x, i]).sort((a, b) => b[0] - a[0]), ordT = v.map((x, i) => [x + T[i].now, i]).sort((a, b) => b[0] - a[0]);
        ordG.forEach(([, i], r) => { T[i].rkG[r + 1]++; }); ordT.forEach(([, i], r) => { T[i].rkT[r + 1]++; });
        T[ordG[0][1]].pTop++;
      }
      T.forEach((t, i) => { t.sim = S[i]; t.adj = (t.chip === '3xc' ? epAt(t.cap, 0) : 0) - t.hit; });
      T.forEach((t, i) => { t.mean = S[i].reduce((a, b) => a + b, 0) / N + (t.chip === '3xc' ? epAt(t.cap, 0) : 0) - t.hit; t.pTop /= N;
        t.expGRank = t.rkG.reduce((a, c, r) => a + c * r, 0) / N; t.expTRank = t.rkT.reduce((a, c, r) => a + c * r, 0) / N;
        let c = 0; t.lo = t.rkT.findIndex(x => (c += x) >= N * 0.1); c = 0; t.hi = t.rkT.findIndex(x => (c += x) >= N * 0.9); });
      const byG = T.slice().sort((a, b) => b.mean - a.mean), byT = T.slice().sort((a, b) => a.expTRank - b.expTRank);
      T.forEach(t => { t.gRank = byG.indexOf(t) + 1; t.tRank = byT.indexOf(t) + 1; t.gw = t.mean; });
    }
    JESP.key = key; JESP.cache = {T, live, g};
    return JESP.cache;
  }
  function renderJesp() {
    const el = document.getElementById('jesp-root'); if (!el) return;
    const {T, live, g} = jespCalc(), me = CMP_ENTRY[curMgr()], M = T.find(t => t.e === me), after = v52After();
    const rows = T.slice().sort((a, b) => a.gRank - b.gRank);
    const chipTag = c => c ? `<span class="jesp-chip"><span class="f">${({bboost: 'Bench Boost', '3xc': 'Triple Captain', freehit: 'Free Hit', wildcard: 'Wildcard'})[c] || c}</span><span class="a">${({bboost: 'BB', '3xc': 'TC', freehit: 'FH', wildcard: 'WC'})[c] || c}</span></span>` : '';
    const mv = t => { const d = t.nowRank - t.tRank; return d > 0 ? `<span class="mv up">▲${d}</span>` : d < 0 ? `<span class="mv down">▼${-d}</span>` : ''; };
    const meCard = M ? `<div class="jesp-me">
        <div><span class="l">${live ? 'Ao vivo + por jogar' : 'Esperas na J' + g}</span><b>${live && M.liveNow != null ? `${M.liveNow} → ≈${f1(M.gw)}` : '≈' + f1(M.gw)}</b><span class="s">${M.gRank}.º melhor dos 20${live ? '' : ` · ${pctR(M.pTop)} de seres o melhor`}</span></div>
        <div><span class="l">Na geral, no fim da J${g}</span><b>${M.tRank}.º ${mv(M)}</b><span class="s">${live ? `≈${Math.round(M.now + M.gw)} pts` : `entre ${M.lo}.º e ${M.hi}.º (80%) · ≈${Math.round(M.now + M.gw)} pts`}</span></div></div>` : '';
    const mx = Math.max(...rows.map(t => t.gw));
    el.innerHTML = `<div class="card-head"><div><h2>Classificação esperada da J${g}</h2><div class="card-sub">${after ? 'Com as equipas reais de cada um (onze, capitão e chip)' : 'Com o plantel atual de cada um (onze e capitão prováveis; as trocas desta jornada ainda não se sabem)'}${live ? ' · ao vivo: pontos de agora + pontos esperados de quem ainda não jogou' : ' · 3000 simulações da jornada'}.</div></div></div>
      ${meCard}
      <div class="jesp-list">${rows.map(t => `<button type="button" class="jesp-row${t.e === me ? ' me' : ''}${t.e === CMP_ENTRY[curMgr() === 'bruno' ? 'marco' : 'bruno'] ? ' other' : ''}" data-jespe="${t.e}">
        <span class="jesp-rk">${t.gRank}</span>
        <span class="jesp-who"><b>${nwEsc(t.L.m)}</b><small>${nwEsc(t.L.tn)} · C ${nwEsc(shortName(t.cap.name))} ${chipTag(t.chip)}</small></span>
        <span class="jesp-bar" aria-hidden="true"><i style="width:${Math.max(4, t.gw / mx * 100).toFixed(1)}%"></i></span>
        <span class="jesp-pts"><b>${live && t.liveNow != null ? t.liveNow : f1(t.gw)}</b><small>${live && t.liveNow != null ? `→ ≈${f1(t.gw)}${t.toPlay ? ` · ${t.toPlay} por jogar` : ''}` : pctR(t.pTop) + ' melhor'}</small></span>
        <span class="jesp-tot"><b>${t.tRank}.º</b> ${mv(t)}<small>${Math.round(t.now + t.gw)} pts</small></span></button>`).join('')}</div>
      <p class="note">Ordenado pelos pontos esperados na J${g}. À direita: a posição na geral no fim da jornada (▲▼ face a agora) e os pontos totais esperados. Toca num gestor para veres a equipa dele. Pontos esperados do modelo da app; ${live ? 'quem já jogou conta com os pontos reais.' : 'a percentagem é a probabilidade de fazer a maior pontuação da jornada.'}</p>`;
  }
  function jespLine() {
    const ls = document.getElementById('liga-stats'); if (!ls || document.getElementById('jesp-go')) return;
    ls.insertAdjacentHTML('afterend', `<p class="v79-line" id="jesp-go"><button type="button" class="linklike" data-v79go="competicao/jornadaesp">Classificação esperada no fim desta jornada ›</button></p>`);
  }
  document.addEventListener('click', ev => { const b = ev.target.closest('[data-jespe]'); if (!b) return; const e = +b.dataset.jespe; if (LEAGUE_SQUADS[e]) { V78.from = b; v78Open(e); } });
  // Placar do H2H (V74) depois do deadline: equipas reais (as mesmas contas desta lista), não a equipa sugerida.
  var v80PL = v74Placar;
  v74Placar = function () {
    v80PL();
    try {
      const el = document.getElementById('v74-placar'); if (!el || el.hidden || !v52After()) return;
      const eye = el.querySelector('.v74-pl-eye'); if (!eye || !/pontos esperados/.test(eye.textContent)) return;
      const m = curMgr(), J = jespCalc(); if (J.live) return;
      const A = J.T.find(t => t.e === CMP_ENTRY[m]), B = J.T.find(t => t.e === h2hOppEntry(m)); if (!A || !B || !A.sim || !B.sim) return;
      let w = 0, d = 0; const N = A.sim.length;
      for (let s = 0; s < N; s++) { const x = A.sim[s] + A.adj, y = B.sim[s] + B.adj; if (x > y) w++; else if (x === y) d++; }
      const pw = w / N, pd = d / N, pl = 1 - pw - pd;
      el.querySelector('.s.me b').textContent = f1(A.mean); el.querySelector('.s.op b').textContent = f1(B.mean);
      eye.textContent = `H2H · J${J.g} · pontos esperados · equipas reais`;
      const bar = el.querySelector('.winbar'), lb = el.querySelectorAll('.winlbl span');
      if (bar) { bar.querySelector('.w').style.width = pw * 100 + '%'; bar.querySelector('.d').style.width = pd * 100 + '%'; bar.querySelector('.l').style.width = pl * 100 + '%'; }
      if (lb.length === 3) { lb[0].textContent = 'Ganhas ' + pctR(pw); lb[1].textContent = 'Empate ' + pctR(pd); lb[2].textContent = 'Perdes ' + pctR(pl); }
    } catch (e) { console.error(e); }
  };
  function v80Refresh() { JESP.key = ''; try { jespLine(); } catch (e) {} try { lazyRender('competicao/classificacao', v74Placar); } catch (e) {} try { lazyRender('competicao/jornadaesp', renderJesp); } catch (e) { console.error(e); } }
  var V80_READY = true;
  v80Refresh();

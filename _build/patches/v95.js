  // ===================================================================
  // V95 (23 dez 2026): Top 300 — a posse de cada jogador nas equipas dos 300 primeiros da classificação mundial (pedido do Bruno).
  // Dados: history/top300.json (scripts/fpl_top.py). el[id] = [têm, titular, capitão, tinham na jornada anterior].
  // ===================================================================
  var T300 = {d: null, st: 0, by: 'own', pos: '', falta: false, lim: 20};
  function t300Pct(v, n) { const p = n ? v / n * 100 : 0; return p > 0 && p < 1 ? '<1%' : Math.round(p) + '%'; }
  function t300Of(id) { const d = T300.d, e = d && d.el[id]; return e ? {own: e[0] / d.n * 100, cap: e[2] / d.n * 100, dif: d.prev ? (e[0] / d.n - e[3] / d.nPrev) * 100 : null, e} : {own: 0, cap: 0, dif: d && d.prev ? 0 : null, e: [0, 0, 0, 0]}; }
  // o onze mais usado, numa formação válida (não olha ao orçamento)
  function t300Xi() {
    const v = p => t300Of(p.id).own, L = FULL_POOL.filter(p => T300.d.el[p.id]).sort((a, b) => v(b) - v(a)), by = c => L.filter(p => p.cls === c); let best = null;
    FORMATIONS.forEach(([d, m, f]) => { const xi = [...by('gk').slice(0, 1), ...by('def').slice(0, d), ...by('mid').slice(0, m), ...by('fwd').slice(0, f)]; if (xi.length !== 11) return; const s = xi.reduce((a, p) => a + v(p), 0); if (!best || s > best.s) best = {s, xi}; });
    return best ? best.xi : [];
  }
  var T300_BY = [['own', 'Usados'], ['cap', 'Capitão'], ['up', 'Comprados'], ['dn', 'Vendidos']];
  function t300List() {
    const my = mineIds(), k = T300.by, L = FULL_POOL.map(p => ({p, x: t300Of(p.id)})).filter(({p, x}) => (x.e[0] || x.e[3]) && (!T300.pos || p.cls === T300.pos) && (!T300.falta || !my.has(p.id)));
    const f = {own: x => x.own, cap: x => x.cap, up: x => x.dif, dn: x => -x.dif}[k];
    return L.filter(({x}) => k === 'own' ? x.e[0] : f(x) > 0).sort((a, b) => f(b.x) - f(a.x) || b.x.own - a.x.own);
  }
  function renderTop300() {
    const el = document.getElementById('t300-root'); if (!el) return;
    const d = T300.d;
    if (!d) { el.innerHTML = `<section class="card"><h2>Os 300 melhores do mundo</h2><p class="note">${T300.st === 1 ? 'A carregar as equipas…' : T300.st === 2 ? 'Não consegui ir buscar as equipas dos 300 melhores. Tenta mais tarde.' : 'As equipas dos 300 melhores só se veem na app publicada.'}</p></section>`; return; }
    const m = curMgr(), my = mineIds(), sq = squadOf(m).filter(Boolean), nm = p => nwEsc(shortName(p.name)), xi = t300Xi(), cap = xi.slice().sort((a, b) => t300Of(b.id).cap - t300Of(a.id).cap)[0];
    const top = FULL_POOL.filter(p => d.el[p.id]).sort((a, b) => d.el[b.id][0] - d.el[a.id][0]).slice(0, 15), tens = top.filter(p => my.has(p.id)).length, raros = sq.filter(p => t300Of(p.id).own < 10);
    const me = LEAGUE_STANDINGS.find(r => m === 'marco' ? r.marco : r.mine), CH = {wildcard: 'Wildcard', freehit: 'Free Hit', bboost: 'Bench Boost', '3xc': 'Triple Captain'}, chips = Object.entries(d.chips || {}).sort((a, b) => b[1] - a[1]);
    el.innerHTML = `<section class="card"><div class="card-head"><div><h2>Os 300 melhores do mundo</h2><div class="card-sub">As equipas que usaram na J${d.event}. Têm entre ${d.pts[1]} e ${d.pts[0]} pontos${me ? `; tu tens ${me.pts}` : ''}.</div></div></div>
        <div class="t300-2"><div class="v94-pit">${v85Side({xi, bench: [], cap, val: p => t300Pct(d.el[p.id][0], d.n), mark: p => !my.has(p.id)})}</div>
        <div><p class="t300-r">Tens <b>${tens} dos 15</b> jogadores mais usados.</p>
          <p class="note">O campo mostra o onze mais usado, sem olhar ao orçamento. Contorno amarelo = não tens. C = o capitão mais escolhido (${t300Pct(d.el[cap.id][2], d.n)}).</p>
          ${raros.length ? `<p class="note">Teus que menos de 10% deles têm: <b>${raros.map(nm).join(', ')}</b>.</p>` : ''}
          ${chips.length ? `<p class="note">Chips que usaram na J${d.event}: ${chips.map(([c, n]) => `${CH[c] || c} ${n}`).join(', ')}.</p>` : ''}</div></div></section>
      <section class="card t300-c"><div class="seg" role="group" aria-label="Ordenar">${T300_BY.filter(([k]) => d.prev || k === 'own' || k === 'cap').map(([k, t]) => `<button type="button" class="seg-btn" data-t3by="${k}" aria-pressed="${T300.by === k}">${t}</button>`).join('')}</div>
        <div class="v94-pos" role="group" aria-label="Filtrar">${[['', 'Todos'], ['gk', 'GR'], ['def', 'DEF'], ['mid', 'MED'], ['fwd', 'AVA']].map(([k, t]) => `<button type="button" data-t3pos="${k}" aria-pressed="${T300.pos === k}">${t}</button>`).join('')}<button type="button" data-t3falta aria-pressed="${T300.falta}">Só os que não tenho</button></div>
        <div id="t300-list"></div><p class="note">${T300.by === 'cap' ? 'Capitão = a braçadeira posta antes do deadline.' : T300.by !== 'own' ? `O número é a mudança em pontos percentuais face à J${d.prev}, nos mesmos 300 treinadores.` : d.prev ? `▲▼ = pontos percentuais face à J${d.prev}, nos mesmos 300 treinadores.` : ''} Equipas lidas a ${fmtQuando(d.generated)}. As trocas para a jornada seguinte só se sabem depois do deadline.</p></section>`;
    t300Rows();
  }
  function t300Rows() {
    const el = document.getElementById('t300-list'); if (!el) return; const L = t300List(), my = mineIds(), k = T300.by, d = T300.d;
    el.innerHTML = L.length ? `<ul class="v94-pl">${L.slice(0, T300.lim).map(({p, x}) => {
      const r = x.dif == null ? 0 : Math.round(x.dif), move = k === 'up' || k === 'dn', val = k === 'cap' ? t300Pct(x.e[2], d.n) : move ? `${x.dif > 0 ? '+' : '−'}${Math.abs(x.dif) < 1 ? '<1' : Math.abs(r)}` : t300Pct(x.e[0], d.n);
      return `<li class="v94-r"><button type="button" class="v94-rb" data-pid="${p.id}">${shirtSvg(p.team, p.cls)}<span class="v94-ri"><span class="v94-rn"><b>${nwEsc(shortName(p.name))}</b>${my.has(p.id) ? '<span class="v94-mine">teu</span>' : ''}<span class="v94-rp">£${p.price.toFixed(1)}M</span></span>
        <span class="t300-b" aria-hidden="true"><i style="width:${(k === 'cap' ? x.cap : x.own).toFixed(1)}%"></i></span><small class="t300-s">${k === 'own' ? '' : `têm-no ${t300Pct(x.e[0], d.n)} · `}FPL ${(p.own || 0).toFixed(1)}% · a tua liga ${p.lown || 0}%</small></span>
        <span class="t300-v"><b class="v94-rv">${val}</b>${k === 'own' && r ? `<small class="${r > 0 ? 'up' : 'dn'}">${r > 0 ? '▲' : '▼'} ${Math.abs(r)}</small>` : ''}</span></button></li>`; }).join('')}</ul>${L.length > T300.lim ? '<div style="text-align:center;margin-top:10px"><button type="button" class="btn" data-t3more>Mostrar mais</button></div>' : ''}` : '<p class="note">Nenhum jogador com estes filtros.</p>';
  }
  document.addEventListener('click', ev => {
    const b = ev.target.closest('[data-t3by], [data-t3pos], [data-t3falta], [data-t3more]'); if (!b) return;
    if (b.dataset.t3more != null) { T300.lim += 20; t300Rows(); return; }
    if (b.dataset.t3by) T300.by = b.dataset.t3by; else if (b.dataset.t3falta != null) T300.falta = !T300.falta; else T300.pos = b.dataset.t3pos;
    T300.lim = 20; renderTop300();
  });
  function v95Refresh() { lazyRender('mercado/top300', renderTop300); }
  (async function loadTop300() {
    if (window.__TOP300) { T300.d = window.__TOP300; v95Refresh(); return; }
    if (!/^https?:$/.test(location.protocol) || !(/github\.io$/.test(location.hostname) || new URLSearchParams(location.search).has('live'))) return;
    T300.st = 1;
    try { const r = await fetch('history/top300.json?t=' + Date.now(), {cache: 'no-store'}); if (!r.ok) throw new Error(r.status); T300.d = await r.json(); T300.st = 0; } catch (e) { T300.st = 2; }
    v95Refresh();
  })();
  var V95_READY = true;
  v95Refresh();


  // ===================================================================
  // V73 (10 dez 2026): visual novo — no telemóvel, o topo é a equipa (toca para mudar: folha com as duas equipas),
  // procurar, avisos e definições; separadores em interruptor lilás; «Quando jogam os teus» no Resumo.
  // ===================================================================
  function v73Rank(m) {
    const L = LEAGUE_SQUADS[CMP_ENTRY[m]]; if (!L || L.tot == null) return null;
    return {rank: 1 + Object.values(LEAGUE_SQUADS).filter(x => (x.tot || 0) > L.tot).length, tot: L.tot};
  }
  function v73Line(m) {
    const cp = (chipPlanFor(m) || {})[GW_META.next] || {}, st = SQUAD_STATE[m] || {};
    if (cp.chip && !cp.used) return `J${GW_META.next}: ${CHIP_NAMES[cp.chip] || cp.chip} (plano)`;
    return `J${GW_META.next}: ${st.ft ? st.ft + ' grátis' : 'sem grátis'}`;
  }
  function v73Top() {
    const tc = document.querySelector('.sidebar .team-card'); if (!tc) return;
    if (!document.getElementById('topa-av')) {
      tc.insertAdjacentHTML('afterbegin', '<span class="topa-av" id="topa-av" aria-hidden="true"></span>');
      const nm = document.getElementById('hero-h1'); if (nm) nm.insertAdjacentHTML('afterend', '<div class="topa-sub" id="topa-sub"></div>');
      tc.insertAdjacentHTML('beforeend', '<button type="button" id="topa-btn" aria-haspopup="dialog">Mudar de equipa</button>');
    }
    const r = v73Rank(curMgr()), sub = document.getElementById('topa-sub');
    if (sub) sub.textContent = r ? `${r.rank}.º na liga · ${r.tot} pts` : (curMgr() === 'marco' ? 'Marco' : 'Bruno');
    const b = document.getElementById('topa-btn'); if (b) b.setAttribute('aria-label', `Mudar de equipa: agora ${curMgr() === 'marco' ? 'Xarola Team' : 'Brunorussia FC'}`);
  }
  function v73Sheet(open) {
    let s = document.getElementById('team-sheet');
    if (!s) {
      document.body.insertAdjacentHTML('beforeend', '<div class="tsheet" id="team-sheet" hidden><div class="tsheet-bg" data-tsheet="close"></div><div class="tsheet-box" role="dialog" aria-modal="true" aria-label="Escolher equipa"></div></div>');
      s = document.getElementById('team-sheet');
    }
    if (!open) { s.hidden = true; return; }
    const cur = curMgr(), box = s.querySelector('.tsheet-box');
    box.innerHTML = '<div class="tsheet-h">Equipas</div>' + ['bruno', 'marco'].map(m => {
      const r = v73Rank(m);
      return `<button type="button" class="tsheet-it${m === cur ? ' on' : ''}" data-tsheet="${m}" aria-pressed="${m === cur}"><span class="topa-av ${m}" aria-hidden="true"></span>`
        + `<span class="t"><b>${m === 'bruno' ? 'Brunorussia FC' : 'Xarola Team'}</b><span>${m === 'bruno' ? 'Bruno' : 'Marco'}${r ? ` · ${r.rank}.º · ${r.tot} pts` : ''}</span><span class="s">${v73Line(m)}</span></span>`
        + `${m === cur ? '<span class="ok" aria-hidden="true">✓</span>' : ''}</button>`;
    }).join('') + '<p class="note" style="margin:0">Escolhes uma equipa e a app inteira passa para ela.</p>';
    s.hidden = false;
    const on = box.querySelector('.tsheet-it.on'); if (on) on.focus();
  }
  document.addEventListener('click', ev => {
    const t = ev.target.closest('[data-tsheet]');
    if (t) { const v = t.dataset.tsheet; v73Sheet(false); if (v !== 'close' && v !== curMgr()) { const b = document.querySelector(`.mswitch-btn[data-manager="${v}"]`); if (b) b.click(); } return; }
    if (ev.target.closest('#topa-btn')) v73Sheet(true);
  });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape') { const s = document.getElementById('team-sheet'); if (s && !s.hidden) v73Sheet(false); } });
  // Resumo: quando jogam os teus (dia, hora, jogo e as camisolas)
  function v73Games() {
    const el = document.getElementById('games-card'); if (!el) return;
    const m = curMgr(), g = HZ[0], sq = squadOf(m).filter(Boolean), X = pickXi(sq, 0), xi = new Set(X.xi.map(p => p.id)), games = new Map();
    sq.forEach(p => (FIX_AHEAD[g] || []).filter(f => f.h === p.team || f.a === p.team).forEach(f => { const k = f.h + '-' + f.a; if (!games.has(k)) games.set(k, {f, ps: []}); games.get(k).ps.push(p); }));
    const L = [...games.values()].sort((a, b) => String(a.f.k || '').localeCompare(String(b.f.k || '')));
    if (!L.length) { el.hidden = true; return; }
    const when = s => { if (!s) return {d: '—', t: ''}; const d = new Date(s), o = {timeZone: 'Europe/Lisbon'};
      return {d: ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'][new Date(d.toLocaleString('en-US', o)).getDay()], t: d.toLocaleTimeString('pt-PT', Object.assign({hour: '2-digit', minute: '2-digit'}, o))}; };
    const nm = p => nwEsc(shortName(p.name)) + (p === X.cap ? ' (C)' : '') + (xi.has(p.id) ? '' : ' · banco');
    el.hidden = false;
    el.innerHTML = `<div class="card-head"><div><h2>Quando jogam os teus</h2><div class="card-sub">J${g} · ${sq.length} jogadores em ${L.length} jogos</div></div></div>
      ${L.map(({f, ps}, i) => { const w = when(f.k); ps.sort((a, b) => (xi.has(b.id) - xi.has(a.id)) || epAt(b, 0) - epAt(a, 0));
        return `<div class="gm${i >= 6 ? ' v72-hid' : ''}"><span class="gm-d"><b>${w.d}</b>${w.t}</span><span class="gm-m">${nwEsc(TEAMS[f.h])} – ${nwEsc(TEAMS[f.a])}<span class="note">${ps.map(nm).join(', ')}</span></span><span class="gm-k">${ps.slice(0, 4).map(p => shirtSvg(p.team, p.cls)).join('')}</span></div>`; }).join('')}
      ${L.length > 6 ? `<button type="button" class="gm-more" data-gm-more>Os ${L.length} jogos →</button>` : ''}`;
  }
  document.addEventListener('click', ev => { const b = ev.target.closest('[data-gm-more]'); if (!b) return; b.closest('#games-card').querySelectorAll('.gm.v72-hid').forEach(x => x.classList.remove('v72-hid')); b.remove(); });
  function v73Refresh() {
    try { v73Top(); } catch (e) { console.error(e); }
    try { v73Games(); } catch (e) { console.error(e); }
  }
  var V73_READY = true;
  v73Refresh();

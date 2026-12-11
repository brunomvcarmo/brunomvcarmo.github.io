  // ===================================================================
  // V79 (11 dez 2026): mais lógica e melhor no computador.
  // 1. Cada informação num só sítio: nas Transferências o cartão roxo só mostra a troca (capitão e chip ficam no
  //    Resumo); os mosaicos do Resumo passam a uma faixa de atalhos (pontos → Época, posição → Classificação…);
  //    os 3 mosaicos da Classificação passam a uma linha.
  // 2. Menos linhas antes do conteúdo: a ☆ fica ao lado dos separadores (só a estrela) e «Com a troca / Plantel
  //    atual» vai para dentro do cartão do campo.
  // 9. Computador: largura máxima do conteúdo e as folhas (jogador, gestor) abrem como painel à direita, ao lado
  //    do conteúdo (dá para tocar noutro jogador/gestor com o painel aberto).
  // ===================================================================
  var V79 = {};
  function v79Go(v, s) { return `data-v79go="${v}/${s}"`; }
  // ---------- 1a. Transferências: só a troca ----------
  function v79HeroT() {
    const el = document.getElementById('sug-hero-t'); if (!el || el.hidden || !el.querySelector('.sh-eye')) return;
    const eye = el.querySelector('.sh-eye'); if (eye && !eye.dataset.v79) { eye.textContent = eye.textContent.replace(/^A sugestão da app para a J(\d+)/, 'A troca da J$1'); eye.dataset.v79 = 1; }
    el.querySelectorAll('.sh-row').forEach(r => {
      const k = (r.querySelector('.sh-k') || {}).textContent || '';
      if (k.trim() === 'Capitão' || (k.trim() === 'Chip' && r.querySelector('.sh-v.sh-fh'))) r.remove();
    });
    const acts = el.querySelector('.sh-acts');
    if (acts && !acts.querySelector('.v79-res')) {
      acts.querySelectorAll('[data-goto-sub="transferencias"], [data-goto-sub="onze"]').forEach(b => b.remove());
      acts.insertAdjacentHTML('beforeend', `<button type="button" class="btn v79-res" ${v79Go('semana', 'resumo')}>Capitão e chip: no Resumo ›</button>`);
    }
  }
  var v79RSH = renderSugHero;
  renderSugHero = function () { v79RSH(); try { v79HeroT(); } catch (e) { console.error(e); } };
  // ---------- 1b. Resumo: os mosaicos passam a uma faixa de atalhos ----------
  function v79Strip() {
    const leader = LEAGUE_STANDINGS[0];
    [['bruno', HISTORY, LEAGUE_STANDINGS.find(r => r.mine)], ['marco', MARCO_HISTORY, LEAGUE_STANDINGS.find(r => r.marco)]].forEach(([m, hist, row]) => {
      const el = document.getElementById('overview-kpis-' + m); if (!el || !row) return;
      const last = hist.slice().sort((a, b) => a.gw - b.gw).at(-1), d = last.points - last.avgPoints, x = OVERVIEW_EXTRA[m];
      const it = (go, big, small, sub) => `<button type="button" class="v79-it" ${go}><b>${big}</b><span>${small}</span><small>${sub}</small></button>`;
      el.classList.add('v79-kpis');
      el.innerHTML = it(v79Go('epoca', 'evolucao'), row.pts, 'pontos', row.rank === 1 ? 'líder' : `a ${leader.pts - row.pts} do 1.º`)
        + it(v79Go('competicao', 'classificacao'), row.rank + '.º', 'na liga', 'de 20')
        + it(v79Go('epoca', 'jornada'), last.points, `na J${last.gw}`, `<span class="${d >= 0 ? 'up' : 'down'}">${d > 0 ? '+' : ''}${d}</span> na média`)
        + it(v79Go('competicao', 'h2h'), x.h2hPos, 'no H2H', x.h2h);
    });
  }
  var v79RO = renderOverview;
  renderOverview = function () { v79RO(); try { v79Strip(); } catch (e) { console.error(e); } };
  // ---------- 1c. Classificação: uma linha em vez de 3 mosaicos ----------
  function v79LigaLine() {
    const el = document.getElementById('liga-stats'); if (!el) return;
    const leader = LEAGUE_STANDINGS[0];
    el.innerHTML = [['bruno', LEAGUE_STANDINGS.find(r => r.mine)], ['marco', LEAGUE_STANDINGS.find(r => r.marco)]].map(([m, r]) => r ? `<div class="mgr-view" data-mgr="${m}"><p class="v79-line">`
      + `<b>${r.rank}.º</b> de 20 · <b>${r.pts}</b> pts · ${r.pts === leader.pts ? 'és o líder' : `a <b>${leader.pts - r.pts}</b> do 1.º (${nwEsc(leader.manager)})`}</p></div>` : '').join('');
  }
  var v79RL = renderLiga;
  renderLiga = function () { v79RL(); try { v79LigaLine(); } catch (e) { console.error(e); } };
  // ---------- 2. menos linhas antes do conteúdo ----------
  function v79Stars() {
    document.querySelectorAll('.view > .fav-sub').forEach(b => {
      const t = b.textContent.replace(/^[☆★]\s*/, '').trim();
      b.setAttribute('aria-label', t); b.title = t; b.classList.toggle('on', /^★/.test(b.textContent.trim()));
    });
  }
  var v79RS = renderShortcuts;
  renderShortcuts = function () { v79RS(); try { v79Stars(); } catch (e) { console.error(e); } };
  function v79PitchMode() {
    const pm = document.getElementById('pitch-mode'), root = document.getElementById('pitch-root');
    if (!pm || !root || pm.parentElement === root.parentElement) return;
    root.parentElement.insertBefore(pm, root); pm.classList.add('v79-pm');
    pm.querySelectorAll('.seg-btn').forEach(b => { if (b.dataset.mode === 'sug') b.textContent = 'Com a troca'; if (b.dataset.mode === 'cur') b.textContent = 'Atual'; });
  }
  // ---------- 9. computador: as folhas abrem como painel à direita ----------
  function v79Side() {
    const open = ['v74-ps', 'v78-ms'].some(id => { const s = document.getElementById(id); return s && !s.hidden; });
    document.body.classList.toggle('v79-side', open && window.innerWidth >= 1100);
  }
  try { new MutationObserver(v79Side).observe(document.body, {attributes: true, attributeFilter: ['hidden'], subtree: true}); } catch (e) {}
  window.addEventListener('resize', v79Side);
  document.addEventListener('click', ev => { const b = ev.target.closest('[data-v79go]'); if (!b) return; const [v, s] = b.dataset.v79go.split('/'); showView(v, s); });
  function v79Refresh() {
    try { v79HeroT(); } catch (e) { console.error(e); }
    try { v79Stars(); } catch (e) { console.error(e); }
  }
  var V79_READY = true;
  try { v79PitchMode(); v79Strip(); v79LigaLine(); v79Refresh(); } catch (e) { console.error(e); }


  // ===== V72 (10 dez 2026): mais simples — separadores com botões (uma parte de cada vez) e o que é comprido fechado =====
  // Um separador com 4.º campo no V64_TABS ([[rótulo, [partes]], …]) mostra uma barra de botões; só as partes do botão
  // escolhido ficam à vista (as outras com hidden). showView/v64OpenPart escolhem o botão certo para uma parte antiga.
  var V72 = {sel: {}};
  function v72Tab(v, s) { const T = (V64_TABS[v] || []).find(t => t[0] === s); return T && T[3] ? T : null; }
  function v72SegBar(v, s, seg) {
    const cur = V72.sel[v + '/' + s] || 0;
    return `<div class="v72-segwrap"><div class="seg v72-seg" role="group" aria-label="Nesta página">${seg.map(([lab], i) => `<button type="button" class="seg-btn" data-v72="${v}/${s}" data-g="${i}" aria-pressed="${i === cur}">${lab}</button>`).join('')}</div></div>`;
  }
  function v72Select(v, s, g, quiet) {
    const T = v72Tab(v, s); if (!T) return;
    const seg = T[3]; g = Math.max(0, Math.min(seg.length - 1, g | 0)); V72.sel[v + '/' + s] = g;
    const keys = new Set(seg[g][1]), sv = document.querySelector(`.view[data-view="${v}"] > .subview[data-sub="${s}"]`); if (!sv) return;
    sv.querySelectorAll(':scope > [data-part]').forEach(pe => { const on = keys.has(pe.dataset.part), was = !pe.hidden; pe.hidden = !on; if (on && !was && !quiet) v64PartOpened(pe.dataset.part); });
    sv.querySelectorAll('[data-v72]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.g === g)));
    if (!quiet) { sv.querySelectorAll(':scope > [data-part]').forEach(pe => { if (!pe.hidden) v64PartOpened(pe.dataset.part); }); v72Crumb(v, s); }
  }
  function v72Pick(R, quiet) {
    const T = v72Tab(R.v, R.s); if (!T) return;
    const g = T[3].findIndex(([, ks]) => ks.includes(R.part)); if (g >= 0) v72Select(R.v, R.s, g, quiet);
  }
  function v72Crumb(v, s) {
    const T = v72Tab(v, s), c = document.getElementById('crumbs'); if (!T || !c) return;
    const view = document.querySelector(`.view[data-view="${v}"]`); if (!view || view.hidden) return;
    const g = V72.sel[v + '/' + s] || 0, first = T[3][g][1][0], part = T[2].find(p => p[0] === first);
    c.innerHTML = `${view.dataset.title || v} <span aria-hidden="true">›</span> <b>${T[1]}</b>${g > 0 ? ` <span aria-hidden="true">›</span> <b>${part ? part[1] : T[3][g][0]}</b>` : ''}`;
  }
  document.addEventListener('click', ev => {
    const b = ev.target.closest('[data-v72]'); if (!b) return;
    const [v, s] = b.dataset.v72.split('/'); v72Select(v, s, +b.dataset.g);
  });
  // abrir as partes fechadas (<details>) à volta de um elemento, para o mostrar
  function v72Reveal(el) { for (let d = el && el.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true; }
  function v72Open(id) { const d = document.getElementById(id); if (d) { d.open = true; return d; } return null; }
  // fechar num <details> o que é comprido e secundário (fica a um toque)
  function v72Wrap(nodes, id, title, desc) {
    nodes = nodes.filter(Boolean); if (!nodes.length || document.getElementById(id)) return null;
    const d = document.createElement('details'); d.className = 'part v72-fold'; d.id = id;
    d.innerHTML = `<summary><span class="part-t">${title}</span><span class="part-i">Abrir</span>${desc ? `<span class="part-d">${desc}</span>` : ''}</summary>`;
    nodes[0].parentNode.insertBefore(d, nodes[0]); nodes.forEach(n => d.appendChild(n));
    d.addEventListener('toggle', () => { if (d.open) { try { d.querySelectorAll('[data-part]').forEach(p => v64PartOpened(p.dataset.part)); } catch (e) {} } });
    return d;
  }
  const v72Next = el => { const L = []; for (let n = el && el.nextElementSibling; n; n = n.nextElementSibling) L.push(n); return L; };
  const v72Up = (id, sel) => { const e = document.getElementById(id); return e ? (sel ? e.closest(sel) : e) : null; };
  const v72Card = (root, h2) => { const r = typeof root === 'string' ? document.querySelector(root) : root; if (!r) return []; const c = [...r.querySelectorAll('section.card')].find(x => { const h = x.querySelector('h2'); return h && h.textContent.trim().startsWith(h2); }); if (!c) return []; const p = c.previousElementSibling; return p && p.classList.contains('sec-div') ? [p, c] : [c]; };
  // o que fica a seguir à última coisa à vista de um contentor dinâmico (previsões antigas, rivais) fecha-se sozinho
  function v72Tail(id, keep, title) {
    const el = document.getElementById(id); if (!el) return;
    const run = () => {
      const kids = [...el.children]; if (kids.length <= keep + 1 && (kids[kids.length - 1] || {}).className === 'part v72-fold v72-tail') return;
      const rest = kids.slice(keep).filter(k => !k.classList.contains('v72-tail')); if (rest.length < 1) return;
      ob.disconnect();
      const d = document.createElement('details'); d.className = 'part v72-fold v72-tail';
      d.innerHTML = `<summary><span class="part-t">${title(rest.length)}</span><span class="part-i">Abrir</span></summary>`;
      rest.forEach(k => d.appendChild(k)); el.appendChild(d);
      ob.observe(el, {childList: true});
    };
    const ob = new MutationObserver(run); ob.observe(el, {childList: true}); run();
  }
  function v72Fold() {
    // Esta semana › Onze e capitão
    v72Wrap(v72Next(document.getElementById('bench-card')), 'v72-onze-pts', 'Pontos esperados jogador a jogador', 'Esta jornada e as próximas 5, com o porquê de cada número');
    v72Wrap(v72Next(document.querySelector('[data-part="semana/capitao"] > .subview > .stack')), 'v72-estrat', 'Estratégia e diferenciais', 'Arriscar ou jogar pelo seguro, e os diferenciais a considerar');
    // Transferências: o essencial em cima; as opiniões e o planeador fechados
    v72Wrap([v72Up('sites-card', '.grid-2')], 'v72-sites', 'O que dizem os sites e a minha leitura', 'Projeções e opiniões da semana');
    { const pr = v72Up('auto-plan'); const sd = pr && pr.previousElementSibling && pr.previousElementSibling.classList.contains('sec-div') ? pr.previousElementSibling : null; if (sd) sd.remove();
      v72Wrap([pr, v72Up('plan-root')], 'v72-plan', 'Planear as próximas jornadas', 'Plano automático e plano à mão para as próximas 5'); }
    // Resumo: o «Antes do deadline» (explicação escrita) passa para as Transferências; «Depois da Jornada» para A época
    { const tb = v72Up('bruno-todo-list', '.mgr-view'), tm = v72Up('marco-todo-list', '.mgr-view'), tr = document.querySelector('[data-part="semana/transferencias"] > .subview');
      if (tr && tb) { const d = v72Wrap([tb, tm], 'v72-why', 'A explicação completa da semana', 'Quando, a troca, o capitão e o onze, em texto'); if (d) tr.appendChild(d); } }
    { const ab = v72Up('after-gw-bruno', '.mgr-view'), am = v72Up('after-gw-marco', '.mgr-view'), j = document.querySelector('[data-part="epoca/jornada"] > .subview');
      if (j && ab) { j.insertBefore(am, j.firstChild); j.insertBefore(ab, j.firstChild); } }
    document.querySelectorAll('.more-week').forEach(d => d.classList.add('v64-off'));
    // Chips: duplas e brancas fechadas
    v72Wrap([v72Up('dgw-card'), v72Up('dgw-plan')], 'v72-dgw', 'Duplas e brancas e chips da 2.ª metade (J20-J38)', 'Que equipas ficam sem jogo ou jogam duas vezes, e quando usar cada chip');
    // Jogos › Esta jornada: o calendário do plantel (está também em Calendário › O teu plantel)
    { const j = document.querySelector('[data-part="jogos/jornada"] > .subview'); const sd = j && [...j.children].find(x => x.classList.contains('sec-div') && /plantel/i.test(x.textContent));
      if (sd) v72Wrap([sd, ...v72Next(sd).filter(x => x.classList.contains('mgr-view'))], 'v72-jplantel', 'Jogo anterior e próximo de cada jogador', 'A dificuldade dos jogos do teu plantel'); }
    // Calendário › Equipas: as tabelas grandes fechadas
    v72Wrap(v72Card('[data-part="avancado/equipas"]', 'Forma e próximas 3'), 'v72-forma3', 'Forma e próximas 3 jornadas', 'Por equipa');
    v72Wrap(v72Card('[data-part="avancado/equipas"]', 'Quem cria mais'), 'v72-xgxa', 'Quem cria mais: xG e xA', 'Por equipa');
    // A minha época › Acerto da app: só a última jornada à vista
    v72Tail('pred-bruno', 1, n => `Jornadas anteriores (${n})`); v72Tail('pred-marco', 1, n => `Jornadas anteriores (${n})`); v72Tail('model-eval', 2, n => `Jornadas anteriores (${n})`);
  }
  // Rivais › A liga › Vigiar rivais: os 3 rivais mais próximos à vista, os outros a um toque
  function v72Rivals() {
    const root = document.getElementById('riv-root'); if (!root) return;
    const run = () => {
      const g = root.querySelector('.riv-grid'); if (!g || g.dataset.v72r) return;
      const kids = [...g.children]; g.dataset.v72r = '1'; if (kids.length <= 3) return;
      const b = document.createElement('button'); b.type = 'button'; b.className = 'btn v72-more'; b.textContent = `Ver os outros ${kids.length - 3} rivais`;
      kids.slice(3).forEach(k => k.classList.add('v72-hid'));
      b.addEventListener('click', () => { kids.forEach(k => k.classList.remove('v72-hid')); b.remove(); });
      g.after(b);
    };
    new MutationObserver(run).observe(root, {childList: true, subtree: false}); run();
  }

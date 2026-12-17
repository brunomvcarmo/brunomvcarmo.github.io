  // ===================================================================
  // V89 (17 dez 2026): simplificar e linguagem (/impeccable critique, parte 2 de 4).
  // Notícias oficiais da FPL em português, glossário num só sítio, verde-azulado só para o Marco, «Voltar» depois
  // de um atalho, o cartão da jornada mais curto, a contagem também no topo do telemóvel, a resposta das chips e
  // do Acerto em primeiro lugar, listas compactas (Classificação, Pesquisa, avisos do Resumo).
  // ===================================================================
  var V89 = {from: null};
  // ---------- notícias oficiais da FPL (inglês) → português ----------
  function v89Inj() { return v89Inj.d || (v89Inj.d = {
    'knee injury': 'Lesão no joelho', 'hamstring injury': 'Lesão na parte de trás da coxa', 'unspecified injury': 'Lesão',
    'ankle injury': 'Lesão no tornozelo', 'illness': 'Doença', 'thigh injury': 'Lesão na coxa', 'hip injury': 'Lesão na anca',
    'achilles injury': 'Lesão no tendão de Aquiles', 'muscular injury': 'Lesão muscular', 'calf injury': 'Lesão na barriga da perna',
    'foot injury': 'Lesão no pé', 'knock': 'Pancada', 'concussion': 'Concussão', 'back injury': 'Lesão nas costas',
    'lack of match fitness': 'Falta de ritmo de jogo', 'groin injury': 'Lesão na virilha', 'shoulder injury': 'Lesão no ombro',
    'suspended': 'Castigado', 'personal reasons': 'Motivos pessoais', 'ineligible to face parent club': 'Não pode jogar contra o clube dono do passe',
    'toe injury': 'Lesão num dedo do pé', 'head injury': 'Lesão na cabeça', 'wrist injury': 'Lesão no pulso', 'hand injury': 'Lesão na mão',
    'chest injury': 'Lesão no peito', 'elbow injury': 'Lesão no cotovelo', 'neck injury': 'Lesão no pescoço', 'leg injury': 'Lesão na perna',
    'abdominal injury': 'Lesão abdominal', 'rib injury': 'Lesão nas costelas', 'facial injury': 'Lesão na cara', 'broken leg': 'Perna partida',
    'broken foot': 'Pé partido', 'broken arm': 'Braço partido', 'cruciate ligament injury': 'Rotura de ligamentos cruzados', 'heel injury': 'Lesão no calcanhar',
    'quad injury': 'Lesão no quadríceps', 'adductor injury': 'Lesão nos adutores', 'red card': 'Expulso', 'international duty': 'Ao serviço da seleção',
    'loan': 'Emprestado', 'on loan': 'Emprestado', 'transferred': 'Transferido', 'left the club': 'Saiu do clube',
  }); }
  function v89Mes() { return {jan: 'jan', feb: 'fev', mar: 'mar', apr: 'abr', may: 'mai', jun: 'jun', jul: 'jul', aug: 'ago', sep: 'set', oct: 'out', nov: 'nov', dec: 'dez', january: 'jan'}; }
  function v89Dt(d, m) { return `${+d} ${v89Mes()[String(m).toLowerCase().slice(0, 3)] || m}`; }
  function newsPt(s) {
    if (!s) return s || '';
    const t = String(s).trim(); let m;
    if ((m = t.match(/^Has joined (.+?) on loan(?: for the rest of the season| until (\w+))?\.?$/i))) return `Emprestado (${m[1]})${m[2] ? ' até ' + (v89Mes()[m[2].toLowerCase().slice(0, 3)] || m[2]) : ' até ao fim da época'}`;
    if ((m = t.match(/^Has joined (.+?) permanently\.?$/i))) return `Transferido em definitivo (${m[1]})`;
    if ((m = t.match(/^Has joined (.+?)\.?$/i))) return `Saiu para o clube ${m[1]}`;
    if (/has (departed|left) the club/i.test(t)) return 'Saiu do clube';
    if (/not included in (the )?squad/i.test(t)) return 'Fora da lista de inscritos';
    if ((m = t.match(/^Suspended until (\d+) (\w+)/i))) return `Castigado até ${v89Dt(m[1], m[2])}`;
    const i = t.search(/\s+-\s+/), a = i >= 0 ? t.slice(0, i) : t, b = i >= 0 ? t.slice(i).replace(/^\s+-\s+/, '') : '';
    const A = v89Inj()[a.toLowerCase()] || a;
    let B = b;
    if ((m = b.match(/^(\d+)% chance of playing/i))) B = `${m[1]}% de jogar`;
    else if (/^unknown return date/i.test(b)) B = 'sem data de regresso';
    else if ((m = b.match(/^Expected back (\d+) (\w+)/i))) B = `deve voltar a ${v89Dt(m[1], m[2])}`;
    else if ((m = b.match(/^Suspended until (\d+) (\w+)/i))) B = `castigado até ${v89Dt(m[1], m[2])}`;
    return B ? `${A} — ${B}` : A;
  }

  // ---------- glossário: um cartão nas Regras e fontes com todas as palavras difíceis ----------
  Object.assign(GLOSS, {
    hit: ['Hit (−4)', 'Cada transferência a mais do que as grátis custa 4 pontos, descontados no total da jornada.'],
    dez: ['10+ pts', 'A probabilidade de o jogador fazer 10 pontos ou mais nessa jornada — uma boa jornada de capitão.'],
    ticker: ['Dificuldade dos jogos', 'Tabelas de dificuldade (xgstat e OddAlerts) que dão a cada jogo uma nota de 1 (fácil) a 5 (difícil), em casa e fora.'],
    cf: ['(C) e (F)', '(C) = joga em casa; (F) = joga fora.'],
    posse: ['Posse', '% de todos os jogadores da FPL que têm o jogador no plantel. «Liga» = o mesmo, só nas 20 equipas da tua liga.'],
    dupla: ['Dupla e branca', 'Dupla = a equipa joga duas vezes na mesma jornada (os jogadores somam os dois jogos). Branca = não joga nessa jornada.'],
  });
  function v89Gloss() {
    const sv = document.querySelector('.view[data-view="avancado"] .subview[data-sub="regras"], [data-part="avancado/regras"] > .subview');
    if (!sv || document.getElementById('v89-gloss')) return;
    const keys = Object.keys(GLOSS).sort((a, b) => GLOSS[a][0].localeCompare(GLOSS[b][0], 'pt'));
    sv.insertAdjacentHTML('afterbegin', `<section class="card" id="v89-gloss"><h2>Glossário</h2><div class="card-sub">As palavras e siglas da app, explicadas. Também aparecem nos botões «?» ao lado de cada uma.</div>
      <dl class="v89-dl">${keys.map(k => `<div><dt>${GLOSS[k][0]}</dt><dd>${GLOSS[k][1]}</dd></div>`).join('')}</dl></section>`);
  }
  try { const R = APP_INDEX.find(x => x.v === 'avancado' && x.s === 'regras'); if (R) (R.syn = R.syn || []).push('glossário', 'glossario', 'siglas', 'o que quer dizer', 'palavras'); } catch (e) {}

  // ---------- Frente a frente: as cores dos dois são as de cada um; um rival fica em cinzento ----------
  var v89V76 = v76Render;
  v76Render = function () {
    v89V76();
    const el = document.getElementById('v76-cf'); if (!el || el.hidden) return;
    const m = curMgr(), oe = +((document.getElementById('v76-sel') || {}).value || 0), other = m === 'bruno' ? 'marco' : 'bruno';
    const col = k => (k === 'marco' ? '#0E8F8A' : '#5B2C83');
    el.style.setProperty('--duel-b', col(m));
    el.style.setProperty('--duel-m', oe === CMP_ENTRY[other] ? col(other) : 'var(--ink-2)');
    const sides = el.querySelectorAll('.dp-side');
    if (sides[0]) { sides[0].classList.remove('bruno', 'marco'); sides[0].classList.add(m); }
    if (sides[1]) { sides[1].classList.remove('bruno', 'marco', 'rival'); sides[1].classList.add(oe === CMP_ENTRY[other] ? other : 'rival'); }
  };

  // ---------- «Voltar» depois de um atalho que muda de separador ----------
  function v89Here() {
    const v = document.querySelector('.view[data-view]:not([hidden])'); if (!v) return null;
    const t = v.querySelector(':scope > .subtabs .subtab[aria-selected="true"]');
    return {v: v.dataset.view, s: t ? t.dataset.sub : '', n: t ? t.textContent.replace(/\s+\d+$/, '').trim() : (v.dataset.title || ''), y: window.scrollY};
  }
  function v89BackClear() { const b = document.getElementById('v89-back'); if (b) b.remove(); }
  document.addEventListener('click', ev => {
    const go = ev.target.closest('[data-goto], [data-v74go], [data-v79go], [data-go], [data-act="cmp"], [data-act="plan"]');
    if (go && !go.closest('.nav, .mnav, .subtabs, #v89-back, .tour, .tut')) {
      const from = v89Here();
      setTimeout(() => {
        const to = v89Here(); if (!from || !to || (to.v === from.v && to.s === from.s)) return;
        v89BackClear(); V89.from = from;
        const view = document.querySelector(`.view[data-view="${to.v}"]`); if (!view) return;
        const bar = view.querySelector(':scope > .subtabs');
        const html = `<button type="button" class="v89-back linklike" id="v89-back">‹ Voltar a ${nwEsc(from.n || 'onde estavas')}</button>`;
        if (bar) bar.insertAdjacentHTML('beforebegin', html); else view.insertAdjacentHTML('afterbegin', html);
      }, 0);
      return;
    }
    if (ev.target.closest('#v89-back')) { const f = V89.from; v89BackClear(); if (f) { showView(f.v, f.s); setTimeout(() => window.scrollTo(0, f.y), 50); } return; }
    if (ev.target.closest('.nav-item, .mnav-btn, .subtab')) v89BackClear();
  }, true);

  // ---------- cartão da jornada: a alternativa numa linha (a explicação completa fica nas Transferências) ----------
  function v89Alt() {
    const mgr = curMgr(), M = SUGGESTED_MOVES[mgr] || {};
    document.querySelectorAll('.sug-hero').forEach(hero => {
      const alt = hero.querySelector('.sh-alt'), price = hero.querySelector('.v77-price');
      if (alt && !alt.dataset.v89 && M.alt && (M.alt.transfers || []).length) {
        const sq = squadOf(mgr).filter(Boolean), A = shGain(sq, M.alt.transfers);
        const mv = M.alt.transfers.map(x => `${shortName(FULL_POOL_BY_ID[x.out].name)} → ${shortName(FULL_POOL_BY_ID[x.in].name)}`).join(' e ');
        alt.dataset.v89 = '1';
        alt.innerHTML = `Alternativa: <b>${mv}</b> — ≈${sgn(A.g1)} na J${GW_META.next} · ≈${sgn(A.g5)} em ${HZ.length} jornadas. <button type="button" class="linklike" data-goto="semana" data-goto-sub="transferencias">Porquê ›</button>`;
        alt.querySelector('[data-goto]').addEventListener('click', () => showView('semana', 'transferencias'));
      }
      // o aviso de preço é sobre quem entra na alternativa: fica junto dela
      if (alt && price && !((M.transfers || []).length) && !price.dataset.v89) { price.dataset.v89 = '1'; alt.appendChild(price); price.classList.add('v89-in-alt'); }
    });
  }
  var v89RSH = renderSugHero;
  renderSugHero = function () { v89RSH(); try { v89Alt(); } catch (e) { console.error(e); } };

  // ---------- topo do telemóvel: quanto falta para o deadline ----------
  function v89TopDl() {
    const sub = document.getElementById('topa-sub'); if (!sub) return;
    const L = typeof v88Left === 'function' ? v88Left() : null;
    let s = sub.querySelector('.v89-tdl');
    if (!L) { if (s) s.remove(); return; }
    if (!s) {
      const t = sub.firstChild; if (t && t.nodeType === 3) t.textContent = t.textContent.replace('.º na liga', '.º');   // cabe numa linha
      sub.insertAdjacentHTML('beforeend', ' · <span class="v89-tdl"></span>'); s = sub.querySelector('.v89-tdl');
    }
    s.textContent = 'fecha ' + L.txt.replace(/^faltam /, ''); s.classList.toggle('urg', L.urg);
  }
  try { const sub = document.getElementById('topa-sub'); if (sub) new MutationObserver(() => { if (!sub.querySelector('.v89-tdl')) v89TopDl(); }).observe(sub, {childList: true}); } catch (e) {}
  setInterval(v89TopDl, 30000);

  // ---------- Chips: a resposta primeiro ----------
  function v89Chips() {
    const part = document.querySelector('[data-part="semana/chips"]'); if (!part) return;
    const sv = part.querySelector(':scope > .subview') || part; let el = document.getElementById('v89-chipv');
    if (!el) { sv.insertAdjacentHTML('afterbegin', '<section class="card v89-chipv" id="v89-chipv"></section>'); el = document.getElementById('v89-chipv'); }
    const mgr = curMgr(), P = typeof chipPlanFor === 'function' ? chipPlanFor(mgr) : CHIP_PLAN, g = GW_META.next, cp = P[g] || {};
    const now = cp.chip && !cp.used ? CHIP_NAMES[cp.chip] : null;
    const nx = Object.keys(P).map(Number).sort((a, b) => a - b).find(k => k > g && P[k].chip && !P[k].used);
    el.innerHTML = `<div class="v89-cv-k">Na J${g}</div><div class="v89-cv-v">${now ? `Usa o <b>${now}</b>` : '<b>Sem chip</b>'}</div>
      <p class="note">${nx ? `A seguir: ${CHIP_NAMES[P[nx].chip]} na J${nx}.` : 'Sem mais chips planeados para já.'} O porquê e o plano completo estão abaixo.</p>`;
  }

  // ---------- Pesquisa: lista compacta (sem os jogos e a forma em cada cartão) ----------
  var V89_CMPK = 'fpl-v89-compacta';
  function v89PlCompact() {
    const body = document.getElementById('pl-body'); if (!body) return;
    let on = lsGet(V89_CMPK); if (on == null) on = window.innerWidth < 700;
    body.classList.toggle('v89-cmp', !!on);
    const head = document.querySelector('#pl-count'); if (!head) return;
    let b = document.getElementById('v89-plc');
    if (!b) { head.closest('.card-head').insertAdjacentHTML('beforeend', '<button type="button" class="btn small" id="v89-plc"></button>'); b = document.getElementById('v89-plc'); b.addEventListener('click', () => { lsSet(V89_CMPK, !body.classList.contains('v89-cmp')); v89PlCompact(); }); }
    b.textContent = on ? 'Ver os jogos de cada um' : 'Lista compacta';
    b.setAttribute('aria-pressed', String(!on));
  }

  // ---------- Resumo: avisos só com o texto (os cartões dos jogadores aparecem em «Ver todos os avisos») ----------
  document.addEventListener('click', ev => { const b = ev.target.closest('#alerts .v72-more'); if (b) { const a = document.getElementById('alerts'); if (a) a.classList.add('v89-all'); } }, true);

  // ---------- Acerto: uma frase antes dos números ----------
  function v89Verdict(E) {
    const b = E.bias < -0.3 ? 'esperou demasiado' : E.bias > 0.3 ? 'esperou pouco' : 'não puxou para nenhum lado';
    const c = E.corr >= 0.5 ? 'ordenou bem quem ia fazer mais pontos' : E.corr >= 0.3 ? 'ordenou razoavelmente quem ia fazer mais pontos' : 'ordenou mal quem ia fazer mais pontos';
    return `<b>Em resumo:</b> a app falhou em média ${f1(E.mae)} pts por jogador, ${b}, acertou a 2 pts ou menos em ${Math.round(E.within2 * 100)}% dos jogadores e ${c}.`;
  }

  function v89Refresh() {
    try { v89Gloss(); } catch (e) { console.error(e); }
    try { v89Chips(); } catch (e) { console.error(e); }
    try { v89PlCompact(); } catch (e) { console.error(e); }
    try { v89TopDl(); } catch (e) { console.error(e); }
    try { v89Alt(); } catch (e) { console.error(e); }
  }
  var v89RFM = refreshForManager;
  refreshForManager = function () { const x = v89RFM.apply(this, arguments); v89Refresh(); return x; };
  var V89_READY = true;
  try { renderAlerts(); } catch (e) { console.error(e); }
  try { renderModelEval(); } catch (e) { console.error(e); }
  try { renderSugHero(); } catch (e) { console.error(e); }
  v89Refresh();
  window.addEventListener('load', () => setTimeout(v89Refresh, 0));

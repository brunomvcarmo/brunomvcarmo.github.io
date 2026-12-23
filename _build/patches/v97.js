  // ===================================================================
  // V97 (23 dez 2026): melhorar o que já existe (pedido do Bruno): tabelas inteiras no telemóvel, calendário das equipas numa grelha,
  // a mesma linha de jogador em todas as listas (playerCard), as partes num só botão no telemóvel e as explicações fechadas num «?».
  // ===================================================================
  function v97Cal() {
    const el = document.getElementById('v97-cal'); if (!el) return;
    const G = Object.keys(FIX_AHEAD).map(Number).sort((a, b) => a - b), my = new Set(squadOf(curMgr()).filter(Boolean).map(p => p.team)), F = (id, g) => fixturesFor(id, g);
    const av = id => { const x = G.flatMap(g => F(id, g)).map(f => f.d); return x.length ? x.reduce((a, b) => a + b, 0) / x.length : 9; };
    el.style.setProperty('--n', G.length);
    el.innerHTML = `<span></span>${G.map(g => `<span class="h">J${g}</span>`).join('')}` + Object.keys(TEAMS).map(Number).sort((a, b) => av(a) - av(b)).map(id => `<span class="n${my.has(id) ? ' me' : ''}" title="${TEAMS[id]}, dificuldade média ${av(id).toFixed(1)}">${shirtSvg(id, 'def')}<span class="s">${SHORT(id)}</span><span class="l">${TEAMS[id]}</span></span>`
      + G.map(g => { const L = F(id, g); if (!L.length) return '<i class="k0" title="sem jogo">–</i>'; const n = Math.max(1, Math.min(5, Math.round(L.reduce((s, f) => s + f.d, 0) / L.length)));
        return `<i class="k${n}" title="J${g}: ${L.map(f => `${TEAMS[f.opp]} (${f.home ? 'casa' : 'fora'}), dificuldade ${f.d.toFixed(1)}`).join(' e ')}">${L.map(f => f.home ? SHORT(f.opp) : SHORT(f.opp).toLowerCase()).join('+')}</i>`; }).join('')).join('');
  }
  // «O que a liga tem e tu não» era sempre a lista do Bruno: agora é a do gestor escolhido
  function v97Gaps() {
    const el = document.getElementById('liga-template-gaps'); if (!el) return;
    const G = v52Gaps(curMgr()).map(g => ({g, p: FULL_POOL_BY_NAME[g.name]})).filter(x => x.p);
    el.innerHTML = G.length ? playerCards(G.map(x => x.p), (p, i) => ({mine: false, big: [G[i].g.pct + '%', 'da liga'], note: G[i].g.note})) : '<p class="note">Tens todos os mais usados.</p>';
  }
  // o texto do orçamento era escrito à mão (e ficou parado na J6): passa a sair do plantel
  function v97Budget() {
    const el = document.getElementById('v97-bud'); if (!el) return;
    const sq = squadOf('bruno').filter(Boolean).slice().sort((a, b) => b.price - a.price), T = sq.reduce((s, p) => s + p.price, 0), A = sq.slice(0, 3), B = sq.slice(-4), s = L => L.reduce((t, p) => t + p.price, 0), nm = L => pl93And(L.map(p => shortName(p.name)));
    el.textContent = `Os três mais caros (${nm(A)}) levam £${s(A).toFixed(1)}M, ${Math.round(s(A) / T * 100)}% do plantel. Os quatro mais baratos (${nm(B)}) custam £${s(B).toFixed(1)}M juntos.`;
  }
  // explicações compridas: ficam num «?» e abrem ao tocar (só CSS e uma classe, para não estragar o que se redesenha)
  var V97_NO = '.sug-hero, [data-part="avancado/regras"], #news-root, #t300-root, #todo, #alerts, #pl93, #v89-chipv, #pl-body, .pcard, .v96, [role="dialog"], .v88-wc, .nuvem-faixa';
  // o que traz dados (de quem é, contra quem, o que falta) fica sempre à vista
  var V97_DATA = /^(Brunorussia FC|Xarola Team|Nada oficial|Triple Captain|Bench Boost|Free Hit|Wildcard|Distância agora)|Plano: /;
  // nomes completos da FPL («Alysson Edward Franco da Rocha dos Santos») nos textos d'A minha época
  var V97_LONG = (() => { try { const k = Object.keys(SHORT_NAME).filter(n => n.length > 21); return k.length ? new RegExp(k.map(n => n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'g') : null; } catch (e) { return null; } })();
  function v97Names() {
    if (!V97_LONG) return;
    document.querySelectorAll('.main [data-part^="epoca/"]').forEach(r => { const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT); let t; while ((t = w.nextNode())) { V97_LONG.lastIndex = 0; if (t.data.length > 21 && V97_LONG.test(t.data)) t.data = t.data.replace(V97_LONG, n => shortName(n)); } });
  }
  function v97Quiet() {
    document.querySelectorAll('.main .card .card-sub:not([data-q97]), .main .card p.note:not([data-q97]), .main .card div.note:not([data-q97]), .main .callout.info:not([data-q97])').forEach(el => {
      const T = el.textContent.trim(), n = T.length; if (!n) return;
      const sub = el.classList.contains('card-sub'), on = n > (sub ? 85 : 150) && !el.closest(V97_NO) && !V97_DATA.test(T) && !el.parentElement.closest('[data-q97="1"]') && !el.querySelector('button:not(.qbtn), a, input, select, ul, table');
      el.dataset.q97 = on ? '1' : '0'; if (!on) return;
      el.classList.add('v97-f'); el.tabIndex = 0; el.setAttribute('role', 'button'); el.setAttribute('aria-expanded', 'false');
      const b = el.classList.contains('callout') && el.querySelector('b'), lab = sub ? 'O que é isto' : b && b.textContent.length < 40 ? b.textContent.trim() : ((T.match(/^"([^"]{3,28})"/) || [])[1] || 'Como se lê') .replace(/^(?!Como se lê)(.+)$/, '«$1»?'); el.dataset.lab = lab; el.setAttribute('aria-label', lab);
    });
  }
  function v97Open(el) { el.classList.remove('v97-f'); el.removeAttribute('role'); el.removeAttribute('tabindex'); el.removeAttribute('aria-label'); el.setAttribute('aria-expanded', 'true'); }
  document.addEventListener('click', ev => { const e = ev.target.closest('.v97-f'); if (e) { ev.preventDefault(); v97Open(e); } });
  document.addEventListener('keydown', ev => { if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.classList && ev.target.classList.contains('v97-f')) { ev.preventDefault(); v97Open(ev.target); } });
  document.addEventListener('change', ev => { const s = ev.target.closest('[data-v97]'); if (!s) return; const [v, p] = s.dataset.v97.split('/'); v72Select(v, p, +s.value); window.scrollTo({top: 0}); });
  // «Porquê» dentro de uma linha de jogador não abre a folha
  document.addEventListener('click', ev => { if (ev.target.closest('.v97-m')) ev.stopPropagation(); }, true);
  try { const e = document.querySelector('[data-part="avancado/equipas"] > .subview'), c = document.getElementById('v97-calc'); if (e && c) { const rest = [...e.children].filter(x => x !== c); e.prepend(c); v72Wrap(rest, 'v97-eq', 'Ataque, defesa e quem cria mais', 'Golos esperados, forma das equipas e o perfil dos capitães'); } } catch (e) { console.error(e); }
  // Europa: a tabela de cada clube (11 ecrãs no telemóvel) fica fechada
  try { const h = [...document.querySelectorAll('.sec-div')].find(x => x.textContent.trim() === 'Europa por equipa'), n = h && h.nextElementSibling; if (n) { v72Wrap([n], 'v97-eu', 'Calendário europeu de cada clube', 'Todos os jogos a meio da semana e os dias de descanso'); h.remove(); } } catch (e) { console.error(e); }
  function v97Refresh() { [v97Cal, v97Gaps, v97Budget, v97Quiet, v97Names].forEach(f => { try { f(); } catch (e) { console.error(e); } }); }
  (function () { let t = 0; const m = document.querySelector('.main'); if (m) new MutationObserver(() => { if (!t) t = requestAnimationFrame(() => { t = 0; v97Quiet(); v97Names(); }); }).observe(m, {childList: true, subtree: true}); })();
  var V97_READY = true;
  v97Refresh();

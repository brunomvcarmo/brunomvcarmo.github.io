"""V72 (10 dez 2026): a app mais simples. Pedido: "pensa como fazer a app mais simples… faz tudo".
- Separadores com botões (4.º campo no V64_TABS): uma parte de cada vez, em vez de muitas partes empilhadas/fechadas.
- 20 separadores → 15: Rivais (Classificação · Confrontos · A liga), Jogadores (Pesquisa com Comparador · Laboratório),
  A minha época (A época · Acerto da app). Saem a Equipa simulada e o Simulador de trocas (o Laboratório faz o mesmo).
- Resumo: perguntas rápidas no topo; o «O que fazer» só aparece quando não há cartão da sugestão (depois do deadline);
  3 avisos à vista; a explicação escrita passa para as Transferências e o «Depois da Jornada» para A época.
- O que é comprido fica fechado: pontos jogador a jogador, estratégia do capitão, sites, planeador, duplas e brancas,
  tabelas das equipas, previsões antigas e os rivais além dos 3 mais próximos.
Código: v72.js + v72.css. Uso (a partir da raiz, depois do patch71.py): python3 _build/patches/patch72.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v72.css').read_text(encoding='utf-8') + '</style>')
TABS = """  var V64_TABS = {
    semana: [['resumo', 'Resumo', [['semana/resumo', 'Resumo']]],
      ['onze', 'Onze e capitão', [['semana/onze', 'Onze e banco'], ['semana/capitao', 'Capitão']], [['Onze e banco', ['semana/onze']], ['Capitão', ['semana/capitao']]]],
      ['transferencias', 'Transferências', [['semana/transferencias', 'A troca desta semana'], ['semana/antesdepois', 'Antes e depois da troca'], ['semana/registo', 'Registar o que fiz']],
        [['A troca desta semana', ['semana/transferencias', 'semana/antesdepois']], ['Registar o que fiz', ['semana/registo']]]],
      ['chips', 'Chips', [['semana/chips', 'Chips']]],
      ['noticias', 'Notícias', [['semana/noticias', 'Notícias']]]],
    jogos: [['jornada', 'Esta jornada', [['jogos/jornada', 'Jogos da jornada'], ['jogos/onzes', 'Onzes prováveis']], [['Jogos', ['jogos/jornada']], ['Onzes prováveis', ['jogos/onzes']]]],
      ['aovivo', 'Ao vivo', [['jogos/aovivo', 'Ao vivo']]],
      ['calendario', 'Calendário', [['jogos/plantelcal', 'O teu plantel'], ['avancado/equipas', 'Calendário e equipas'], ['jogos/europa', 'Europa e descanso']],
        [['O teu plantel', ['jogos/plantelcal']], ['Equipas', ['avancado/equipas']], ['Europa e descanso', ['jogos/europa']]]]],
    competicao: [['classificacao', 'Classificação', [['competicao/classificacao', 'Classificação'], ['competicao/previsao', 'Previsão da classificação'], ['competicao/orcamentos', 'Orçamentos e chips']],
        [['Classificação', ['competicao/classificacao']], ['Previsão', ['competicao/previsao']], ['Orçamentos e chips', ['competicao/orcamentos']]]],
      ['confrontos', 'Confrontos', [['competicao/duelo', 'Bruno vs Marco'], ['competicao/h2h', 'Adversário H2H'], ['competicao/comparar', 'Comparar com qualquer gestor'], ['competicao/ganhar', 'Equipa para ganhar a…']],
        [['Bruno vs Marco', ['competicao/duelo']], ['Adversário H2H', ['competicao/h2h']], ['Outro gestor', ['competicao/comparar']], ['Para ganhar a…', ['competicao/ganhar']]]],
      ['liga', 'A liga', [['competicao/vigiar', 'Vigiar rivais'], ['avancado/capitaes', 'Capitães da liga'], ['avancado/lacunas', 'O que a liga tem e tu não'], ['avancado/posse', 'O teu plantel na liga']],
        [['Vigiar rivais', ['competicao/vigiar']], ['Capitães', ['avancado/capitaes']], ['O que a liga tem e tu não', ['avancado/lacunas', 'avancado/posse']]]]],
    mercado: [['pesquisa', 'Pesquisa', [['mercado/pesquisa', 'Pesquisa'], ['mercado/forma', 'Em forma'], ['mercado/precos', 'Preços e alternativas'], ['mercado/lesoes', 'Lesões e castigos'],
        ['avancado/hot', 'Diferenciais'], ['mercado/discorda', 'Onde a app discorda'], ['mercado/comparador', 'Comparador']],
        [['Todos', ['mercado/pesquisa']], ['Em forma', ['mercado/forma']], ['Preços', ['mercado/precos']], ['Lesões', ['mercado/lesoes']], ['Diferenciais', ['avancado/hot']], ['A app discorda', ['mercado/discorda']], ['Comparador', ['mercado/comparador']]]],
      ['lab', 'Laboratório', [['mercado/lab', 'Laboratório'], ['mercado/ideal', 'Equipa ideal']], [['Laboratório', ['mercado/lab']], ['Equipa ideal', ['mercado/ideal']]]]],
    epoca: [['evolucao', 'A época', [['epoca/evolucao', 'Evolução e ranking'], ['epoca/jornada', 'Por jornada'], ['epoca/decisoes', 'As tuas decisões'], ['epoca/detalhe', 'Jogador a jogador'], ['epoca/orcamento', 'Orçamento do plantel']],
        [['Evolução', ['epoca/evolucao']], ['Por jornada', ['epoca/jornada']], ['Decisões', ['epoca/decisoes']], ['Jogador a jogador', ['epoca/detalhe']], ['Orçamento', ['epoca/orcamento']]]],
      ['acerto', 'Acerto da app', [['epoca/previsoes', 'Previsões contra o real'], ['avancado/calibracao', 'Calibração automática']], [['Previsões contra o real', ['epoca/previsoes']], ['Calibração', ['avancado/calibracao']]]]],
    avancado: [['regras', 'Regras e fontes', [['avancado/regras', 'Regras e fontes']]]],
  };
"""
a = s.index('  var V64_TABS = {\n'); b = s.index('  var V64_DESC = {')
s = s[:a] + TABS + (HERE / 'v72.js').read_text(encoding='utf-8').lstrip('\n') + s[b:]
# o mapa das chaves antigas sabe que a parte está num separador com botões; Equipa simulada e Simulador → Laboratório
rep("  Object.keys(V64_TABS).forEach(v => V64_TABS[v].forEach(([s, n, parts]) => parts.forEach(([key, title, det], i) => { V64_REMAP[key] = {v, s, part: key, i, det: !!det, title: title || n}; })));\n",
    "  Object.keys(V64_TABS).forEach(v => V64_TABS[v].forEach(([s, n, parts, seg]) => parts.forEach(([key, title, det], i) => { V64_REMAP[key] = {v, s, part: key, i, det: !!det && !seg, seg: !!seg, title: title || n}; })));\n"
    "  ['mercado/simulada', 'avancado/simulador'].forEach(k => { V64_REMAP[k] = Object.assign({}, V64_REMAP['mercado/lab']); });   // V72: o Laboratório faz o mesmo\n")
rep("    return !!(view && !view.hidden && sv && !sv.hidden && (el.tagName !== 'DETAILS' || el.open));",
    "    return !!(view && !view.hidden && sv && !sv.hidden && !el.hidden && (el.tagName !== 'DETAILS' || el.open) && !(el.closest('details:not([open])')));")
rep("  function v64OpenPart(key, scroll) {\n    const el = v64PartEl(key); if (!el) return;\n",
    "  function v64OpenPart(key, scroll) {\n    { const R = V64_REMAP[key]; if (R && R.seg) v72Pick(R); }   // V72\n    const el = v64PartEl(key); if (!el) return;\n")
rep("      V64_TABS[v].forEach(([s, n, parts]) => {\n        const sv = document.createElement('div'); sv.className = 'subview'; sv.dataset.sub = s; sv.hidden = true;\n        if (parts.length > 1) sv.insertAdjacentHTML",
    "      V64_TABS[v].forEach(([s, n, parts, seg]) => {\n        const sv = document.createElement('div'); sv.className = 'subview'; sv.dataset.sub = s; sv.hidden = true;\n"
    "        const grpOf = k => seg ? seg.findIndex(([, ks]) => ks.includes(k)) : -1, firstOf = k => seg && seg[grpOf(k)] && seg[grpOf(k)][1][0] === k;\n"
    "        if (seg) sv.insertAdjacentHTML('beforeend', v72SegBar(v, s, seg));\n        else if (parts.length > 1) sv.insertAdjacentHTML")
rep("          const w = document.createElement(det ? 'details' : 'section');\n          w.className = 'part'; w.dataset.part = key; w.id = 'part-' + key.replace('/', '-');\n          if (det) w.innerHTML",
    "          const w = document.createElement(det && !seg ? 'details' : 'section');\n          w.className = 'part'; w.dataset.part = key; w.id = 'part-' + key.replace('/', '-');\n"
    "          if (seg) { if (!firstOf(key)) w.innerHTML = `<div class=\"sec-div\">${title}</div>`; if (grpOf(key) !== 0) w.hidden = true; }\n          else if (det) w.innerHTML")
rep("  v64Arrange();\n", "  v64Arrange();\n  try { v72Fold(); v72Rivals(); } catch (e) { console.error(e); }   // V72\n")
# showView: escolher o botão da parte pedida; só as partes à vista correm o que é pesado; não rolar nos separadores com botões
rep("    { const svNow = view.querySelector(`:scope > .subview[data-sub=\"${sub}\"]`); if (svNow) svNow.querySelectorAll(':scope > [data-part]').forEach(pe => { if (pe.tagName !== 'DETAILS' || pe.open) v64PartOpened(pe.dataset.part); }); }",
    "    if (openPart && openPart.seg) v72Pick(openPart, true);   // V72\n"
    "    { const svNow = view.querySelector(`:scope > .subview[data-sub=\"${sub}\"]`); if (svNow) svNow.querySelectorAll(':scope > [data-part]').forEach(pe => { if (!pe.hidden && (pe.tagName !== 'DETAILS' || pe.open)) v64PartOpened(pe.dataset.part); }); }")
rep("    if (openPart && openPart.i > 0) { const pe = v64PartEl(openPart.part); if (pe) setTimeout(() => pe.scrollIntoView({block: 'start'}), 60); }   // V64: rola até à parte",
    "    if (openPart && openPart.i > 0 && !openPart.seg) { const pe = v64PartEl(openPart.part); if (pe) setTimeout(() => pe.scrollIntoView({block: 'start'}), 60); }   // V64: rola até à parte\n"
    "    if (!openPart || !openPart.seg || openPart.i === 0) try { v72Crumb(name, sub); } catch (e) {}   // V72")
# Procurar e «Pôr no plano»: abrir o que estiver fechado à volta
rep("x.h && setTimeout(() => { const e = document.getElementById(x.h); if (e) e.scrollIntoView({block: 'start'}); }, 60))",
    "x.h && setTimeout(() => { const e = document.getElementById(x.h); if (e) { v72Reveal(e); e.scrollIntoView({block: 'start'}); } }, 60))")
rep("const f = document.querySelector('#plan-root .plan-add'); if (f) f.scrollIntoView({block: 'center'}); }",
    "const f = document.querySelector('#plan-root .plan-add'); if (f) { v72Reveal(f); f.scrollIntoView({block: 'center'}); } }")
# Resumo
rep('<section class="card sug-hero" id="sug-hero" aria-label="A sugestão da app para esta jornada" hidden></section>\n',
    '<nav class="ask-row" id="ask-row" aria-label="Perguntas rápidas"><button type="button" class="ask" data-goto="semana" data-goto-sub="onze">Quem ponho a jogar?</button><button type="button" class="ask" data-goto="mercado" data-goto-sub="pesquisa">Quem compro?</button>'
    '<button type="button" class="ask" data-goto="competicao" data-goto-sub="classificacao">Como vou na liga?</button><button type="button" class="ask" data-goto="competicao" data-goto-sub="duelo">Bruno vs Marco</button></nav>\n'
    '<section class="card sug-hero" id="sug-hero" aria-label="A sugestão da app para esta jornada" hidden></section>\n')
rep("    el.querySelectorAll('[data-goto2]').forEach(b => b.addEventListener('click', () => showView(b.dataset.goto2, b.dataset.gsub || undefined)));\n",
    "    el.querySelectorAll('[data-goto2]').forEach(b => b.addEventListener('click', () => showView(b.dataset.goto2, b.dataset.gsub || undefined)));\n"
    "    { const L = [...el.querySelectorAll('.al-list > li')];   // V72: os 3 mais importantes à vista\n"
    "      if (L.length > 3) { L.slice(3).forEach(li => li.classList.add('v72-hid')); const b = document.createElement('button'); b.type = 'button'; b.className = 'btn small v72-more'; b.textContent = `Ver todos os avisos (${L.length})`; b.addEventListener('click', () => { L.forEach(li => li.classList.remove('v72-hid')); b.remove(); }); el.querySelector('.al-list').after(b); } }\n")
rep("competicao: ['classificacao', 'duelo', 'liga']", "competicao: ['classificacao', 'confrontos', 'liga']")
# Procurar: o Laboratório responde também por «simulador» e «equipa simulada»
rep('{"v": "mercado", "s": "lab", "a": "Jogadores", "n": "Laboratório", "syn": ["laboratório", ',
    '{"v": "mercado", "s": "lab", "a": "Jogadores", "n": "Laboratório", "syn": ["simulador", "simulador de trocas", "equipa simulada", "simular trocas", "laboratório", ')
# tutorial
s = re.sub(r"      \{id: 'simulada', ix: 'mercado/simulada',.*?\},\n", '', s, count=1)
for sid, fold in (('jxj', 'v72-onze-pts'), ('estrat', 'v72-estrat'), ('auto', 'v72-plan'), ('manual', 'v72-plan'), ('dgw', 'v72-dgw'), ('dgwplan', 'v72-dgw')):
    m = re.search(r"      \{id: '" + sid + r"', ix: '[^']*',", s); assert m, sid
    s = s[:m.end()] + f" pre: () => v72Open('{fold}')," + s[m.end():]
s = re.sub(r"(\{id: 'todo', ix: 'semana/resumo', .*?)sel: '#todo'", lambda m: m.group(1) + "sel: '#sug-hero, #todo'", s, count=1)   # V72: o cartão que estiver à vista
m = re.search(r"\{id: 'ficha', ix: 'semana/resumo', (.*?)sel: '#todo \.player-name, #todo \[data-pid\], \.pcard'", s); assert m
s = s[:m.start()] + m.group(0).replace("sel: '#todo .player-name, #todo [data-pid], .pcard'", "sel: '#sug-hero [data-pid], #todo .player-name, #todo [data-pid], .pcard'") + s[m.end():]
m = re.search(r"      \{id: 'sughero65', ix: 'semana/resumo',", s); assert m
s = s[:m.start()] + ("      {id: 'simples72', ix: 'semana/resumo', since: 'V72', sel: '#ask-row', t: 'Mais simples', d: () => 'A app ficou mais arrumada: menos separadores, e dentro de cada um uma fila de botões que mostra uma coisa de cada vez. O que é comprido (tabelas jogador a jogador, opiniões dos sites, jornadas antigas) fica fechado, a um toque. Aqui em cima, quatro perguntas levam-te direto ao sítio certo.'},\n") + s[m.start():]
# Pesquisa: 20 jogadores de cada vez (eram 40)
s = s.replace("  const PL = {limit: 40, sel: []};", "  const PL = {limit: 20, sel: []};", 1).replace("'M'; PL.limit = 40; renderPlayers(); };", "'M'; PL.limit = 20; renderPlayers(); };", 1).replace("{ PL.limit += 40; renderPlayers(); }", "{ PL.limit += 20; renderPlayers(); }", 1)
rep("  var APP_VERSION = 'V71';", "  var APP_VERSION = 'V72';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V72 aplicado')

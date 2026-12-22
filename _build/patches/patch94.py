"""V94 (22 dez 2026): aspeto mais simples e mais visual, a partir das imagens «Agora / Ideia» aprovadas pelo Bruno («Faz tudo»).

1 camisolas com o desenho de cada clube  2 Resumo com a resposta numa frase, o onze em campo e três linhas
3 Jogos da jornada por dia e hora        4 Pesquisa com uma linha por jogador        5 Transferências sem repetições

Aplica-se ao index.html da V93; recusa correr duas vezes. No v94.css, «S » = modo claro e «D » = modo escuro.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
assert '/* ===== V94:' not in s, 'o patch94 já foi aplicado'
assert "var APP_VERSION = 'V93';" in s, 'aplicar primeiro o patch93'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:100], s.count(a))
    s = s.replace(a, b)


def corta(ini, fim, novo):
    """troca tudo desde `ini` (incluído) até `fim` (excluído)"""
    global s
    assert s.count(ini) == 1, (ini[:100], s.count(ini))
    i = s.index(ini); j = s.index(fim, i)
    s = s[:i] + novo + s[j:]


# ---------- 1. camisolas ----------
corta('  const TEAM_KIT = {\n', '  const SHORT_NAME = {', """  // [cor, 2.ª cor, desenho]: st = riscas ao alto, sl = mangas de outra cor, tr = lisa com gola e punhos (V94; desenhos simples, não são as camisolas oficiais)
  const TEAM_KIT = {
    1: ['#E3202B', '#FFFFFF', 'sl'], 2: ['#7A1238', '#97C6E8', 'sl'], 3: ['#D3202A', '#151515', 'st'], 4: ['#E0212B', '#FFFFFF', 'st'],
    5: ['#1262C6', '#FFFFFF', 'st'], 6: ['#1747B5', '#FFFFFF', 'tr'], 7: ['#69BEE8', '#FFFFFF', 'st'], 8: ['#1B4FA8', '#CF2434', 'st'],
    9: ['#1C4DB0', '#FFFFFF', 'tr'], 10: ['#FFFFFF', '#17181B', 'sl'], 11: ['#F2A02B', '#17181B', 'st'], 12: ['#2456C4', '#FFFFFF', 'sl'],
    13: ['#FFFFFF', '#2456A6', 'tr'], 14: ['#C1122B', '#F3E6C2', 'tr'], 15: ['#74B3E2', '#FFFFFF', 'tr'], 16: ['#D3202A', '#17181B', 'tr'],
    17: ['#17181B', '#FFFFFF', 'st'], 18: ['#DA1525', '#FFFFFF', 'tr'], 19: ['#FFFFFF', '#152050', 'sl'], 20: ['#E0212B', '#FFFFFF', 'st'],
  };
""")
corta('  function shirtSvg(team, cls) {\n', '  const epAt = ', """  function shirtSvg(team, cls) {
    const [fill, ink, k] = cls === 'gk' ? ['#2F2F2F', '#F2D24B', 'tr'] : (TEAM_KIT[team] || ['#999999', '#FFFFFF', 'tr']);
    const art = k === 'st' ? `<path d="M15.4 7.4h2.8V40h-2.8zM20.6 8.4h2.8V40h-2.8zM25.8 7.4h2.8V40h-2.8z" fill="${ink}"/>`
      : k === 'sl' ? `<path d="M14 5 4 11 8 20 12 18 13.4 9ZM30 5 40 11 36 20 32 18 30.6 9Z" fill="${ink}"/>`
      : `<path d="M4 11 8 20 9.8 19.1 5.8 10ZM40 11 36 20 34.2 19.1 38.2 10Z" fill="${ink}"/>`;
    return `<svg viewBox="0 0 44 44" aria-hidden="true"><path d="M14 5 L4 11 L8 20 L12 18 V40 H32 V18 L36 20 L40 11 L30 5 Q22 11 14 5 Z" fill="${fill}"/>${art}<path d="M14.8 6 Q22 11.6 29.2 6" fill="none" stroke="${ink}" stroke-width="1.8"/><path d="M14 5 L4 11 L8 20 L12 18 V40 H32 V18 L36 20 L40 11 L30 5 Q22 11 14 5 Z" fill="none" style="stroke:var(--kit-o,rgba(20,16,28,.3))" stroke-width="1" stroke-linejoin="round"/></svg>`;
  }
""")

# ---------- 2. Resumo ----------
m = re.search(r'<nav class="ask-row" id="ask-row".*?</nav>\n', s, re.S); assert m
ASK = m.group(0); s = s[:m.start()] + s[m.end():]
rep('<section class="card fav-card" id="fav-card"></section>\n<div class="live-banner" id="live-banner" role="status" hidden></div>\n<div class="auto-line" id="auto-line" hidden></div>\n',
    '<button type="button" class="card v94-h2h" id="v94-h2h" data-v74go="competicao/h2h" hidden></button>\n' + ASK + '<section class="card fav-card" id="fav-card"></section>\n')
rep('      <details class="more-week"><summary>', '<div class="live-banner" id="live-banner" role="status" style="margin-top:16px" hidden></div>\n<div class="auto-line" id="auto-line" hidden></div>\n      <details class="more-week"><summary>')
rep("const lb = document.getElementById('live-banner'); if (!lb) return; lb.insertAdjacentHTML('beforebegin', '<div class=\"nuvem-faixa\"", "const lb = document.getElementById('ask-row'); if (!lb) return; lb.insertAdjacentHTML('beforebegin', '<div class=\"nuvem-faixa\"")
rep("    if (v74Passed()) { v74HeroLive(el, m); return; }\n", "    if (v74Passed()) { v74HeroLive(el, m); return; }\n    if (el.classList.contains('v94')) return;   // V94: o cartão novo já tem isto\n")
rep("const el = document.getElementById('sug-hero'); if (!el || el.hidden || v74Passed()) return;\n    const o = el.querySelector('.v77-price')", "const el = document.getElementById('sug-hero'); if (!el || el.hidden || v74Passed() || el.classList.contains('v94')) return;\n    const o = el.querySelector('.v77-price')")
rep("    try { v74Hero(); } catch (e) { console.error(e); }\n    try { v74Gaps(); }", "    try { if (local && typeof V94_READY !== 'undefined' && V94_READY) renderSugHero(); else v74Hero(); } catch (e) { console.error(e); }\n    try { v74Gaps(); }")
rep("<span class=\"c\">${(p.own || 0).toFixed(1)}% na FPL</span></div>", "<span class=\"c\">${(p.own || 0).toFixed(1)}% na FPL · ${p.lown || 0}% na liga</span></div>")

# ---------- 3. Jogos ----------
corta('''        <section class="card">
          <div class="table-scroll">
            <table class="gw2">
''', '<div class="sec-div">O teu plantel</div>', '        <div id="gw2-body"></div>\n      \n')
corta('  function renderFixtures(containerId, fixtures) {\n', "  renderFixtures('gw2-body', FIXTURES_GW2);\n", '')
rep("  renderFixtures('gw2-body', FIXTURES_GW2);\n", '')
rep("  renderFdrLegend('fdr-legend-1');\n", '')

# ---------- 4. Pesquisa ----------
i = s.index('          <div class="filters" id="pl-filters">\n'); j = s.index('          </div>\n', i)
F = s[i:j]
q = re.search(r'            <label class="f-q">.*?</label>\n', F, re.S); F = F.replace(q.group(0), '')
F = F.replace('<label><span>Posição</span><select id="pl-pos">', '<label hidden><span>Posição</span><select id="pl-pos">')
note = re.search(r'          <div class="note" style="margin:-4px 0 10px">(Preço com pressão.*?)</div>\n', s); assert note
a = s.rindex('        <section class="card">\n', 0, i); b = s.index('          <div id="pl-body"></div>\n', j)
s = s[:a] + '''        <section class="v94-sb">
          <input type="search" id="pl-q" placeholder="Procurar jogador ou clube" aria-label="Procurar jogador ou clube" autocomplete="off">
          <div class="v94-pos" id="v94-pos" role="group" aria-label="Posição"><button type="button" data-pos="" aria-pressed="true">Todos</button><button type="button" data-pos="gk" aria-pressed="false" aria-label="Guarda-redes">GR</button><button type="button" data-pos="def" aria-pressed="false" aria-label="Defesas">DEF</button><button type="button" data-pos="mid" aria-pressed="false" aria-label="Médios">MED</button><button type="button" data-pos="fwd" aria-pressed="false" aria-label="Avançados">AVA</button><button type="button" class="v94-fil" id="v94-fil" aria-expanded="false" aria-controls="v94-fp">Filtros</button></div>
          <div class="card v94-fp" id="v94-fp" hidden>
''' + F + '          </div>\n          <div class="note">' + note.group(1).replace('Preço com pressão de preço', 'O que quer dizer: pressão de preço').replace('próximos 5 jogos pela dificuldade', 'dificuldade dos jogos').replace('posse efetiva na liga', 'posse efetiva') + '''</div>
          </div>
        </section>
        <section class="card">
          <div class="v94-lh"><h2 id="pl-count">Jogadores</h2><button type="button" class="btn small" id="v94-cmp" aria-pressed="false">Comparar vários</button></div>
          <span class="v94-lk" id="v94-key"></span>
''' + s[b:]
corta("  function renderPlayers() {\n", "  (function plInit() {", "  function renderPlayers() {}   // V94: desenhada mais abaixo (uma linha por jogador)\n")
rep("    try { v89PlCompact(); } catch (e) { console.error(e); }\n", '')
rep("else { const f = document.getElementById('pl-filters'); if (f) f.insertAdjacentHTML('afterend',", "else { const f = document.getElementById('v94-pos'); if (f) f.insertAdjacentHTML('afterend',")

# ---------- 5. Transferências ----------
corta('''          <div class="grid-2">
            <section class="card feature">
              <h2>Mudanças recomendadas</h2>
''', '        <div class="mgr-view" data-mgr="marco">\n', '''          <section class="card">
            <h2>Contexto</h2>
            <div class="card-sub">Ponto de situação do plantel</div>
            <p class="prose" id="gw2-suggestion"></p>
          </section>
        </div>
''')
rep('<h2>Onze e banco do Marco</h2>', '<h2>Contexto</h2>')
rep("    document.getElementById('subs-body').innerHTML = rows;\n", "    const sb = document.getElementById('subs-body'); if (sb) sb.innerHTML = rows;\n")
m = re.search(r"^        set\('transfer-advice', .*\n", s, re.M); assert m
s = s[:m.start()] + s[m.end():]
m = re.search(r'\n      <p class="note" style="margin:6px 0 0">Pontos esperados face a não mexer, com o melhor plano.*?</p>`;', s, re.S); assert m
s = s[:m.start()] + '`;' + s[m.end():]
rep("«Usar ou guardar? Comparar», no cartão da jornada", "«Usar ou guardar?», nas Transferências", s.count("«Usar ou guardar? Comparar», no cartão da jornada"))

# ---------- CSS e JS ----------
CSS = []
for l in (HERE / 'v94.css').read_text(encoding='utf-8').split('\n'):
    if l.startswith('S ') or l.startswith('D '):
        me, ot = ('light', 'dark') if l[0] == 'S' else ('dark', 'light')
        CSS.append(re.sub(r'(^|\} )[SD] ', lambda k: f'{k.group(1)}:root[data-theme="{me}"] ', l))
        CSS.append('@media (prefers-color-scheme: ' + me + ') { ' + re.sub(r'(^|\} )[SD] ', lambda k: f'{k.group(1)}:root:not([data-theme="{ot}"]) ', l) + ' }')
    else: CSS.append(l)
rep('</style>', '\n'.join(CSS) + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v94.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); } catch (e) { console.error(e); }   // V86\n",
    "    try { if (typeof V94_READY !== 'undefined' && V94_READY) v94Refresh(); } catch (e) { console.error(e); }   // V94\n    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); } catch (e) { console.error(e); }   // V86\n")

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'plano93', ", s); assert m
s = s[:m.start()] + ("      {id: 'visual94', ix: 'semana/resumo', since: 'V94', sel: '#sug-hero', t: 'Um aspeto novo', d: () => 'O Resumo começa com a resposta numa frase, o teu onze em campo e três linhas: a troca, o capitão e a chip. As camisolas têm agora o desenho de cada clube, os Jogos estão por dia e hora com os teus jogadores, e a Pesquisa tem uma linha por jogador.'},\n") + s[m.start():]
rep("(troca, capitão, chip) numa barra.", "(troca, capitão, chip): ✓ é feito, o círculo é por fazer.")
rep("as trocas (quem sai, quem entra e os pontos esperados de cada um), o capitão, a chip e quanto se ganha. Quando há uma alternativa razoável, aparece por baixo com os mesmos números. Também está no topo das Transferências.", "a troca, o capitão e a chip, com o onze em campo. As opções lado a lado estão no topo das Transferências.")
rep("{id: 'guardar66', ix: 'semana/resumo', since: 'V66', opt: true, sel: '#sug-hero .sh-ft',", "{id: 'guardar66', ix: 'semana/transferencias', since: 'V66', opt: true, sel: '#sug-hero-t .sh-ft',")
rep("O botão «Usar ou guardar? Comparar» faz as contas na hora: guardar todas,", "Esta tabela compara as opções: guardar todas,")
rep("sel: '#transfer-advice, #marco-subs-note, #subs-body', t: 'Transferência sugerida', d: () => 'A troca sugerida para esta jornada e porquê, com o que dizem os sites e a leitura própria.'", "sel: '#sug-hero-t', t: 'Transferência sugerida', d: () => 'A troca sugerida para esta jornada, ou guardar, com as opções lado a lado. Mais abaixo, a explicação completa, o que dizem os sites e a leitura própria.'")
rep("t: 'Jogos da jornada', d: () => `Os 10 jogos da J${GW_META.next}, com a dificuldade e as odds.`", "t: 'Jogos da jornada', d: () => `Os 10 jogos da J${GW_META.next} por dia e hora, com a dificuldade e os teus jogadores. Toca num jogo para ver os golos esperados e as odds.`")
rep("ix: 'mercado/pesquisa', since: 'V30', sel: '#pl-filters', t: 'Pesquisa', d: () => 'Filtra por posição, clube, preço e disponibilidade; ordena por pontos esperados, forma ou posse.'", "ix: 'mercado/pesquisa', since: 'V30', sel: '.v94-sb', t: 'Pesquisa', d: () => 'Escreve um nome ou clube, ou escolhe a posição. Em «Filtros» estão o clube, o preço, a ordem e os disponíveis.'")
rep("sel: '#pl-body .pc-acts', t: 'Ligações entre ferramentas', d: () => 'Os botões pequenos nos cartões levam-te à ferramenta seguinte: \"Comparar\" junta o jogador ao comparador; \"Pôr no plano\" abre o planeador com ele.'", "sel: '#pl-body .v94-r', t: 'Ligações entre ferramentas', d: () => 'Toca num jogador para abrir a folha dele: \"Comparar\" junta-o ao comparador; \"Pôr no plano\" abre o planeador com ele. «Comparar vários» deixa marcar até 4 de uma vez.'")
rep("  var APP_VERSION = 'V93';", "  var APP_VERSION = 'V94';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V94 aplicado')

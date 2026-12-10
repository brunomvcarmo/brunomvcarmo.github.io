"""V71 (10 dez 2026): ver as diferenças.
1+3. A minha época › Decisões: «E se não tivesses feito as trocas?» (quem entrou vs quem saiu, na jornada e desde então)
     e o capitão contra o melhor do onze; linha no Resumo (#dec-line) com a última jornada.
2.   «E se tivesses seguido sempre a app?»: equipa fantasma do Laboratório no modo conselho (lab/advice.json) vs real.
4.   Rivais › Duelo: os dois campos frente a frente (comuns esbatidos; ao vivo durante a jornada).
5.   Esta semana › Transferências: antes e depois da troca, com um deslizador.
6.   Jogos › Calendário: o calendário dos teus 15 em mapa de calor (pontos esperados).
Dados: DECISOES no bloco de dados (gen25.py, do rivals.json). Código em v71.js + v71.css.
Uso (a partir da raiz, depois do patch70.py): python3 _build/patches/patch71.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v71.css').read_text(encoding='utf-8') + '</style>')
rep('      <div class="subview" data-sub="jornada" hidden>\n',
    '      <div class="subview" data-sub="decisoes" hidden>\n        <div class="stack" id="dec-root"></div>\n      </div>\n'
    '      <div class="subview" data-sub="jornada" hidden>\n')
rep('      <div class="subview" data-sub="registo" hidden>\n',
    '      <div class="subview" data-sub="antesdepois" hidden>\n        <section class="card ad-card" id="ad-root"></section>\n      </div>\n'
    '      <div class="subview" data-sub="registo" hidden>\n')
rep('      <div class="subview" data-sub="europa" hidden>\n',
    '      <div class="subview" data-sub="plantelcal" hidden>\n        <section class="card" id="cal15-root"></section>\n      </div>\n'
    '      <div class="subview" data-sub="europa" hidden>\n')
rep('<section class="card duel-card" id="duelo-resumo" hidden></section>\n',
    '<section class="card duel-card" id="duelo-resumo" hidden></section>\n<div class="auto-line dec-line" id="dec-line" hidden></div>\n')
rep("    epoca: [['evolucao', 'Evolução', [['epoca/evolucao', 'Evolução e ranking']]],\n",
    "    epoca: [['evolucao', 'Evolução', [['epoca/evolucao', 'Evolução e ranking']]],\n      ['decisoes', 'Decisões', [['epoca/decisoes', 'As tuas decisões']]],\n")
rep("['transferencias', 'Transferências', [['semana/transferencias', 'Transferências'], ['semana/registo', 'Registar o que fiz']]],",
    "['transferencias', 'Transferências', [['semana/transferencias', 'Transferências'], ['semana/antesdepois', 'Antes e depois da troca'], ['semana/registo', 'Registar o que fiz']]],")
rep("['calendario', 'Calendário', [['avancado/equipas', 'Calendário e equipas'],",
    "['calendario', 'Calendário', [['jogos/plantelcal', 'O teu plantel'], ['avancado/equipas', 'Calendário e equipas'],")
rep('{"v": "competicao", "s": "duelo", "a": "Rivais", "n": "Duelo"',
    '{"v": "epoca", "s": "decisoes", "a": "A minha época", "n": "Decisões", "syn": ["decisões", "decisoes", "as minhas decisões", "e se não tivesse feito a troca", "trocas que fiz", "valeu a pena", "capitão perdido", "melhor capitão", "seguir a app", "e se seguisse a app", "conselho da app"]}, '
    '{"v": "semana", "s": "antesdepois", "a": "Esta semana", "n": "Antes e depois da troca", "syn": ["antes e depois", "antes depois", "deslizador", "ver a troca", "comparar troca", "como fica a equipa"]}, '
    '{"v": "jogos", "s": "plantelcal", "a": "Jogos", "n": "Calendário do plantel", "syn": ["calendário do plantel", "mapa de calor", "calendário dos meus jogadores", "jogos dos meus jogadores", "fixtures do plantel"]}, '
    '{"v": "competicao", "s": "duelo", "a": "Rivais", "n": "Duelo"')
# o Duelo ganha os dois campos; o duelRefresh também refaz o V71
rep("    let h = `<section class=\"card duel-card\">${duelCardHtml(true)}</section>`;\n",
    "    let h = `<section class=\"card duel-card\">${duelCardHtml(true)}</section>`;\n    try { h += duelPitches(g, P); } catch (e) { console.error(e); }   // V71\n")
rep("    try { lazyRender('competicao/duelo', renderDuelo); } catch (e) { console.error(e); }\n  }\n",
    "    try { lazyRender('competicao/duelo', renderDuelo); } catch (e) { console.error(e); }\n"
    "    try { if (typeof V71_READY !== 'undefined' && V71_READY) v71Refresh(); } catch (e) { console.error(e); }   // V71\n  }\n")
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v71.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
# tutorial e versão
rep("      {id: 'duelo70', ix: 'competicao/duelo',",
    "      {id: 'campos71', ix: 'competicao/duelo', since: 'V71', sel: '#duel-pitches', t: 'Frente a frente', d: () => 'Os dois campos lado a lado: esbatidos os jogadores que os dois têm (anulam-se) e a cores os que decidem o duelo. Durante a jornada, os números passam a ser os pontos ao vivo.'},\n"
    "      {id: 'duelo70', ix: 'competicao/duelo',")
rep("      {id: 'manual', ix: 'semana/transferencias',",
    "      {id: 'antesdepois71', ix: 'semana/antesdepois', since: 'V71', sel: '#ad-root', t: 'Antes e depois da troca', d: () => 'Escolhe quem sai e quem entra e desliza: o campo passa do teu onze de agora para o onze com a troca, com os pontos esperados, o banco e o capitão a mudar. Começa na troca sugerida (ou na que mais rende). Não mexe na tua equipa.'},\n"
    "      {id: 'manual', ix: 'semana/transferencias',")
rep("      {id: 'europa', ix: 'jogos/europa',",
    "      {id: 'cal71', ix: 'jogos/plantelcal', since: 'V71', sel: '#cal15-root', t: 'O calendário do teu plantel', d: () => 'Os teus 15 nas próximas 5 jornadas num mapa de calor: verde quando se espera muito, vermelho quando se espera pouco. De relance vês quem vender e quando.'},\n"
    "      {id: 'europa', ix: 'jogos/europa',")
rep("      {id: 'evol', ix: 'epoca/evolucao',",
    "      {id: 'decisoes71', ix: 'epoca/decisoes', since: 'V71', sel: '#dec-trocas', t: 'As tuas decisões', d: () => 'Valeram a pena as tuas trocas? Para cada uma, os pontos de quem entrou menos os de quem saiu, na jornada e desde então (já com os −4). E o capitão: o que escolheste contra o melhor do teu onze.'},\n"
    "      {id: 'seguir71', ix: 'epoca/decisoes', since: 'V71', sel: '#dec-app', t: 'E se tivesses seguido a app?', d: () => 'Uma equipa fantasma que fez sempre o que a app aconselhava antes de cada deadline (troca, onze e capitão), contra os teus pontos reais, num gráfico jornada a jornada.'},\n"
    "      {id: 'evol', ix: 'epoca/evolucao',")
rep("  var APP_VERSION = 'V70';", "  var APP_VERSION = 'V71';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V71 aplicado')

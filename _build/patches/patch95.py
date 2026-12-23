"""V95 (23 dez 2026): Jogadores › Pesquisa › Top 300 (posse nas equipas dos 300 melhores do mundo). Aplica-se à V94; recusa correr duas vezes."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
assert '/* ===== V95:' not in s, 'o patch95 já foi aplicado'


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:100], s.count(a))
    s = s.replace(a, b)


rep('      <div class="subview" data-sub="eptab" hidden>\n', '      <div class="subview" data-sub="top300" hidden>\n        <div id="t300-root"></div>\n      </div>\n      <div class="subview" data-sub="eptab" hidden>\n')
rep("['mercado/eptab', 'Pontos esperados por jornada'],", "['mercado/eptab', 'Pontos esperados por jornada'], ['mercado/top300', 'Top 300'],")
rep("['Pontos esperados', ['mercado/eptab']],", "['Pontos esperados', ['mercado/eptab']], ['Top 300', ['mercado/top300']],")
rep('{"v": "mercado", "s": "eptab",', '{"v": "mercado", "s": "top300", "a": "Jogadores", "n": "Top 300", "syn": ["top 300", "ownership", "posse", "melhores do mundo", "melhores treinadores", "template", "elite", "mais usados"]}, {"v": "mercado", "s": "eptab",')
rep('</style>', (HERE / 'v95.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v95.js').read_text(encoding='utf-8') + NAV)
A = "    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); }"
rep(A, "    try { if (typeof V95_READY !== 'undefined' && V95_READY) v95Refresh(); } catch (e) { console.error(e); }   // V95\n" + A)
m = re.search(r"      \{id: 'visual94', ", s)
s = s[:m.start()] + "      {id: 'top300', ix: 'mercado/top300', since: 'V95', sel: '#t300-root', t: 'Os 300 melhores do mundo', d: () => 'Que percentagem dos 300 primeiros da classificação mundial tem cada jogador, quem escolhem para capitão e quem andam a comprar e a vender. O campo mostra o onze mais usado; com contorno amarelo, os que não tens.'},\n" + s[m.start():]
rep("  var APP_VERSION = 'V94';", "  var APP_VERSION = 'V95';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V95 aplicado')

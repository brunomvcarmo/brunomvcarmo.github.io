"""V78 (11 dez 2026): Rivais › Classificação — tocar num gestor abre uma folha com a equipa que usou na última
jornada (campo com os pontos, capitão, chip, trocas) e a previsão da próxima (equipa prevista com pontos esperados,
trocas e capitão prováveis com %, chips por usar, perfil). Código: v78.js + v78.css.
Uso (a partir da raiz, depois do patch77.py): python3 _build/patches/patch78.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v78.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v78.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V77_READY !== 'undefined' && V77_READY) v77Refresh(); } catch (e) { console.error(e); }   // V77\n",
    "    try { if (typeof V77_READY !== 'undefined' && V77_READY) v77Refresh(); } catch (e) { console.error(e); }   // V77\n"
    "    try { if (typeof V78_READY !== 'undefined' && V78_READY) v78Refresh(); } catch (e) { console.error(e); }   // V78\n")
m = re.search(r"      \{id: 'joga77', ix: 'semana/onze',", s); assert m
s = s[:m.start()] + ("      {id: 'gestor78', ix: 'competicao/classificacao', since: 'V78', sel: '#liga-standings-body', t: 'A equipa de cada gestor', d: () => 'Toca num gestor da classificação («Ver equipa ›»): vês a equipa que usou na última jornada, com os pontos de cada jogador, o capitão, a chip e as trocas — e, no outro separador, o que a app prevê que faça na próxima: a equipa provável, as trocas e o capitão mais prováveis (com %), as chips que lhe faltam e como costuma jogar. São previsões, não certezas.'},\n") + s[m.start():]
m = re.search(r'\{"v": "competicao", "s": "classificacao", "a": "[^"]*", "n": "[^"]*", "syn": \[', s)
if m: s = s[:m.end()] + '"equipa dos rivais", "equipa do rival", "previsão dos rivais", "o que vai fazer", ' + s[m.end():]
rep("  var APP_VERSION = 'V77';", "  var APP_VERSION = 'V78';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V78 aplicado')

"""V86 (16 dez 2026): 9 microinterações (ver v86.js). Uso (a partir da raiz, depois do patch85.py): python3 _build/patches/patch86.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v86.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v86.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
L = "    try { if (typeof V85_READY !== 'undefined' && V85_READY) v85Refresh(); } catch (e) { console.error(e); }   // V85\n"
rep(L, L + "    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); } catch (e) { console.error(e); }   // V86\n")
m = re.search(r"      \{id: 'campo85', ", s); assert m
s = s[:m.start()] + ("      {id: 'toque86', ix: 'semana/resumo', since: 'V86', sel: '#srch-q, #srch-btn', t: 'Mais fácil de tocar', d: () => 'Os botões respondem ao toque e os separadores deslizam. O que apaga ou muda coisas (apagar uma experiência, limpar o plano, repor o onze, «Já ativei o chip») pede para manteres o botão carregado cerca de 1 segundo, para não acontecer sem querer. Os botões «Calcular» mostram o progresso e um ✓ no fim. No computador, a pesquisa é uma lupa que se abre quando lhe tocas (ou com a tecla /).'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V86';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V86 aplicado (antes: V' + v.group(1) + ')')

"""V81 (12 dez 2026): depois do deadline a app passa toda para a jornada escolhida (folha do gestor com
«J<n> · escolheu» e «J<n-1> · jogou», títulos dos capitães e do adversário H2H, nota do capitão no H2H).
Código: v81.js + v81.css. Uso (a partir da raiz, depois do patch80.py): python3 _build/patches/patch81.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v81.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v81.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
L80 = "    try { if (typeof V80_READY !== 'undefined' && V80_READY) v80Refresh(); } catch (e) { console.error(e); }   // V80\n"
rep(L80, L80 + "    try { if (typeof V81_READY !== 'undefined' && V81_READY) v81Refresh(); } catch (e) { console.error(e); }   // V81\n")
rep("(o da J${GW_META.last} pesa mais)", "${v52After() ? `(o deadline já passou: o capitão dele é o real da J${GW_META.next})` : `(o da J${GW_META.last} pesa mais)`}")
m = re.search(r"      \{id: 'jesp80', ", s); assert m
s = s[:m.start()] + ("      {id: 'escolheu81', ix: 'competicao/classificacao', since: 'V81', sel: '#liga-standings-body', t: 'Depois do deadline', d: () => 'Assim que passa o deadline, a app mostra o que cada gestor escolheu mesmo: toca num gestor e vês a equipa dele para esta jornada (onze, capitão, chip e trocas, com os pontos esperados ou ao vivo) e, no outro separador, a jornada anterior. Os capitães da liga e o teu adversário H2H também passam para as escolhas reais.'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V80';", "  var APP_VERSION = 'V81';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V81 aplicado')

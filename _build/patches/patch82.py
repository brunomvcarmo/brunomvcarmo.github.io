"""V82 (12 dez 2026): Duelo na jornada a decorrer com os onzes reais; plano de chips depois do deadline.
Código: v82.js. Uso (a partir da raiz, depois do patch81.py): python3 _build/patches/patch82.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v82.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
L81 = "    try { if (typeof V81_READY !== 'undefined' && V81_READY) v81Refresh(); } catch (e) { console.error(e); }   // V81\n"
rep(L81, L81 + "    try { if (typeof V82_READY !== 'undefined' && V82_READY) v82Refresh(); } catch (e) { console.error(e); }   // V82\n")
rep("${liveRow ? 'Pontos ao vivo (menos hits)' : 'Pontos esperados com os plantéis de agora; muda se alguém fizer trocas'}",
    "${liveRow ? 'Pontos ao vivo (menos hits)' : duelReal(g) ? `Onzes e capitães reais da J${g} (o deadline já passou) · pontos esperados` : 'Pontos esperados com os plantéis de agora; muda se alguém fizer trocas'}")
rep("(3 000 simulações, plantéis de agora)</p>", "(3 000 simulações, ${duelReal(g) ? 'onzes reais' : 'plantéis de agora'})</p>")
rep("  var APP_VERSION = 'V81';", "  var APP_VERSION = 'V82';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V82 aplicado')

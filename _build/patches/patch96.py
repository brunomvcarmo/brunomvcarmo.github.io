"""V96 (23 dez 2026): folha de cada gestor com os três valores do plantel (comprou por · custa hoje · vende por). Aplica-se à V95."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
assert '/* ===== V96:' not in s, 'o patch96 já foi aplicado'


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:100], s.count(a))
    s = s.replace(a, b)


rep('</style>', (HERE / 'v96.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v96.js').read_text(encoding='utf-8') + NAV)
A = "    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); }"
rep(A, "    try { if (typeof V96_READY !== 'undefined' && V96_READY) v96Refresh(); } catch (e) { console.error(e); }   // V96\n" + A)
i = s.index('<span class="note">Para ti e para o Marco o orçamento real é exato'); j = s.index('</span>', i)
s = s[:i] + '<span class="note">${rows.every(r => r.bud && r.bud.exact) ? \'O orçamento real é exato para os 20: usa o preço a que cada um comprou cada jogador (dados oficiais da FPL).\' : \'Para ti e para o Marco o orçamento real é exato. Onde aparece ≈ é uma estimativa: faltam os preços de compra.\'} Na Classificação, toca num gestor para ver por quanto comprou, quanto custa hoje e por quanto vende cada jogador.' + s[j:]
m = re.search(r"      \{id: 'top300', ", s)
s = s[:m.start()] + "      {id: 'valores96', ix: 'competicao/classificacao', since: 'V96', sel: '#liga-standings-body', t: 'Quanto vale cada plantel', d: () => 'Toca num gestor: por cima da equipa vês por quanto a comprou, quanto custa hoje e por quanto a vende. Os três já com o banco. Em «Ver a conta, jogador a jogador» estão os preços de cada um e a soma.'},\n" + s[m.start():]
rep("  var APP_VERSION = 'V95';", "  var APP_VERSION = 'V96';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V96 aplicado')

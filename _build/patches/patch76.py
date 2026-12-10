"""V76 (10 dez 2026): «Ver o confronto» (placar do H2H na Classificação) abre Rivais › Confrontos › Adversário H2H com
o cartão «Frente a frente»: o teu campo ao lado do de outro gestor (esbatidos os que os dois têm), placar e % de ganhar,
e uma lista para escolher qualquer gestor da liga (começa no adversário H2H). Código: v76.js + v76.css.
Uso (a partir da raiz, depois do patch75.py): python3 _build/patches/patch76.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v76.css').read_text(encoding='utf-8') + '  :root[data-theme="dark"] #v76-cf { --duel-b: #A98BE0; --duel-m: #3CC2B9; }\n'
    '  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) #v76-cf { --duel-b: #A98BE0; --duel-m: #3CC2B9; } }\n</style>')
rep('      <div class="subview" data-sub="h2h" hidden>\n', '      <div class="subview" data-sub="h2h" hidden>\n        <section class="card v76-card" id="v76-cf" hidden></section>\n')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v76.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V74_READY !== 'undefined' && V74_READY) v74Refresh(); } catch (e) { console.error(e); }   // V74\n",
    "    try { if (typeof V74_READY !== 'undefined' && V74_READY) v74Refresh(); } catch (e) { console.error(e); }   // V74\n"
    "    try { if (typeof V76_READY !== 'undefined' && V76_READY) v76Refresh(); } catch (e) { console.error(e); }   // V76\n")
m = re.search(r"      \{id: 'escuro75', ix: 'semana/resumo',", s); assert m
s = s[:m.start()] + ("      {id: 'frente76', ix: 'competicao/h2h', since: 'V76', sel: '#v76-cf', t: 'Frente a frente com qualquer gestor', d: () => 'O teu campo ao lado do de outro gestor, com o placar e a probabilidade de ganhar. Os jogadores que os dois têm ficam esbatidos (anulam-se). Na lista «Comparar com» escolhes qualquer gestor da liga; começa no teu adversário H2H da jornada.'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V75';", "  var APP_VERSION = 'V76';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V76 aplicado')

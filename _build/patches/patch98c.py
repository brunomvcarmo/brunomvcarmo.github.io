"""28 dez 2026: com Free Hit/Wildcard sugerido ao Bruno, o 1.º desenho do cartão (V65) pede o v88Gain antes de o v74PX existir (erro na consola)."""
from pathlib import Path
H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')
for a, b in (('r0 = v74PX(S.team, 0);', 'r0 = (v74PX || pickXi)(S.team, 0);'), ('X0 = v74PX(L.S.sq, 0);', 'X0 = (v74PX || pickXi)(L.S.sq, 0);')):
    assert s.count(a) == 1, a; s = s.replace(a, b)
H.write_text(s, encoding='utf-8', newline='\n')

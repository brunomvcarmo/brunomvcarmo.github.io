"""24 dez 2026: a correção dos pontos esperados (a + b × previsto) dava ≈0.9 pts a quem tem 0 (lesionado, castigado, sem jogo). Quem não joga fica a 0."""
from pathlib import Path
H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')
a = 'p.epRaw.map(v => Math.max(0, +(f.a + f.b * v).toFixed(2)))'
assert s.count(a) == 1, 'já aplicado?'
H.write_text(s.replace(a, 'p.epRaw.map(v => v > 0 ? Math.max(0, +(f.a + f.b * v).toFixed(2)) : 0)'), encoding='utf-8', newline='\n')

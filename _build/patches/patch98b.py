"""28 dez 2026: a correção por posição ligava-se com 60 casos e era ruído (médios com 100 casos: declive entre -1.0 e 0.6; em validação cruzada não acerta
mais do que uma só reta: erro 13.549 contra 13.551). Cortava o Bruno Fernandes de 6.9 para 4.8. Só passa a contar com 300 casos por posição."""
from pathlib import Path
H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8'); a = 'if (r.length >= 60) CALIB.fit[c] = fitLine(r); });'
assert s.count(a) == 1, 'já aplicado?'
H.write_text(s.replace(a, 'if (r.length >= 300) CALIB.fit[c] = fitLine(r); });   // 28 dez 2026: com 60-100 casos por posição era ruído (patch98b.py)'), encoding='utf-8', newline='\n')

"""V83 (12 dez 2026): os cartões mais importantes (cartão da jornada, placar do H2H, Jornada esperada, Pontos
esperados) e o topo do telemóvel passam de roxo carregado a claro (faixa roxa à esquerda + degradê branco → lilás).
Só no modo claro; o escuro fica como estava. Uso (depois do patch82.py): python3 _build/patches/patch83.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
src = (HERE / 'v83.css').read_text(encoding='utf-8')


def scoped(prefix):
    out = []
    for line in src.split('\n'):
        out.append(line.replace('S body.', prefix + ' body.').replace('S {', prefix + ' {').replace('S .', prefix + ' .'))
    return '\n'.join(out)


css = ('  /* ===== V83: cartões importantes em claro ===== */\n' + scoped(':root[data-theme="light"]')
       + '\n@media (prefers-color-scheme: light) {\n' + scoped(':root:not([data-theme="dark"])') + '\n}\n')
assert s.count('</style>') == 1
s = s.replace('</style>', css + '</style>')
a = "  var APP_VERSION = 'V82';"
assert s.count(a) == 1
s = s.replace(a, "  var APP_VERSION = 'V83';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V83 aplicado')

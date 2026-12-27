"""V99 (27 dez 2026): a cena no topo do Resumo, no telemóvel: estádio a toda a largura com a luz da hora em Lisboa, um número em grande
(o que falta para o deadline ou, depois dele, os pontos ao vivo) e o cartão da jornada em vidro. Imagens em icons/cenas/."""
from pathlib import Path
A = Path(__file__).resolve().parent
H = A.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
assert 'function v99Cena' not in s, 'o patch99 já foi aplicado'
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:90], s.count(a)); s = s.replace(a, b)
rep('<section class="card sug-hero" id="sug-hero"', '<div class="v99-cena" id="v99-cena"></div>\n<section class="card sug-hero" id="sug-hero"')
rep('</style>\n</head>\n<body>', (A / 'v99.css').read_text(encoding='utf-8') + '</style>\n</head>\n<body>')
rep('  // ---------- Jogos da jornada: por dia e hora ----------\n', (A / 'v99.js').read_text(encoding='utf-8') + '  // ---------- Jogos da jornada: por dia e hora ----------\n')
H.write_text(s, encoding='utf-8', newline='\n'); print('V99 aplicado')

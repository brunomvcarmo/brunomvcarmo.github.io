"""V92 (21 dez 2026): unslop (heydamir/unslop, CC BY 4.0) — polimento pedido pelo Bruno.

1 títulos pequenos sem MAIÚSCULAS espaçadas (escrita normal, 12 px)
2 letra no máximo 600 (700/800/900 → 600, no CSS e nos estilos escritos no código)
3 menos tamanhos de letra grandes (26→24, 30→28, 34→32, 38→36; 11.5/12.5 → 12)
4 cantos: botões 10 px, etiquetas 6 px (v92.css)
5 roxo só no que importa: «Quem vigiar» e «1 importante» sem fundo roxo/vermelho cheio (v92.css)
6 deadline encerrado em cinzento (v92.css)
7 telemóvel: separadores numa linha que desliza, com o ativo à vista (v92.css + v92.js)
8 sem a pulsação do jogador escolhido para mudar no Onze (v92.css)

Aplica-se ao index.html da V91; recusa correr duas vezes.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
assert '/* ===== V92: unslop' not in s, 'o patch92 já foi aplicado'
assert "var APP_VERSION = 'V91';" in s, 'aplicar primeiro o patch91'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)


# ---------- 1-3: regras do CSS (só dentro dos <style>) ----------
BIG = {'26px': '24px', '30px': '28px', '34px': '32px', '38px': '36px'}
stats = {'maiusculas': 0, 'pesos': 0, 'tamanhos': 0}


def fix_rule(m):
    sel, body = m.group(1), m.group(2)
    if 'uppercase' in body:
        stats['maiusculas'] += 1
        body = re.sub(r'\s*text-transform:\s*uppercase\s*;?', '', body)
        body = re.sub(r'letter-spacing:\s*[0-9.]+(em|px)', 'letter-spacing: 0', body)
        body = re.sub(r'font-size:\s*11px', 'font-size: 12px', body)
    body, k = re.subn(r'font-weight:\s*(700|800|900)\b', 'font-weight: 600', body)
    stats['pesos'] += k
    for a, b in BIG.items():
        body, k = re.subn(r'font-size:\s*' + a, 'font-size: ' + b, body)
        stats['tamanhos'] += k
    return sel + '{' + body + '}'


def fix_css(m):
    return m.group(1) + re.sub(r'([^{}]+)\{([^{}]*)\}', fix_rule, m.group(2)) + m.group(3)


s = re.sub(r'(<style[^>]*>)(.*?)(</style>)', fix_css, s, flags=re.S)

# estilos escritos no código (2.º script): pesos e meios tamanhos
i = s.index('// ======================= DADOS DA JORNADA')
i = s.index('<script', i)          # 2.º <script> (a app)
head, app = s[:i], s[i:]
app, k1 = re.subn(r'font-weight:\s*(700|800|900)\b', 'font-weight:600', app)
app, k2 = re.subn(r'font-size:\s*(11\.5|12\.5)px', 'font-size:12px', app)
app, k3 = re.subn(r'font-weight="(700|800|900)"', 'font-weight="600"', app)
s = head + app
stats['pesos'] += k1 + k3
stats['tamanhos'] += k2

# «AO VIVO» escrito em maiúsculas → «ao vivo»
rep('class="av-dot">AO VIVO</span>', 'class="av-dot">ao vivo</span>', 3)
rep("`AO VIVO · ${f.min}'`", "`ao vivo · ${f.min}'`")

# tutorial: «Ficha do jogador» aponta para um jogador do campo (no Resumo, com a jornada a decorrer, não há nenhum à vista no telemóvel)
rep("{id: 'ficha', ix: 'semana/resumo', since: 'V27', sel: '#sug-hero [data-pid], #todo .player-name, #todo [data-pid], .pcard',",
    "{id: 'ficha', ix: 'semana/onze', since: 'V27', sel: '#pitch-root .pp[data-pid], .pcard',")

# ---------- CSS e JS ----------
CSS = (HERE / 'v92.css').read_text(encoding='utf-8')
rep('</style>', CSS + '</style>')
JS = (HERE / 'v92.js').read_text(encoding='utf-8')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, JS.lstrip('\n') + NAV)

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'peq91', ", s); assert m
s = s[:m.start()] + ("      {id: 'calmo92', ix: 'semana/resumo', since: 'V92', sel: '#bell-btn', t: 'Aspeto mais calmo', d: () => 'Títulos pequenos em escrita normal (sem MAIÚSCULAS), letra menos grossa, botões com os mesmos cantos e o roxo só no que importa. No telemóvel os separadores ficam numa linha que desliza para o lado.'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V92';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V92 aplicado (antes: V' + v.group(1) + ')', stats)

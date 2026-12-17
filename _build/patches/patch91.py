"""V91 (17 dez 2026): pequenas coisas (/impeccable critique, parte 4 de 4).

- Sino e Avisos com a mesma contagem: «1 importante · 7 avisos».
- Datas com um só formato «qua 16 dez, 02:42» (`fmtQuando`) nos dados atualizados, avisos e liga.
- Resumo: sem a caixa vazia dos atalhos; a data dos dados numa linha discreta (já não é um aviso verde).
- «cartão roxo» → «cartão da jornada»; «1ª» → «1.ª»; uma casa decimal nos textos (≈+1.75 → ≈+1.8) e na
  dificuldade média das equipas.
- Jogos da jornada: uma só escala de dificuldade (a «FPL n» sai da tabela) e «Quando» no cabeçalho.
- Laboratório: «clica» no computador (em toda a app); Exportar/Importar discretos.
- Capitão para o H2H: o botão do plantel do rival depois do título.
- Camisolas sem as letras de 6 px.
- Títulos dos cartões como nível 2 para os leitores de ecrã; nomes das áreas iguais ao menu.

Uso (a partir da raiz, depois do patch90.py): python3 _build/patches/patch91.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = ROOT / 'index.html'
s = H.read_text(encoding='utf-8')
assert 'V91 (17 dez 2026): pequenas coisas' not in s, 'o patch91 já foi aplicado'
assert "var APP_VERSION = 'V90';" in s, 'aplicar primeiro o patch90'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140])
    s = s.replace(a, b)


# ---------- datas ----------
LONG = "toLocaleString('pt-PT', {timeZone: 'Europe/Lisbon', weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'})"
rep("<b>Dados atualizados automaticamente</b> a ${new Date(d.generated)." + LONG + "}: classificação, plantéis, chips, preços e lesões até à J",
    "<b>Dados oficiais da FPL</b> de ${fmtQuando(d.generated)}: classificação, plantéis, chips, preços e lesões até à J")
rep("    const when = d." + LONG + ";", "    const when = fmtQuando(d);")
rep("    const when = new Date(d.generated)." + LONG + ";", "    const when = fmtQuando(d.generated);")
rep("Dados da liga atualizados automaticamente a ${new Date(LIVE.data.generated).toLocaleString('pt-PT', {timeZone: 'Europe/Lisbon', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'})}",
    "Dados da liga de ${fmtQuando(LIVE.data.generated)}")
rep("'atualização automática de ' + new Date(window.__LIVE.generated).toLocaleString('pt-PT', {day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Lisbon'})",
    "'atualização automática de ' + fmtQuando(window.__LIVE.generated)")

# ---------- palavras e números ----------
rep('O cartão roxo', 'O cartão da jornada', 2)
rep('cartão roxo', 'cartão da jornada', 5)
rep('1ª metade', '1.ª metade', 2)
n = s.count('≈+1.75'); assert n in (0, 3), n
s = s.replace('≈+1.75', '≈+1.8')
rep('<td class="mono">${t.avg.toFixed(2)}</td>', '<td class="mono">${t.avg.toFixed(1)}</td>')
rep('<div class="eyebrow">Mercado</div>', '<div class="eyebrow">Todos os jogadores da FPL</div>')
rep('<div class="eyebrow">Época 2026/27</div>', '<div class="eyebrow">Época 2026/27 · Bruno e Marco</div>')

# ---------- Jogos da jornada ----------
rep('<thead><tr><th>Casa</th><th>Fora</th><th>Data / hora (Lisboa)</th></tr></thead>', '<thead><tr><th>Casa</th><th>Fora</th><th>Quando</th></tr></thead>')

rep('        <td class="kt">${f.when}</td>\n      `;\n      body.appendChild(tr);',
    '        <td class="kt">${String(f.when).replace(/^(.*), (\\d\\d:\\d\\d)$/, \'<span class="nw87">$1</span>, <span class="nw87">$2</span>\')}</td>\n      `;\n      body.appendChild(tr);')

# ---------- camisolas sem letras ----------
m = re.search(r'<text x="22" y="31" text-anchor="middle" font-family="[^"]*" font-size="9" font-weight="700" fill="\$\{ink\}">\$\{SHORT\(team\)\}</text>', s); assert m
s = s.replace(m.group(0), '')

# ---------- Capitão para o H2H: o botão depois do título ----------
i = s.index('      <div class="seg rf-tog" role="group" aria-label="Plantel do rival" style="margin-bottom:10px">')
j = s.index('      <div class="card-head"><div><h2>Capitão para o H2H da J${HZ[0]}</h2>', i)
k = s.index('\n', j) + 1
tog = s[i:j]
assert tog.count('\n') == 2, tog
s = s[:i] + s[j:k] + tog.replace('style="margin-bottom:10px"', 'style="margin:0 0 10px"') + s[k:]

# ---------- atalhos: o passo do tutorial aponta para a estrela quando não há atalhos ----------
rep("{id: 'atalhos', ix: 'semana/resumo', since: 'V48', sel: '#fav-card',", "{id: 'atalhos', ix: 'semana/resumo', since: 'V48', sel: '#fav-card, .view[data-view=\"semana\"] > .fav-sub',")

# ---------- CSS e JS ----------
CSS = (HERE / 'v91.css').read_text(encoding='utf-8')
rep('</style>', CSS + '</style>')
JS = (HERE / 'v91.js').read_text(encoding='utf-8')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, JS.lstrip('\n') + NAV)

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'ler90', ", s); assert m
s = s[:m.start()] + ("      {id: 'peq91', ix: 'semana/resumo', since: 'V91', sel: '#bell-btn', t: 'Arrumações finais', d: () => 'O sino e os Avisos contam da mesma maneira («1 importante · 7 avisos»), as datas aparecem sempre como «qua 16 dez, 02:42» e os Jogos da jornada usam uma só escala de dificuldade.'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V91';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V91 aplicado (antes: V' + v.group(1) + ')')

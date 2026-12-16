"""V87 (16 dez 2026): acabamento de todas as páginas (/impeccable polish).

- Topo: «Pts esp.» passa a ser o mesmo número do Onze, do Duelo e do placar (antes vinha do modelo antigo V53).
- Ícones desenhados (máscara SVG, cor do texto) em vez de emojis: nuvem, cadeado, definições, dinheiro, arrastar, aviso.
- Nomes curtos (Alysson em vez de «Alysson Edward Franco da Rocha dos Santos») no banco e nas maiores falhas.
- Decimais sempre com ponto (era uma mistura de 1,75 e 1.9).
- Avisos e notícias importantes com contorno inteiro em vez de uma barra só de um lado.
- Telemóvel: tabela dos jogos sem sair do ecrã, odds e «+52 à frente» numa linha, gráficos da época com letra legível.
- Computador: topo alinhado com o conteúdo.

Uso (a partir da raiz, depois do patch86.py): python3 _build/patches/patch87.py
"""
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = ROOT / 'index.html'
s = H.read_text(encoding='utf-8')
assert 'V87: acabamento' not in s, 'o patch87 já foi aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:120])
    s = s.replace(a, b)


# ---------- ícones ----------
SVG = {
    'nuvem': "<path d='M7.5 18.5h9.5a4 4 0 0 0 .6-7.95A5.5 5.5 0 0 0 7 9.6a4.5 4.5 0 0 0 .5 8.9z'/>",
    'cadeado': "<rect x='5' y='10.5' width='14' height='10' rx='2'/><path d='M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3'/>",
    'aberto': "<rect x='5' y='10.5' width='14' height='10' rx='2'/><path d='M8.5 10.5V7.5a3.5 3.5 0 0 1 6.8-1.2'/>",
    'def': "<path d='M4 7h9M17 7h3M4 17h3M11 17h9'/><circle cx='15' cy='7' r='2'/><circle cx='9' cy='17' r='2'/>",
    'dinheiro': "<rect x='3' y='6.5' width='18' height='11' rx='2'/><circle cx='12' cy='12' r='2.5'/><path d='M6.5 10v4M17.5 10v4'/>",
    'mover': "<path d='M12 3v18M3 12h18M9 6l3-3 3 3M9 18l3 3 3-3M6 9l-3 3 3 3M18 9l3 3-3 3'/>",
    'alerta': "<path d='M10.3 4.2 2.8 17.5a2 2 0 0 0 1.7 3h15a2 2 0 0 0 1.7-3L13.7 4.2a2 2 0 0 0-3.4 0z'/><path d='M12 9.5v4M12 17h.01'/>",
}


def uri(body):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
           "stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'>" + body + '</svg>')
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:=' ") .replace(' ', '%20') + '")'


def I(n):
    return f'<i class="ic87 i-{n}" aria-hidden="true"></i>'


CSS = '\n  /* ===== V87: acabamento (/impeccable polish) ===== */\n'
CSS += '  .ic87 { display: inline-block; width: 1.1em; height: 1.1em; vertical-align: -.2em; flex: none; background: currentColor; -webkit-mask: var(--m) center / contain no-repeat; mask: var(--m) center / contain no-repeat; }\n'
CSS += ''.join(f'  .i-{k} {{ --m: {uri(v)}; }}\n' for k, v in SVG.items())
CSS += '''  .nuvem-dlg h3 .ic87, .nuvem-faixa .ic87, .nuvem-toast .ic87 { margin-right: 4px; }
  .v77-price .ic87 { width: 18px; height: 18px; color: var(--accent-strong); }
  .v77-cap .ic87 { color: var(--warn); margin-right: 2px; }
  .lab-lk .ic87 { width: 13px; height: 13px; }
  /* avisos e notícias: contorno inteiro em vez de uma barra só de um lado */
  .al { border-left: 0; border: 1px solid var(--line); }
  .al.s3 { border-color: color-mix(in srgb, var(--bad) 45%, transparent); }
  .al.s2 { border-color: color-mix(in srgb, var(--warn) 50%, transparent); }
  .nw-it.imp3 { box-shadow: none; border-color: color-mix(in srgb, var(--warn) 60%, transparent); }
  .lab-out.ok { box-shadow: none; border-color: color-mix(in srgb, var(--good) 40%, transparent); }
  .lab-out.bad { box-shadow: none; border-color: color-mix(in srgb, var(--warn) 50%, transparent); }
  /* números que não se partem em duas linhas */
  .nw87, .v74-gt { white-space: nowrap; }
  /* telemóvel: a tabela dos jogos cabe no ecrã (o «FPL 3» passa para baixo do nome) */
  @media (max-width: 600px) {
    .team-cell { flex-wrap: wrap; row-gap: 0; }
    .team-cell .fpl-was { flex-basis: 100%; margin-left: 38px; margin-top: -2px; }
    .v74-gbar { width: 72px; }
    .table-scroll table:has(td.kt) { min-width: 0; }
    .table-scroll table:has(td.kt) :is(td, th) { padding-left: 6px; padding-right: 6px; }
    .table-scroll table:has(td.kt) th { white-space: normal; }
    td.kt { white-space: normal; font-size: 12px; line-height: 1.3; width: 74px; }
  }
  /* computador: topo alinhado com o conteúdo */
  @media (min-width: 961px) { .statusbar { padding-left: 0; padding-right: 0; } }
'''
rep('</style>', CSS + '</style>')

# ---------- emojis → ícones ----------
rep("d.querySelector('h3').textContent = `☁️ Código do", "d.querySelector('h3').innerHTML = `" + I('nuvem') + "Código do")
rep("f.innerHTML = `☁️ O que mudaste", "f.innerHTML = `" + I('nuvem') + "O que mudaste")
rep("t.textContent = '☁️ Atualizado com o que mudaste noutro aparelho'", "t.innerHTML = '" + I('nuvem') + "Atualizado com o que mudaste noutro aparelho'")
rep("'☁️ Guardado em todos os teus aparelhos.' : `☁️ Para ficar", "'" + I('nuvem') + " Guardado em todos os teus aparelhos.' : `" + I('nuvem') + " Para ficar")
rep("return '☁️ Guardado — o '", "return '" + I('nuvem') + " Guardado — o '")
rep('<div class="riv-lbl">☁️ Guardar em todos os aparelhos</div>', '<div class="riv-lbl">' + I('nuvem') + ' Guardar em todos os aparelhos</div>')
rep("lockSet.has(p.id) ? '🔒' : '🔓'}</button>", "lockSet.has(p.id) ? '" + I('cadeado') + "' : '" + I('aberto') + "'}</button>")
rep('<span class="pc-chip" style="background:var(--accent)">🔒 ', '<span class="pc-chip" style="background:var(--accent)">' + I('cadeado') + ' ')
rep("'<span class=\"lab-lk\" title=\"Trancado\">🔒</span>'", "'<span class=\"lab-lk\" title=\"Trancado\">" + I('cadeado') + "</span>'")
rep("x.locked.includes(p.id) ? '🔒 ' : ''", "x.locked.includes(p.id) ? '" + I('cadeado') + " ' : ''")
rep("x.locked.includes(p.id) ? '🔓 Destrancar' : '🔒 Trancar'", "x.locked.includes(p.id) ? '" + I('aberto') + " Destrancar' : '" + I('cadeado') + " Trancar'")
rep('trancados (🔒)', 'trancados (' + I('cadeado') + ')')
rep('<h2>⚔️ Duelo Bruno vs Marco', '<h2>Duelo Bruno vs Marco')
rep('<span>✋ <b>Carrega e arrasta</b>', '<span>' + I('mover') + ' <b>Carrega e arrasta</b>')
rep('<p class="v77-cap">⚠️ O capitão', '<p class="v77-cap">' + I('alerta') + ' O capitão')
rep('<div class="v77-price"><span aria-hidden="true">💷</span>', '<div class="v77-price">' + I('dinheiro'))
rep("v74Toast('✋ <b>Mantém carregado</b>", "v74Toast('" + I('mover') + " <b>Mantém carregado</b>")
rep('aparece um aviso 💷 no cartão roxo', 'aparece um aviso ' + I('dinheiro') + ' no cartão roxo')
rep('o cadeado 🔒 marca', 'o cadeado ' + I('cadeado') + ' marca')
rep('trancar 🔒, capitão', 'trancar ' + I('cadeado') + ', capitão')
# o resto dos ☁️ e dos ⚙ que aparecem em textos (no 2.º script, fora dos comentários)
a = s.index('<script>', s.index('// ======================= DADOS DA JORNADA') + 10)
code = s[a:]
out = []
for ln in code.split('\n'):
    t = ln.lstrip()
    if not t.startswith('//') and not t.startswith('/*') and not t.startswith('*'):
        head, sep, cmt = ln.partition(' // ')
        head = head.replace('☁️', I('nuvem')).replace('☁', I('nuvem'))
        head = head.replace('⚙', I('def')) if 'id="set-btn"' not in head else head
        ln = head + sep + cmt
    out.append(ln)
s = s[:a] + '\n'.join(out)

# ---------- topo: os mesmos pontos esperados do Onze ----------
JS = r'''
  // ===== V87: acabamento — «Pts esp.» do topo = total do Onze (equipa sugerida, onze e capitão da app, menos hits) =====
  function v87EpHero() {
    try {
      const el = document.getElementById('ep-hero'); if (!el) return;
      const mgr = curMgr(), st = SQUAD_STATE[mgr] || {}, mv = SUGGESTED_MOVES[mgr] || {transfers: []}, tr = mv.transfers || [];
      const r = pickXi(applyMoves(squadOf(mgr).filter(Boolean), tr), 0); if (!r || !isFinite(r.total)) return;
      el.textContent = '≈ ' + Math.round(r.total - Math.max(0, tr.length - (st.ft || 0)) * 4);
    } catch (e) { console.error(e); }
  }
  var v87RFM = refreshForManager;
  refreshForManager = function () { const x = v87RFM.apply(this, arguments); v87EpHero(); return x; };
  window.addEventListener('load', () => setTimeout(v87EpHero, 0));
'''
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, JS.lstrip('\n') + NAV)

# ---------- nomes curtos ----------
rep("'Rayan Vitor Simplício Rocha': 'Rayan',", "'Rayan Vitor Simplício Rocha': 'Rayan', 'Alysson Edward Franco da Rocha dos Santos': 'Alysson',")
PN = lambda e: f'<span class="player-name" data-pid="${{(FULL_POOL_BY_NAME[{e}] || {{}}).id || \'\'}}">${{shortName({e})}}</span>'
rep('<li><span class="n">GR</span><span><span class="player-name">${p.name}</span></span>', '<li><span class="n">GR</span><span>' + PN('p.name') + '</span>')
rep('<li><span class="n">${i + 1}.º</span><span><span class="player-name">${p.name}</span> ${injuryBadge(p.name)}</span>', '<li><span class="n">${i + 1}.º</span><span>' + PN('p.name') + ' ${injuryBadge(p.name)}</span>')
rep('<div class="miss"><span class="player-name">${r.n}</span>', '<div class="miss">' + PN('r.n'))

# ---------- decimais com ponto ----------
rep("${d.toFixed(1).replace('.', ',')} dias", "${d.toFixed(1)} dias")
rep("const d59 = v => (Math.round(v * 10) / 10).toFixed(1).replace('.', ',');", "const d59 = v => (Math.round(v * 10) / 10).toFixed(1);")
rep("(${String(G.w).replace('.', ',')} de ${G.n})", "(${String(G.w)} de ${G.n})")
rep("(v / 1e6).toFixed(2).replace('.', ',') + 'M'", "(v / 1e6).toFixed(2) + 'M'")
rep("Math.abs(Math.round(v * 10) / 10).toString().replace('.', ',')", "Math.abs(Math.round(v * 10) / 10).toString()")
DEC = re.compile(r'(≈ ?[+−-]?\d+),(\d)')
s = DEC.sub(r'\1.\2', s)
for f in ('expert_pt.json', 'noticias.json', 'expert.json'):
    p = ROOT / '_build' / 'research' / f
    if p.exists():
        t = p.read_text(encoding='utf-8'); t2 = DEC.sub(r'\1.\2', t)
        if t2 != t: p.write_text(t2, encoding='utf-8', newline='\n')

# ---------- odds numa linha ----------
rep('<td class="num">${m.o.home.toFixed(2)} / ${m.o.draw.toFixed(2)} / ${m.o.away.toFixed(2)}</td>', '<td class="num nw87">${m.o.home.toFixed(2)} / ${m.o.draw.toFixed(2)} / ${m.o.away.toFixed(2)}</td>')

# ---------- gráficos da época: no telemóvel desenhados mais estreitos (letra maior) e com metade das etiquetas ----------
rep('    const W = 520, Hh = 150, P = 34;\n    let rankSvg', "    const NW87 = window.innerWidth < 600, W = NW87 ? 340 : 520, Hh = 150, P = NW87 ? 20 : 34, sk87 = (i, n) => !NW87 || n < 9 || i % 2 === (n - 1) % 2;\n    let rankSvg")
rep('''${ranks.map((r, i) => `<circle cx="${x(i)}" cy="${y(r.r)}" r="4" fill="var(--accent)"/><text''', '''${ranks.map((r, i) => `<circle cx="${x(i)}" cy="${y(r.r)}" r="4" fill="var(--accent)"/>${sk87(i, ranks.length) ? '' : '<!--'}<text''')
m = re.search(r'(<text x="\$\{x\(i\)\}" y="\$\{Hh - 6\}" font-size="10\.5" text-anchor="middle" fill="var\(--muted\)">J\$\{r\.gw\}</text>)', s); assert m
s = s[:m.start()] + m.group(1) + "${sk87(i, ranks.length) ? '' : '-->'}" + s[m.end():]
rep('''${cd.map((v, i) => `<circle cx="${x2(i)}" cy="${y2(v)}" r="4" fill="${v >= 0 ? 'var(--good)' : 'var(--bad)'}"/><text''', '''${cd.map((v, i) => `<circle cx="${x2(i)}" cy="${y2(v)}" r="4" fill="${v >= 0 ? 'var(--good)' : 'var(--bad)'}"/>${sk87(i, cd.length) ? '' : '<!--'}<text''')
i0 = s.index('''${sk87(i, cd.length) ? '' : '<!--'}<text''')
j = s.index('</text>', s.index('</text>', i0) + 7) + 7
s = s[:j] + "${sk87(i, cd.length) ? '' : '-->'}" + s[j:]
# dispersão: a última etiqueta do eixo não sai do quadro
rep('''<text x="${x(t)}" y="${H - 12}" font-size="10" text-anchor="middle" fill="var(--muted)">${t}</text>''', '''<text x="${x(t)}" y="${H - 12}" font-size="10" text-anchor="${t === Math.round(max) ? 'end' : 'middle'}" fill="var(--muted)">${t}</text>''')

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'toque86', ", s); assert m
s = s[:m.start()] + ("      {id: 'acabamento87', ix: 'semana/resumo', since: 'V87', sel: '#srch-q, #srch-btn', t: 'Acabamento', d: () => 'Os pontos esperados no topo são agora os mesmos do Onze e do Duelo. Os ícones são desenhados (já não são emojis), os decimais levam sempre ponto, e no telemóvel as tabelas dos jogos e os gráficos da época cabem no ecrã.'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V87';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V87 aplicado (antes: V' + v.group(1) + ')')

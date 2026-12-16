#!/usr/bin/env python3
"""Previsões V11 — acabamento (Impeccable polish) de todas as páginas.

- ícones desenhados (SVG, o mesmo traço da barra de baixo) em vez de emojis nos títulos, botões e menus;
- dias dos filtros com o mês quando o dia está a mais de uma semana (antes «Sábado 2» parecia dezembro);
- legendas dos gráficos sem se sobreporem (por semana, corrida, calibração) e gráficos mais calmos no computador;
- topo alinhado com o conteúdo no computador; filtros fixos com o fundo até às margens;
- tabelas: nomes menos cortados no telemóvel; «1 em N» sem partir; texto do aviso de guardar mais curto.
Corre uma vez sobre o previsoes/index.html da V10.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(RAIZ, 'previsoes', 'index.html')
s = open(P, encoding='utf-8').read()
if 'V11: acabamento' in s:
    sys.exit('já aplicado')


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:90])
    s = s.replace(a, b)


# ---------- ícones
IC = r'''
// ======================= V11: acabamento — ícones desenhados (o mesmo traço da barra de baixo), em vez de emojis
var ICS = {
  mult: '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M8.5 7h7M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01M8.5 15h.01M12 15h.01M15.5 15h.01M8.5 18h.01M12 18h3.5"/>',
  raspa: '<path d="M4 7a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2a3 3 0 0 0 0 6v2a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-2a3 3 0 0 0 0-6z"/><path d="M14 5v2.5M14 11v2M14 16.5V19"/>',
  pin: '<path d="M7 3h10v17l-5-3.5L7 20z"/>',
  estrela: '<path d="M12 3.5l2.6 5.3 5.9.9-4.2 4.1 1 5.8-5.3-2.8-5.3 2.8 1-5.8-4.2-4.1 5.9-.9z"/>',
  vs: '<path d="M4 4l9 9M8 4H4v4M20 4l-9 9M16 4h4v4"/><path d="M5 15l4 4M3 21l3-3M19 15l-4 4M21 21l-3-3"/>',
  brilho: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
  bola: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5l4 2.9-1.5 4.7h-5L8 10.4z"/><path d="M12 7.5V3.2M16 10.4l4.2-1.3M14.5 15.1l2.6 3.6M9.5 15.1l-2.6 3.6M8 10.4L3.8 9.1"/>',
  relogio: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  escudo: '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/>',
  partilha: '<path d="M12 3v12M7 8l5-5 5 5"/><path d="M5 13v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5"/>',
  abre: '<path d="M6 9l6 6 6-6"/>',
  fecha: '<path d="M6 15l6-6 6 6"/>'
};
function ic(n, cl) {
  return '<svg class="ico' + (cl ? ' ' + cl : '') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (ICS[n] || '') + '</svg>';
}
'''
rep("function nome(id) {", IC.strip() + "\nfunction nome(id) {")

# títulos, botões e segmentos das Apostas
rep('''<div class="m-tit">🧮 Aposta múltipla</div>''', '''<div class="m-tit">' + ic('mult') + 'Aposta múltipla</div>''')
rep('''<button class="btn pri" data-gsave="mult">📌 Guardar</button>''', '''<button class="btn pri" data-gsave="mult">' + ic('pin') + 'Guardar</button>''')
rep('''<div class="m-tit">🎟️ Raspadinha</div>''', '''<div class="m-tit">' + ic('raspa') + 'Raspadinha</div>''')
rep('''<button class="btn pri" data-rnova="1">🎟️ Nova raspadinha</button>''', '''<button class="btn pri" data-rnova="1">' + ic('raspa') + 'Nova raspadinha</button>''')
rep('''<button class="btn pri" data-gsave="raspa">📌 Guardar</button>''', '''<button class="btn pri" data-gsave="raspa">' + ic('pin') + 'Guardar</button>''')
rep('''aviso('Guardada · vê em «📌 Guardadas»');''', '''aviso('Guardada · está em «Guardadas»');''')
rep('''<div class="m-tit">📌 As minhas apostas</div>''', '''<div class="m-tit">' + ic('pin') + 'As minhas apostas</div>''')
rep('''toca em «📌 Guardar»''', '''toca em «Guardar»''')
rep("""(a.tipo === 'raspa' ? '🎟️ Raspadinha' : '🧮 Múltipla')""", """(a.tipo === 'raspa' ? ic('raspa') + 'Raspadinha' : ic('mult') + 'Múltipla')""")
rep("""['mult', '🧮 Múltipla'], ['raspa', '🎟️ Raspadinha'], ['guard', '📌 Guardadas'""", """['mult', ic('mult') + 'Múltipla'], ['raspa', ic('raspa') + 'Raspadinha'], ['guard', ic('pin') + 'Guardadas'""")
rep("""b.innerHTML = '📌 Guardadas'""", """b.innerHTML = ic('pin') + 'Guardadas'""")
rep("""'⏳ ' + (e.ok + e.anul)""", """ic('relogio') + (e.ok + e.anul)""")
rep("""espera: '⏳',""", """espera: ic('relogio'),""")

# Jogos, Equipas, menus
rep("""attr + '="fav">⭐ Minhas</button>'""", """attr + '="fav">' + ic('estrela') + 'Minhas</button>'""")
rep("""<summary>✨ Destaques dos próximos jogos</summary>""", """<summary><span>' + ic('brilho') + 'Destaques dos próximos jogos</span></summary>""")
rep("""<span>⚽ <b>""", """<span>' + ic('bola') + '<b>""", 3)
rep("""<div class="sec-t">⭐ As minhas equipas<small>""", """<div class="sec-t"><span>' + ic('estrela') + 'As minhas equipas</span><small>""")
rep("""toca em «☆ Seguir» para a teres aqui e no filtro «⭐ Minhas»""", """toca em «Seguir» para a teres aqui e no filtro «Minhas»""")
rep("""<div class="sec-t">⚔️ Frente a frente<small>""", """<div class="sec-t"><span>' + ic('vs') + 'Frente a frente</span><small>""")
rep("""data-sim="' + t + '">⚔️ Pôr frente a frente</button>""", """data-sim="' + t + '">' + ic('vs') + 'Pôr frente a frente</button>""")
rep("""aviso(i >= 0 ? nome(t) + ' saiu das tuas equipas' : '⭐ ' + nome(t) + ' está nas tuas equipas');""",
    """aviso(i >= 0 ? nome(t) + ' saiu das tuas equipas' : nome(t) + ' está nas tuas equipas');""")
rep("""{ic: '🛡️', t: 'Página do ' + esc(nome(j.casa))""", """{ic: ic('escudo'), t: 'Página do ' + esc(nome(j.casa))""")
rep("""{ic: '🛡️', t: 'Página do ' + esc(nome(j.fora))""", """{ic: ic('escudo'), t: 'Página do ' + esc(nome(j.fora))""")
rep("""it.push({ic: eFav(t) ? '★' : '☆',""", """it.push({ic: ic('estrela', eFav(t) ? 'cheia' : ''),""")
rep("""{ic: '⚔️', t: 'Comparar no Frente a frente'""", """{ic: ic('vs'), t: 'Comparar no Frente a frente'""")
rep("""{ic: '↗', t: 'Partilhar a previsão'""", """{ic: ic('partilha'), t: 'Partilhar a previsão'""")
rep("""{ic: EST.abertos[j.id] ? '▴' : '▾',""", """{ic: ic(EST.abertos[j.id] ? 'fecha' : 'abre'),""")

# ---------- dias com o mês quando estão a mais de uma semana
DIA = "var nm = nomeDia(d); nm = nm === 'Hoje' || nm === 'Amanhã' ? nm : fDiaC.format(d).replace('.', '');"
assert s.count(DIA) == 2
s = s.replace(DIA, DIA + " var dn = diaNum(d);")
rep("""<small>' + esc(nm) + '</small><b>' + fNum.format(d) + '</b><i>'""", """<small>' + esc(nm) + '</small><b>' + dn + '</b><i>'""", 2)
rep("function nomeDia(d) {", """var fMesC = new Intl.DateTimeFormat('pt-PT', {timeZone: TZ, month: 'short'});
// número do dia nos filtros; a mais de 6 dias junta o mês («2 jan»), para não parecer desta semana
function diaNum(d) {
  var n = fNum.format(d);
  return (d - Date.now()) > 6.5 * 864e5 ? n + '<em>' + esc(fMesC.format(d).replace('.', '')) + '</em>' : n;
}
function nomeDia(d) {""")

# ---------- gráficos: legendas que não se sobrepõem
rep("""  var passo = Math.max(1, Math.ceil(n / (larga ? 10 : 5)));
  E.datas.forEach(function (d, i) { if (i % passo === 0 || i === n - 1) s +=""",
    """  var passo = Math.max(1, Math.ceil(n / (larga ? 10 : 5)));
  E.datas.forEach(function (d, i) { if (i === n - 1 || (i % passo === 0 && n - 1 - i >= passo * 0.7)) s +=""")
rep("""function graficoSemanas(sem) {
  var W = 320, H = 150, L = 30, B = 22, T = 14, R = 12, n = sem.length;
  var bw = (W - L - R) / n;""", """function graficoSemanas(sem) {
  var W = window.innerWidth >= 900 ? 460 : 320, H = 150, L = 30, B = 22, T = 14, R = 12, n = sem.length;
  var bw = (W - L - R) / n, cada = Math.max(1, Math.ceil(32 / bw));   // uma data a cada 32 unidades, no mínimo""")
rep("""    if (n <= 16 || i % 2 === 0) s += '<text x="' + (x + bw * 0.35).toFixed(1)""",
    """    if ((n - 1 - i) % cada === 0) s += '<text x="' + (x + bw * 0.35).toFixed(1)""")

# ---------- «1 em N» sem partir a meio
rep("""'1 em ' + inteiro(1 / x)""", """'1\u00a0em\u00a0' + inteiro(1 / x)""")

# 2.ª ronda: os últimos emojis e o nome local que tapava a função dos ícones
rep("""      var ic = {ok: '✓', mal: '✗', anul: '–', vivo: x.s.ia ? '▲' : '▼', espera: ic('relogio'), falta: '·'}[x.s.k];""",
    """      var sim = {ok: '✓', mal: '✗', anul: '–', vivo: x.s.ia ? '▲' : '▼', espera: ic('relogio'), falta: '·'}[x.s.k];""")
rep("""'"><i>' + ic + '</i><div><b>' + esc(x.l.txt)""", """'"><i>' + sim + '</i><div><b>' + esc(x.l.txt)""")
rep("""' →">⚽</div>';""", """' →">' + ic('bola') + '</div>';""")
rep("""(fav.length ? '⭐ A tua equipa' : 'Jogo em destaque')""", """(fav.length ? ic('estrela', 'cheia') + 'A tua equipa' : 'Jogo em destaque')""")
rep("""L.push(['💰 Melhor relação (segura/média)',""", """L.push(['Melhor relação (segura/média)',""")
rep("""<div class="sec-t">💪 Força das equipas<small>""", """<div class="sec-t"><span>' + ic('forca') + 'Força das equipas</span><small>""")
rep("""  pin: '<path""", """  forca: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  pin: '<path""")

rep("""var s = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Calibração">';""",
    """var s = '<svg class="svg-cal" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Calibração">';""")

rep("""<span>⏳ <b>' + n.decorre + '</b> a decorrer</span>""", """<span>' + ic('relogio') + '<b>' + n.decorre + '</b> a decorrer</span>""")

# ---------- CSS
CSS = r'''
/* ======================= V11: acabamento */
.ico{width:1.05em;height:1.05em;flex:none;vertical-align:-.16em;margin-right:.38em}
.m-tit,.sec-t>span,.dest summary>span,.ap-seg button,.btn,.chip{display:inline-flex;align-items:center}
.m-tit{display:flex}
.sec-t>span{gap:0}
.dest summary .ico{color:var(--accent)}
.m-tit .ico,.sec-t .ico{color:var(--accent);width:1.1em;height:1.1em}
.ap-seg button{justify-content:center;gap:0}
.ap-seg .ico{width:15px;height:15px}
.btn .ico{width:16px;height:16px;margin-right:6px}
.chip .ico{width:14px;height:14px;margin-right:0}
.golos-linha .ico,.hp .ico{width:14px;height:14px;margin-right:4px;opacity:.85}
.mat .h .ico{width:14px;height:14px;margin:0;color:var(--faint)}
.hero .ico.cheia{color:#FFD45C!important}
.menu .mi-ic .ico{width:17px;height:17px;margin:0;color:var(--muted)}
.ico.cheia{fill:currentColor;color:var(--ouro,#C79A16)!important}
.g-res .ico,.g-ap .ico,.g-leg .ico{width:13px;height:13px;margin-right:4px}
.dias button b em{font:600 10px Inter,sans-serif;font-style:normal;margin-left:2px;opacity:.8}
/* topo alinhado com o conteúdo (cartões e filtros) */
.top{padding-left:12px;padding-right:12px}
.top-in{padding:0 4px}
@media (min-width:900px){.top-in{padding:0 14px}}
/* filtros fixos: o fundo vai até às margens no computador */
@media (min-width:900px){.filtros::before{content:"";position:absolute;inset:0 calc(50% - 50vw);background:var(--bg);z-index:-1;transition:box-shadow .2s}
  .filtros.colado{box-shadow:none}.filtros.colado::before{box-shadow:0 6px 12px -10px rgba(0,0,0,.25)}}
/* o aviso em baixo numa só linha quando cabe */
.toast{width:max-content;max-width:calc(100vw - 32px);text-align:center}
/* gráficos: letra que não cresce demais no computador */
.graf svg{max-width:480px}
@media (min-width:900px){.graf svg.svg-cal text{font-size:7.5px}}
/* tabelas no telemóvel: mais espaço para os nomes */
@media (max-width:440px){
  table.cl td,table.cl th{padding-left:3px;padding-right:3px}
  .pcell{min-width:34px;padding:2px 3px;font-size:12px}
  table.cl td.l .eqc{gap:5px}
  table.cl th{font-size:10.5px}
  table.cl td.l .eqc span{font-size:13.5px;white-space:normal;line-height:1.15;overflow:visible}
  table.cl .crest,table.cl .crest-f{width:18px;height:18px;font-size:7px;flex:none}
}
.r-hip,.g-sub{text-wrap:pretty}
'''
rep('@media (prefers-reduced-motion: reduce){*{animation:none!important;transition:none!important}}',
    CSS.strip() + '\n@media (prefers-reduced-motion: reduce){*{animation:none!important;transition:none!important}}')

open(P, 'w', encoding='utf-8').write(s)
print('ok')

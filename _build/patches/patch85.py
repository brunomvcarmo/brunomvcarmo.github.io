"""V85 (15 dez 2026): campo sempre — onde a app propõe uma equipa, mostra-a num campo (Equipa para ganhar a…,
Capitão para o H2H, equipa do Wildcard/Free Hit no cartão da jornada). Código: v85.js + v85.css.
Uso (a partir da raiz, depois do patch84.py): python3 _build/patches/patch85.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v85.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v85.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
L = "    try { if (typeof V82_READY !== 'undefined' && V82_READY) v82Refresh(); } catch (e) { console.error(e); }   // V82\n"
rep(L, L + "    try { if (typeof V85_READY !== 'undefined' && V85_READY) v85Refresh(); } catch (e) { console.error(e); }   // V85\n")
m = re.search(r"      \{id: 'escolheu81', ", s); assert m
s = s[:m.start()] + ("      {id: 'campo85', ix: 'competicao/ganhar', since: 'V85', sel: '#win-root', t: 'Sempre com o campo', d: () => 'Onde a app te propõe uma equipa, mostra-a num campo: aqui (o teu onze ao lado do do rival, com quem entra marcado a amarelo), no Capitão para o H2H (os dois onzes e os capitães) e no cartão da jornada quando a sugestão é um Wildcard ou um Free Hit.'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V85';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V85 aplicado (antes:', 'V' + v.group(1) + ')')

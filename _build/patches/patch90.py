"""V90 (17 dez 2026): ler melhor (/impeccable critique, parte 3 de 4).

- Escala de letra mais curta e sem tamanhos minúsculos: os textos de 9-10.5 px passam a 11 px (só as marcas
  apertadas do campo, dos gráficos e dos pontos ficam com 10 px); 11.5 → 12, 12.5 → 13, 13.5 → 14, 14.5 → 15,
  16.5 → 16, 17 → 18, 19 e 21 → 20. Cabeçalhos das tabelas com 12 px.
- Contraste (modo claro): cinzento, verde, laranja e vermelho mais escuros (todos ≥ 4.5 sobre o lilás claro);
  verde-azulado do Marco em texto #0B7A75; «fácil» da dificuldade #17774F com texto branco; aviso amarelo do
  campo com texto escuro. Modo escuro: roxo legível na distância da Classificação.
- Letra: só Inter (texto e números, com algarismos da mesma largura) e Sora (títulos); saem a Barlow e a IBM Plex
  (menos 3 letras a descarregar).
- Toque: zonas de 44 px no telemóvel («?», Comparar/Planear, Ver equipa, caixas de marcar).
- Acessibilidade: «Saltar para o conteúdo», título do separador para leitores de ecrã no telemóvel, contorno
  forte na pesquisa; separador aberto do menu só com fundo.
- Cores do Bruno e do Marco em variáveis (`--c-bruno`, `--c-marco`): o Frente a frente já não fica com o
  verde-azulado claro no modo escuro.

Uso (a partir da raiz, depois do patch89.py): python3 _build/patches/patch90.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = ROOT / 'index.html'
s = H.read_text(encoding='utf-8')
assert 'V90: ler melhor' not in s, 'o patch90 já foi aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140])
    s = s.replace(a, b)


# ---------- escala de letra (só no <style>) ----------
TIGHT = {'.pp-flag', '.pp-fx', '.pc-bar .m', '.rk-bar', '.rk-bar .p', '.rk-bars.mini .rk-bar', '.av-dot',
         '.mnav-btn .av-dot', '.fx5 span', '.heat .h', '.dc-chart .lb', '.dc-chart .vl', '.dp-n', '.dp-c', '.dp-v',
         '.v74-pd', '.v77-pj', '.jesp-chip', '.lab-cv::before', '.pc-fxc small', '.pcard.full .pc-fxc i', '.pc-tag',
         '.v77-chip.sm', '.ept-me', '.ept-fx', '.hm-o', '.av58-c b', '.rf-c', '.ld-m', '.pc-fxc', '.qbtn'}
MAP = {'11.5': '12', '12.5': '13', '13.5': '14', '14.5': '15', '16.5': '16', '17': '18', '19': '20', '21': '20'}
a = s.index('<style>'); b = s.index('</style>')
css = s[a:b]
done = {'small': 0, 'map': 0}


def fix(m):
    v = m.group(1)
    st = css.rfind('}', 0, m.start()); sel = css[st + 1:css.find('{', st)]
    sel = re.sub(r'/\*.*?\*/', '', sel, flags=re.S).strip()
    if float(v) < 11:
        done['small'] += 1
        return 'font-size: ' + ('10' if sel in TIGHT else '11') + 'px'
    if v in MAP:
        done['map'] += 1
        return 'font-size: ' + MAP[v] + 'px'
    return m.group(0)


css = re.sub(r'font-size:\s*([\d.]+)px', fix, css)
s = s[:a] + css + s[b:]
print('letra:', done)

# ---------- contraste (modo claro) ----------
rep('    --muted:         #776F86;', '    --muted:         #625A72;')
rep('    --good: #0E8A5F;  --good-weak: #E2F3EB;', '    --good: #0A7050;  --good-weak: #E2F3EB;')
rep('    --warn: #A86200;  --warn-weak: #FBF0DB;', '    --warn: #8F5300;  --warn-weak: #FBF0DB;')
rep('    --bad:  #C2384A;  --bad-weak:  #FBE7EA;', '    --bad:  #B02E40;  --bad-weak:  #FBE7EA;')
rep('    --fdr-1: #1F8F5F; --fdr-1-ink: #FFFFFF;', '    --fdr-1: #17774F; --fdr-1-ink: #FFFFFF;')
rep('  .duel-card, #duelo-resumo { --duel-b: #5B2C83; --duel-m: #0E8F8A; }', '  .duel-card, #duelo-resumo { --duel-b: #5B2C83; --duel-m: #0B7A75; }')
rep('  #duelo-root { --duel-b: #5B2C83; --duel-m: #0E8F8A; }', '  #duelo-root { --duel-b: #5B2C83; --duel-m: #0B7A75; }')
rep('.dp-side.marco .dp-h { color: #0E8F8A; }', '.dp-side.marco .dp-h { color: #0B7A75; }')
rep('  #v76-cf { --duel-b: #5B2C83; --duel-m: #0E8F8A; }', '  #v76-cf { --duel-b: #5B2C83; --duel-m: #0B7A75; }')
rep('.v76-score .s.op .n { color: var(--duel-m, #0E8F8A); }', '.v76-score .s.op .n { color: var(--duel-m, #0B7A75); }')
rep("    const col = k => (k === 'marco' ? '#0E8F8A' : '#5B2C83');", "    const col = k => 'var(--c-' + k + ')';")

# ---------- letra: só Inter e Sora ----------
m = re.search(r'<link rel="stylesheet" href="https://fonts.googleapis.com/css2\?family=Barlow[^"]*">', s); assert m
s = s.replace(m.group(0), '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700&display=swap">')
rep('    --font-display: "Barlow Semi Condensed", "Arial Narrow", "Helvetica Neue", Arial, sans-serif;', '    --font-display: "Sora", "Inter", system-ui, sans-serif;')
rep('    --font-body: "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", sans-serif;', '    --font-body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;')
rep('    --font-data: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;', '    --font-data: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;')
rep("font: 600 11px/1.1 'IBM Plex Mono', monospace;", "font: 600 11px/1.1 var(--font-data); font-variant-numeric: tabular-nums;")
rep(".dgw-plan-list li b.g { font-family: 'IBM Plex Mono', monospace; }", ".dgw-plan-list li b.g { font-family: var(--font-data); font-variant-numeric: tabular-nums; }")
n = s.count('IBM Plex Sans'); assert n >= 1, n
s = s.replace('"IBM Plex Sans", ', '').replace("'IBM Plex Sans', ", '').replace('IBM Plex Sans', 'Inter')
assert 'IBM Plex' not in s and 'Barlow' not in s

# ---------- saltar para o conteúdo ----------
rep('<body>\n', '<body>\n<a class="v90-skip" href="#conteudo">Saltar para o conteúdo</a>\n')
rep('  <main class="main">', '  <main class="main" id="conteudo" tabindex="-1">')

# ---------- CSS ----------
CSS = (HERE / 'v90.css').read_text(encoding='utf-8')
rep('</style>', CSS + '</style>')

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'simples89', ", s); assert m
s = s[:m.start()] + ("      {id: 'ler90', ix: 'semana/resumo', since: 'V90', sel: '#sug-hero', t: 'Mais fácil de ler', d: () => 'As letras pequenas ficaram maiores e as cores com mais contraste (também no modo escuro). No telemóvel, os botões pequenos têm uma zona de toque maior. Só há duas letras na app: Inter para o texto e os números, Sora para os títulos.'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V90';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V90 aplicado (antes: V' + v.group(1) + ')')

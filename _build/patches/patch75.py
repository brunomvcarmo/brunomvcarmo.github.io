"""V75 (10 dez 2026): modo escuro a sério (pedido: «só o 3»).
Paleta própria em vez de «invertida»: fundo quase preto frio, cartões em cinzento-ardósia, o mais importante
(topo, cartão da jornada, placar do H2H, melhor da jornada) em roxo muito escuro; botão principal roxo cheio;
campo com verde mais escuro; mapas de calor e etiquetas que ficavam claras passam a tons escuros.
v75.css tem «/* TOKENS */» (variáveis) e «/* RULES */» (regras com o prefixo DARK); este script escreve-as duas
vezes: para o tema escolhido (:root[data-theme="dark"]) e para o automático do telemóvel (prefers-color-scheme).
Uso (a partir da raiz, depois do patch74.py): python3 _build/patches/patch75.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


src = (HERE / 'v75.css').read_text(encoding='utf-8')
tok, rules = src.split('/* RULES */')
tok = tok.replace('/* TOKENS */', '').strip('\n')
A, M = ':root[data-theme="dark"]', ':root:not([data-theme="light"])'
css = ('  /* ===== V75: modo escuro a sério (ardósia + roxo muito escuro) ===== */\n'
       f'  {A} {{\n{tok}\n  }}\n' + rules.replace('DARK ', A + ' ').strip('\n') + '\n'
       '  @media (prefers-color-scheme: dark) {\n'
       f'  {M} {{\n{tok}\n  }}\n' + rules.replace('DARK ', M + ' ').strip('\n') + '\n  }\n')
rep('</style>', css + '</style>')
m = re.search(r"      \{id: 'hero74', ix: 'semana/resumo',", s); assert m
s = s[:m.start()] + ("      {id: 'escuro75', ix: 'semana/resumo', since: 'V75', sel: '#set-btn', t: 'Modo escuro novo', d: () => 'O modo escuro foi desenhado de raiz: fundo quase preto, cartões em cinzento-ardósia e o mais importante (o topo, o cartão da jornada, o placar) em roxo muito escuro. Escolhe-o em ⚙ › Tema › Escuro — ou deixa o telemóvel decidir sozinho à noite.'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V74';", "  var APP_VERSION = 'V75';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V75 aplicado')

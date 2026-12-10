"""V73 (10 dez 2026): o visual novo da proposta (https://claude.ai/artifact/TbejmXLwfSzzgTQRnWf55X), «topo A».
- Telemóvel: o topo é uma faixa roxa escura com a equipa (avatar B/M, nome, posição e pontos); tocar abre uma folha
  com as duas equipas e o estado de cada uma na jornada. Procurar, avisos e definições em botões redondos à direita.
  Sem título grande nem descrição em cada página (o conteúdo começa logo).
- Separadores: interruptor lilás com o escolhido em branco; os botões de dentro (V72) passam a pequenos de contorno.
- Letra Inter (texto) e Sora (títulos e números); cantos 14 px; mosaicos do Resumo em lilás.
- Resumo: «Quando jogam os teus» (dia, hora, jogo, quem joga e as camisolas). Duelo: roxo (Bruno) e verde-azulado (Marco).
Código: v73.js + v73.css. Uso (a partir da raiz, depois do patch72.py): python3 _build/patches/patch73.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('family=Barlow+Semi+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@500&family=IBM+Plex+Sans:wght@400;500;600&display=swap',
    'family=Barlow+Semi+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@500&family=IBM+Plex+Sans:wght@400;500;600&family=Inter:wght@400;500;600;700&family=Sora:wght@600;700&display=swap')
rep('</style>', (HERE / 'v73.css').read_text(encoding='utf-8') + '</style>')
rep('<section class="card duel-card" id="duelo-resumo" hidden></section>\n',
    '<section class="card games-card" id="games-card" hidden></section>\n<section class="card duel-card" id="duelo-resumo" hidden></section>\n')
# duelo: roxo (Bruno) e verde-azulado (Marco)
rep('  .duel-card, #duelo-resumo { --duel-b: #2E6FD2; --duel-m: #E07A1F; }', '  .duel-card, #duelo-resumo { --duel-b: #5B2C83; --duel-m: #0E8F8A; }')
rep('  #duelo-root { --duel-b: #2E6FD2; --duel-m: #E07A1F; }', '  #duelo-root { --duel-b: #5B2C83; --duel-m: #0E8F8A; }')
rep('.dp-side.bruno .dp-h { color: #2E6FD2; } .dp-side.marco .dp-h { color: #E07A1F; }', '.dp-side.bruno .dp-h { color: #5B2C83; } .dp-side.marco .dp-h { color: #0E8F8A; }')
rep('.dp-side.bruno .dp-pitch { box-shadow: inset 0 0 0 2px #2E6FD2; } .dp-side.marco .dp-pitch { box-shadow: inset 0 0 0 2px #E07A1F; }', '.dp-side.bruno .dp-pitch { box-shadow: inset 0 0 0 2px #5B2C83; } .dp-side.marco .dp-pitch { box-shadow: inset 0 0 0 2px #0E8F8A; }')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v73.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V71_READY !== 'undefined' && V71_READY) v71Refresh(); } catch (e) { console.error(e); }   // V71\n",
    "    try { if (typeof V71_READY !== 'undefined' && V71_READY) v71Refresh(); } catch (e) { console.error(e); }   // V71\n"
    "    try { if (typeof V73_READY !== 'undefined' && V73_READY) v73Refresh(); } catch (e) { console.error(e); }   // V73\n")
# tutorial: o gestor muda-se no topo (telemóvel) ou no menu lateral (computador); novo passo dos jogos
rep("{id: 'gestor', ix: 'semana/resumo', since: 'V13', sel: '#manager-switch',", "{id: 'gestor', ix: 'semana/resumo', since: 'V13', sel: '#topa-btn, #manager-switch',")
m = re.search(r"      \{id: 'sughero65', ix: 'semana/resumo',", s); assert m
s = s[:m.start()] + ("      {id: 'visual73', ix: 'semana/resumo', since: 'V73', sel: '#topa-btn, #manager-switch', t: 'Visual novo', d: () => 'A app mudou de cara: no telemóvel, o topo é a tua equipa — toca no nome para passar para a outra (vês logo o estado de cada uma nesta jornada). Procurar, avisos e definições ficam nos botões redondos ao lado. O roxo escuro marca o mais importante e o lilás o resto.'},\n"
                     "      {id: 'jogos73', ix: 'semana/resumo', since: 'V73', sel: '#games-card', t: 'Quando jogam os teus', d: () => 'Os jogos da jornada que têm jogadores teus, por ordem: dia, hora, quem joga e as camisolas. O capitão leva (C) e os do banco dizem «banco».'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V72';", "  var APP_VERSION = 'V73';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V73 aplicado')

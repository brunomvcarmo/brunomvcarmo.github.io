"""V70 (10 dez 2026): Duelo Bruno vs Marco e palpites da jornada.
- Rivais › Duelo (separador novo): o duelo da próxima jornada (pontos esperados, % de ganhar, quem só um tem), ao vivo
  durante a jornada, a época jornada a jornada; palpites (quem faz mais, capitão do outro, melhor jogador, os teus
  pontos), corrigidos sozinhos; classificação dos palpites.
- Resumo: cartão «⚔️ Duelo Bruno vs Marco» (#duelo-resumo).
- Nuvem: 'fpl-palpites' passa a ser guardado em todos os aparelhos ('mgr').
Código em duelo70.js + duelo70.css. Uso (a partir da raiz): python3 _build/patches/patch70.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'duelo70.css').read_text(encoding='utf-8') + '</style>')
# separador antigo (o V64 põe-no dentro do separador novo «Duelo»)
rep('        <button class="subtab" type="button" data-sub="vigiar">Vigiar rivais</button>\n',
    '        <button class="subtab" type="button" data-sub="vigiar">Vigiar rivais</button>\n'
    '        <button class="subtab" type="button" data-sub="duelo">Duelo</button>\n')
rep('      <div class="subview" data-sub="vigiar" hidden>\n',
    '      <div class="subview" data-sub="duelo" hidden>\n        <div class="stack" id="duelo-root"></div>\n      </div>\n'
    '      <div class="subview" data-sub="vigiar" hidden>\n')
rep("      ['adversario', 'Adversário', [['competicao/h2h', 'H2H'],",
    "      ['duelo', 'Duelo', [['competicao/duelo', 'Bruno vs Marco']]],\n      ['adversario', 'Adversário', [['competicao/h2h', 'H2H'],")
rep('{"v": "competicao", "s": "vigiar", "a": "Rivais", "n": "Vigiar rivais"',
    '{"v": "competicao", "s": "duelo", "a": "Rivais", "n": "Duelo", "syn": ["duelo", "bruno vs marco", "marco vs bruno", "palpites", "palpite", "apostas", "adivinhar", "desafio", "quem ganha", "classificação dos palpites"]}, '
    '{"v": "competicao", "s": "vigiar", "a": "Rivais", "n": "Vigiar rivais"')
rep("competicao: ['classificacao', 'liga']", "competicao: ['classificacao', 'duelo', 'liga']")
# nuvem
rep("'fpl-seen': 'comum', 'fpl-calib': 'comum', 'fpl-dgw-seen': 'comum'};",
    "'fpl-seen': 'comum', 'fpl-calib': 'comum', 'fpl-dgw-seen': 'comum', 'fpl-palpites': 'mgr'};")
# Resumo
rep('<div class="auto-line nw-line" id="news-line" hidden></div>\n',
    '<div class="auto-line nw-line" id="news-line" hidden></div>\n<section class="card duel-card" id="duelo-resumo" hidden></section>\n')
# o código (antes da navegação, depois de tudo o que usa)
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'duelo70.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
# redesenhar com o gestor e com dados novos
rep("    try { if (typeof LAB_READY !== 'undefined' && LAB_READY) labReset(); } catch (e) {}   // V62\n",
    "    try { if (typeof LAB_READY !== 'undefined' && LAB_READY) labReset(); } catch (e) {}   // V62\n"
    "    try { if (typeof DUELO_READY !== 'undefined' && DUELO_READY) duelRefresh(); } catch (e) {}   // V70\n")
rep("      if (r.ok) applyLive(await r.json());\n",
    "      if (r.ok) applyLive(await r.json());\n      try { if (typeof DUELO_READY !== 'undefined' && DUELO_READY) duelRefresh(); } catch (e) {}   // V70\n")
rep("      RIVF.data = await r.json();\n",
    "      RIVF.data = await r.json();\n      try { if (typeof DUELO_READY !== 'undefined' && DUELO_READY) duelRefresh(); } catch (e) {}   // V70\n")
rep("      AV.d = d; renderAoVivo();\n",
    "      AV.d = d; renderAoVivo();\n      try { if (typeof DUELO_READY !== 'undefined' && DUELO_READY) duelRefresh(); } catch (e) {}   // V70\n")
# tutorial e versão
rep("      {id: 'classif', ix: 'competicao/classificacao', since: 'V22',",
    "      {id: 'duelo70', ix: 'competicao/duelo', since: 'V70', sel: '#duelo-root .duel-card', t: 'Duelo Bruno vs Marco', d: () => 'Tu contra o outro gestor da família, jornada a jornada: os pontos esperados e a probabilidade de cada um ganhar antes do deadline, o resultado ao vivo durante a jornada, os jogadores que decidem o duelo e quem ganhou mais vezes na época. Também está num cartão no Resumo.'},\n"
    "      {id: 'palpites70', ix: 'competicao/duelo', since: 'V70', sel: '#duelo-root', t: 'Palpites da jornada', d: () => 'Antes de cada deadline, quatro palpites: quem faz mais pontos, o capitão do outro, o melhor jogador da jornada e quantos pontos vais fazer. Guardam-se sozinhos (e na nuvem, com o código do gestor); os do outro só aparecem depois do deadline. Quando a jornada acaba a app corrige-os com os dados oficiais e soma a classificação dos palpites (máximo 11 pontos por jornada).'},\n"
    "      {id: 'classif', ix: 'competicao/classificacao', since: 'V22',")
rep("  var APP_VERSION = 'V69';", "  var APP_VERSION = 'V70';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V70 aplicado')

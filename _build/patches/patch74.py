"""V74 (10 dez 2026): mais interativa.
1. Cartão roxo da jornada: barra de progresso (troca · capitão · chip), «Confirmar <capitão> (C)» e, depois do
   deadline, os pontos ao vivo (capitão, quantos faltam jogar).
2. Tocar num jogador abre uma folha curta (próximo jogo, preço, pontos esperados com contexto; Trocar, Capitão,
   Mudar no onze, Comparar); «Ver mais» abre a ficha completa.
3. Números com contexto («o melhor do teu plantel») e setas ▲▼ do que mudou desde ontem (fotografia diária por aparelho).
5. Rivais › Classificação: placar do H2H da jornada com % de ganhar e barra de distância para ti em cada gestor.
6. Telemóvel: deslizar para o lado muda de separador; puxar para baixo no topo atualiza os dados.
7. Onze: arrastar jogadores entre o banco e os titulares (regras de formação), guardado por gestor e jornada.
8. Jogadores › Pesquisa › Pontos esperados: tabela de todos os jogadores por jornada (J15-J19 e total).
Código: v74.js + v74.css. Uso (a partir da raiz, depois do patch73.py): python3 _build/patches/patch74.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v74.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v74.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V73_READY !== 'undefined' && V73_READY) v73Refresh(); } catch (e) { console.error(e); }   // V73\n",
    "    try { if (typeof V73_READY !== 'undefined' && V73_READY) v73Refresh(); } catch (e) { console.error(e); }   // V73\n"
    "    try { if (typeof V74_READY !== 'undefined' && V74_READY) v74Refresh(); } catch (e) { console.error(e); }   // V74\n")
# nuvem: capitão/chip confirmados e o onze escolhido valem em todos os aparelhos
rep("'fpl-dgw-seen': 'comum', 'fpl-palpites': 'mgr'};", "'fpl-dgw-seen': 'comum', 'fpl-palpites': 'mgr', 'fpl-confirma': 'mgr', 'fpl-onze': 'mgr'};")
# tabela de pontos esperados: uma parte nova no separador Pesquisa
rep('      <div class="subview" data-sub="pesquisa">\n',
    '      <div class="subview" data-sub="eptab" hidden>\n        <section class="card ept-card" id="ept-root"></section>\n      </div>\n      <div class="subview" data-sub="pesquisa">\n')
rep("[['mercado/pesquisa', 'Pesquisa'], ['mercado/forma', 'Em forma'],", "[['mercado/pesquisa', 'Pesquisa'], ['mercado/eptab', 'Pontos esperados por jornada'], ['mercado/forma', 'Em forma'],")
rep("[['Todos', ['mercado/pesquisa']], ['Em forma', ['mercado/forma']],", "[['Todos', ['mercado/pesquisa']], ['Pontos esperados', ['mercado/eptab']], ['Em forma', ['mercado/forma']],")
rep('{"v": "mercado", "s": "pesquisa", "a": "Jogadores", "n": "Pesquisa", "syn": ["pesquisa", "procurar jogador", "jogadores", "filtros"]}',
    '{"v": "mercado", "s": "pesquisa", "a": "Jogadores", "n": "Pesquisa", "syn": ["pesquisa", "procurar jogador", "jogadores", "filtros"]}, '
    '{"v": "mercado", "s": "eptab", "a": "Jogadores", "n": "Pontos esperados por jornada", "syn": ["pontos esperados", "tabela de pontos", "melhores da semana", "melhores da jornada", "quem tem mais pontos", "ranking", "xp", "previsão de pontos"]}')
# tutorial
rep("t: 'Ficha do jogador', d: () => `Toca no nome de qualquer jogador (ex.: ${tutSafe(() => tutXi().cap.name, 'o capitão')}) para abrires a ficha: pontos, jogos, preço e o que dizem os sites.`},",
    "t: 'Ficha do jogador', d: () => `Toca em qualquer jogador (ex.: ${tutSafe(() => tutXi().cap.name, 'o capitão')}): abre uma folha curta com o próximo jogo, o preço e os pontos esperados, e os botões Trocar, Capitão e Comparar. «Ver mais» abre a ficha completa: pontos, jogos e o que dizem os sites.`},")
m = re.search(r"      \{id: 'visual73', ix: 'semana/resumo',", s); assert m
s = s[:m.start()] + (
    "      {id: 'hero74', ix: 'semana/resumo', since: 'V74', sel: '#sug-hero', t: 'A tua jornada, passo a passo', d: () => 'O cartão roxo mostra o que já está feito nesta jornada (troca, capitão, chip) numa barra. «Confirmar … (C)» marca o capitão como escolhido (lembra-te de o pôr também no site da FPL). Depois do deadline, o mesmo cartão mostra os teus pontos ao vivo e quantos jogadores faltam jogar.'},\n"
    "      {id: 'setas74', ix: 'semana/resumo', since: 'V74', sel: '#topa-btn, #manager-switch', t: 'O que mudou desde ontem', d: () => 'As setinhas ▲▼ mostram o que mudou desde o dia anterior neste aparelho: a tua posição na liga, os preços e os pontos esperados (no campo, na folha do jogador e na tabela). Alguns números trazem contexto, como «o melhor do teu plantel».'},\n"
    "      {id: 'arrastar74', ix: 'semana/onze', since: 'V74', sel: '#pitch-root', t: 'Arrastar jogadores', d: () => 'Arrasta um jogador do banco para cima de um titular para os trocar (no telemóvel, carrega uns instantes e depois arrasta; ou toca no jogador › «Mudar no onze»). A app só deixa formações válidas e mostra os pontos esperados do teu onze contra o dela. «Repor o onze da app» desfaz.'},\n"
    "      {id: 'placar74', ix: 'competicao/classificacao', since: 'V74', sel: '#v74-placar, #liga-standings-body', t: 'Placar do H2H e distâncias', d: () => 'No topo, o teu jogo H2H da jornada como um placar, com a probabilidade de ganhar (ao vivo durante a jornada). Na classificação, cada gestor tem uma barrinha com a distância para ti: roxo à tua frente, verde-azulado atrás.'},\n"
    "      {id: 'eptab74', ix: 'mercado/eptab', since: 'V74', sel: '#ept-root', t: 'Pontos esperados por jornada', d: () => 'Uma tabela com todos os jogadores: escolhe a jornada (ou o total das próximas 5) e a posição, e vês quem tem mais pontos esperados. No topo, o melhor da jornada e o melhor de cada posição; os teus vêm marcados.'},\n"
    "      {id: 'gestos74', ix: 'semana/resumo', since: 'V74', sel: '.view:not([hidden]) > .subtabs', t: 'Deslizar e puxar', d: () => 'No telemóvel, desliza o dedo para o lado para passar ao separador seguinte (Resumo → Onze → Transferências…). No topo de uma página, puxa para baixo para atualizar os dados — diz há quanto tempo foram atualizados.'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V73';", "  var APP_VERSION = 'V74';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V74 aplicado')

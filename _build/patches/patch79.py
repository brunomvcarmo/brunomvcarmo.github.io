"""V79 (11 dez 2026): ideias 1, 2, 4 e 9 (pedido: «Faz 1 2 4 e 9»).
1. Cada informação num só sítio: Transferências mostram só a troca (capitão e chip no Resumo); os 4 mosaicos do Resumo
   passam a uma faixa de atalhos; os 3 mosaicos da Classificação passam a uma linha.
2. Menos linhas antes do conteúdo: ☆ ao lado dos separadores; «Com a troca / Atual» dentro do cartão do campo.
4. Os mesmos nomes em todo o lado: «Esta semana» → «Esta jornada»; o separador dos Jogos «Esta jornada» → «Jogos da
   jornada»; as partes aparecem na pesquisa com o nome que têm no ecrã (o antigo fica como sinónimo).
9. Computador: largura máxima e as folhas do jogador e do gestor abrem como painel à direita.
Código: v79.js + v79.css. Uso (a partir da raiz, depois do patch78.py): python3 _build/patches/patch79.py"""
import re, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100])
    s = s.replace(a, b)


rep('</style>', (HERE / 'v79.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v79.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V78_READY !== 'undefined' && V78_READY) v78Refresh(); } catch (e) { console.error(e); }   // V78\n",
    "    try { if (typeof V78_READY !== 'undefined' && V78_READY) v78Refresh(); } catch (e) { console.error(e); }   // V78\n"
    "    try { if (typeof V79_READY !== 'undefined' && V79_READY) v79Refresh(); } catch (e) { console.error(e); }   // V79\n")
# 4. nomes
rep('<button class="nav-item" data-view="semana" type="button">Esta semana ', '<button class="nav-item" data-view="semana" type="button">Esta jornada ')
rep('<section class="view" data-view="semana" data-title="Esta semana">', '<section class="view" data-view="semana" data-title="Esta jornada">')
rep('<h1>Esta semana</h1>', '<h1>Esta jornada</h1>')
rep('<div class="subtabs" role="tablist" aria-label="Esta semana">', '<div class="subtabs" role="tablist" aria-label="Esta jornada">')
rep("const SHORT_LBL = {semana: 'Esta semana',", "const SHORT_LBL = {semana: 'Esta jornada',")
rep("{id: 'semana', t: 'Esta semana', steps: [", "{id: 'semana', t: 'Esta jornada', steps: [")
rep("`Esta semana (o que fazer),", "`Esta jornada (o que fazer),")
rep("'Só o essencial: Esta semana,", "'Só o essencial: Esta jornada,")
s = s.replace('Esta semana ›', 'Esta jornada ›')
rep("['jornada', 'Esta jornada', [['jogos/jornada', 'Jogos da jornada']", "['jornada', 'Jogos da jornada', [['jogos/jornada', 'Jogos da jornada']")
rep("'A troca desta semana'", "'A troca desta jornada'", 2)
rep("'Sem mais trocas esta semana'", "'Sem mais trocas nesta jornada'")
rep("'Nenhum esta semana'", "'Nenhum nesta jornada'")
for name in ('APP_AREAS', 'APP_INDEX'):
    m = re.search(r'const ' + name + r' = (\[.*?\]);\n', s)
    L = json.loads(m.group(1))
    for it in L:
        if it.get('a') == 'Esta semana': it['a'] = 'Esta jornada'
        if it.get('v') == 'semana' and it.get('n') == 'Esta semana': it['n'] = 'Esta jornada'
        if name == 'APP_INDEX' and it.get('v') == 'jogos' and it.get('s') == 'jornada' and 'esta jornada' not in it.get('syn', []): it['syn'] = it.get('syn', []) + ['esta jornada']
        if name == 'APP_AREAS' and it.get('v') == 'semana': it['n'] = 'Esta jornada'; it.setdefault('syn', [])
    s = s[:m.start(1)] + json.dumps(L, ensure_ascii=False) + s[m.end(1):]
# na pesquisa, cada parte com o nome que tem no ecrã (o antigo fica como sinónimo)
rep("parts.slice(1).forEach(([k]) => { const e = APP_INDEX.find(x => plain(x) && x.v + '/' + x.s === k); if (e) out.push(Object.assign({}, e, {a: aName(v) + ' › ' + n})); });",
    "parts.slice(1).forEach(([k, pn]) => { const e = APP_INDEX.find(x => plain(x) && x.v + '/' + x.s === k); if (e) out.push(Object.assign({}, e, {a: aName(v) + ' › ' + n, n: pn || e.n, syn: [...new Set([...(e.syn || []), String(e.n || '').toLowerCase()])]})); });")
# tutorial
m = re.search(r"      \{id: 'gestor78', ix: 'competicao/classificacao',", s); assert m
s = s[:m.start()] + (
    "      {id: 'arruma79', ix: 'semana/resumo', since: 'V79', sel: '#overview-kpis-bruno, #overview-kpis-marco, #sug-hero', t: 'Cada coisa no seu sítio', d: () => 'A área «Esta semana» passou a chamar-se «Esta jornada», e os nomes são os mesmos no menu, nos títulos e na pesquisa. Os números da época estão numa faixa: toca num (pontos, posição, última jornada, H2H) e vais à página dele. Nas Transferências o cartão roxo mostra só a troca; o capitão e a chip ficam aqui. A ☆ para guardar um separador está ao lado dos separadores.'},\n"
    "      {id: 'painel79', ix: 'competicao/classificacao', since: 'V79', sel: '#liga-standings-body', t: 'No computador, painel ao lado', d: () => 'No computador, a ficha curta de um jogador e a equipa de um gestor abrem num painel à direita, ao lado da página: podes tocar noutro jogador ou gestor sem o fechar. O conteúdo tem uma largura máxima para não se esticar nos ecrãs grandes.'},\n") + s[m.start():]
rep("<span><b>Arrasta</b> um jogador do banco para cima de um titular (no telemóvel: carrega uns instantes e arrasta).</span>", "<span>✋ <b>Carrega e arrasta</b> um jogador para o trocar.</span>")
rep("  var APP_VERSION = 'V78';", "  var APP_VERSION = 'V79';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V79 aplicado')

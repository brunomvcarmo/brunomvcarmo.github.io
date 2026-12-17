"""V89 (17 dez 2026): simplificar e linguagem (/impeccable critique, parte 2 de 4).

- Notícias oficiais da FPL em português («Illness - 75% chance of playing» → «Doença — 75% de jogar»): `newsPt`.
- Glossário com todas as palavras difíceis nas Regras e fontes; «fixture tickers» → «tabelas de dificuldade»;
  «EO» → «posse efetiva»; «hits» → «por trocas a mais» no Ao vivo.
- Verde-azulado só para o Marco (pontos do Acerto, legenda do duelo, rivais em cinzento no Frente a frente e na
  Classificação).
- Cartão da jornada: a alternativa numa linha (o porquê completo fica nas Transferências) com o aviso de preço;
  «1 de 3 feito» / «Pronto ✓» na barra; «Voltar a …» depois de um atalho que muda de separador.
- Telemóvel: «fecha em 2 d 9 h» no topo; separadores e partes em duas linhas (nada escondido fora do ecrã);
  Classificação com uma linha por gestor; campos lado a lado um por baixo do outro; Pesquisa compacta.
- «semana» → «jornada»; Ao vivo no passado quando a jornada acaba; Chips e Acerto com a resposta primeiro;
  botões das partes sem repetir o nome do separador («Tabela», «Experiências»); «Marcar» em vez do 2.º «Comparar».

Uso (a partir da raiz, depois do patch88.py): python3 _build/patches/patch89.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = ROOT / 'index.html'
s = H.read_text(encoding='utf-8')
assert 'V89 (17 dez 2026): simplificar' not in s, 'o patch89 já foi aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140])
    s = s.replace(a, b)


# ---------- notícias da FPL em português ----------
rep("${p.news ? ' — ' + p.news : ''}", "${p.news ? ' — ' + newsPt(p.news) : ''}")
rep("const newsAttr = fp.news ? ` title=\"${fp.news.replace(", "const newsAttr = fp.news ? ` title=\"${newsPt(fp.news).replace(")
rep("title=\"${(p.news || '').replace(/\"/g, '&quot;')}\"", "title=\"${newsPt(p.news || '').replace(/\"/g, '&quot;')}\"", 2)
rep("Notícia oficial da FPL: ${p.news}", "Notícia oficial da FPL: ${newsPt(p.news)}")
rep("${p.news ? ` — ${p.news}` : ''}", "${p.news ? ` — ${newsPt(p.news)}` : ''}", 2)
rep("note: p.news || (STATUS_TXT", "note: newsPt(p.news) || (STATUS_TXT")
rep("txt = p.news || (STATUS_TXT", "txt = newsPt(p.news) || (STATUS_TXT")
rep("${nwEsc(p.news)}", "${nwEsc(newsPt(p.news))}")

# ---------- palavras difíceis ----------
for a, b in [('segundo os fixture tickers', 'segundo as tabelas de dificuldade'), ('dos fixture tickers', 'das tabelas de dificuldade'),
             ('nos fixture tickers', 'nas tabelas de dificuldade'), ('fixture tickers', 'tabelas de dificuldade')]:
    s = s.replace(a, b)
rep('· EO na liga <button type="button" class="qb', '· posse efetiva na liga <button type="button" class="qb')
rep('aria-label="O que é o EO?"', 'aria-label="O que é a posse efetiva?"')
rep('style="margin-top:2px">EO na liga ${eoTxt(r.cap.id)}', 'style="margin-top:2px">posse efetiva na liga ${eoTxt(r.cap.id)}')
rep('<div class="l" style="margin-top:2px">EO ${eoTxt(p.id)}', '<div class="l" style="margin-top:2px">posse efetiva ${eoTxt(p.id)}')
rep("${eo ? ` · EO ${Math.round(eo.eo * 100)}%` : ''}", "${eo ? ` · posse efetiva ${Math.round(eo.eo * 100)}%` : ''}")
rep("· liga ${p.lown || 0}% · EO ${eoTxt(p.id)}`", "· liga ${p.lown || 0}% · posse efetiva ${eoTxt(p.id)}`")
rep('(EO abaixo de 15%)', '(posse efetiva abaixo de 15%)')
rep('(EO de 30% ou mais)', '(posse efetiva de 30% ou mais)')
rep("note: `EO na liga ${labPct(E.diffs[i].e.eo)}", "note: `posse efetiva na liga ${labPct(E.diffs[i].e.eo)}")
rep("note: `EO na liga ${labPct(E.threats[i].e.eo)}", "note: `posse efetiva na liga ${labPct(E.threats[i].e.eo)}")
rep("${pctR(pAtLeast(cap, 0, 10))} de fazer 10+</span>", "${pctR(pAtLeast(cap, 0, 10))} de fazer 10 ou mais</span>")
rep("−${t.cost} hits", "−${t.cost} por trocas a mais")
rep("−${ot.cost} hits", "−${ot.cost} por trocas a mais")

# ---------- verde-azulado só para o Marco ----------
rep("fill=\"${r.mgr === 'marco' ? '#E08A00' : 'var(--accent)'}\"", "fill=\"${r.mgr === 'marco' ? '#0E8F8A' : 'var(--accent)'}\"")
rep('(roxo Bruno, laranja Marco)', '(roxo Bruno, verde-azulado Marco)')
rep('Azul: ganhou o Bruno · laranja: ganhou o Marco · cinzento: empate.', 'Roxo: ganhou o Bruno · verde-azulado: ganhou o Marco · cinzento: empate.')

# ---------- Pesquisa: o 2.º «Comparar» passa a «Marcar» ----------
rep('aria-label="Comparar ${p.name}"> Comparar</label>', 'aria-label="Marcar ${p.name} para comparar"> Marcar</label>')

# ---------- barra do cartão da jornada com texto ----------
rep('<div class="v74-prog" role="group" aria-label="Esta jornada: ${nOk} de ${steps.length} feitos">',
    '<div class="v74-prog" role="group" aria-label="Esta jornada: ${nOk} de ${steps.length} feitos"><div class="v89-pl">${nOk === steps.length ? `<b>Pronto ✓</b> está tudo feito para a J${g}` : `<b>${nOk} de ${steps.length}</b> feitos`}</div>')

# ---------- semana → jornada ----------
for a, b, n in [('Usar algum chip esta semana?', 'Usar algum chip nesta jornada?', 1), ("'O que fazer esta semana'", "'O que fazer nesta jornada'", 1),
                ('<b>Nenhum chip esta semana.</b>', '<b>Nenhum chip nesta jornada.</b>', 1), ("'nenhum esta semana'", "'nenhum nesta jornada'", 1),
                ('Sem mudanças recomendadas esta semana', 'Sem mudanças recomendadas nesta jornada', 1),
                ("'A explicação completa da semana'", "'A explicação completa da jornada'", 1), ("'Projeções e opiniões da semana'", "'Projeções e opiniões da jornada'", 1),
                ('Notícias da semana: <b>', 'Notícias da jornada: <b>', 1), ('Nenhuma notícia desta semana', 'Nenhuma notícia desta jornada', 1),
                ("t: 'A sugestão da semana'", "t: 'A sugestão da jornada'", 1), ('Sem chip esta semana', 'Sem chip nesta jornada', 1),
                ('nenhum chip esta semana', 'nenhum chip nesta jornada', 1), ('o mais comprado da semana que lhe', 'o mais comprado da jornada que lhe', 6),
                ('mercado da semana', 'mercado da jornada', 1), ('mais comprado da semana)', 'mais comprado da jornada)', 1)]:
    rep(a, b, n)

# ---------- Ao vivo: no passado quando a jornada acaba ----------
rep("${lead > 0 ? `Estás a ganhar por <b>${lead}</b>.` : lead < 0 ? `Estás a perder por <b>${-lead}</b>.` : 'Estão empatados.'}",
    "${AV.d.finished ? (lead > 0 ? `Ganhaste por <b>${lead}</b>.` : lead < 0 ? `Perdeste por <b>${-lead}</b>.` : 'Empataram.') : lead > 0 ? `Estás a ganhar por <b>${lead}</b>.` : lead < 0 ? `Estás a perder por <b>${-lead}</b>.` : 'Estão empatados.'}")
rep('<h2>Classificação H2H se acabasse agora</h2>', '<h2>${AV.d.finished ? `Classificação H2H depois da J${ev}` : \'Classificação H2H se acabasse agora\'}</h2>')

# ---------- Acerto: veredicto primeiro; sem «V53» no título ----------
rep("<h2>J${entry.gw} · ${entry.model.split(' (')[0]}</h2><p class=\"prose\">À espera dos pontos reais", "<h2>J${entry.gw} · previsão guardada</h2><p class=\"prose\">À espera dos pontos reais")
rep("""        <div class="kpis" style="margin:6px 0 12px">
          <div class="kpi"><div class="label">Erro médio</div>""",
    """        ${typeof V89_READY !== 'undefined' && V89_READY ? `<p class="prose v89-verd">${v89Verdict(E)}</p>` : ''}
        <div class="kpis" style="margin:6px 0 12px">
          <div class="kpi"><div class="label">Erro médio</div>""")

# ---------- botões das partes sem repetir o nome do separador ----------
rep("[['Classificação', ['competicao/classificacao']], ['Jornada esperada'", "[['Tabela', ['competicao/classificacao']], ['Jornada esperada'")
rep("[['Laboratório', ['mercado/lab']], ['Equipa ideal', ['mercado/ideal']]]", "[['Experiências', ['mercado/lab']], ['Equipa ideal', ['mercado/ideal']]]")

# ---------- CSS e JS ----------
CSS = (HERE / 'v89.css').read_text(encoding='utf-8')
CSS += """.v89-pl { font-size: 13px; margin-bottom: 6px; }
:root[data-theme="dark"] .v89-pl { color: #E6DAF6; }
"""
rep('</style>', CSS + '</style>')
JS = (HERE / 'v89.js').read_text(encoding='utf-8')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, JS.lstrip('\n') + NAV)

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'confianca88', ", s); assert m
s = s[:m.start()] + ("      {id: 'simples89', ix: 'semana/resumo', since: 'V89', sel: '#sug-hero', t: 'Mais simples de ler', d: () => 'As notícias da FPL aparecem em português e há um glossário nas Regras e fontes. Depois de um atalho para outro separador, «‹ Voltar» leva-te de volta. No telemóvel, o topo diz quanto falta para o deadline, os separadores ficam todos à vista e a Classificação tem uma linha por gestor.'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V89';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V89 aplicado (antes: V' + v.group(1) + ')')

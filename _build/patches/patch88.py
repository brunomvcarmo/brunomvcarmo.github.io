"""V88 (17 dez 2026): confiança (/impeccable critique, os graves).

- Um só número de pontos esperados para cada equipa (o da Jornada esperada, com a equipa que a app sugere para o
  Bruno e o Marco): topo, Onze, placar do H2H, Frente a frente, Capitão para o H2H, Duelo e Acerto passam a bater.
- O Onze, com Wildcard/Free Hit, mostra a equipa do chip («Com o Wildcard»); sem troca nem chip o botão some.
- Cartão da jornada: «faltam 2 d 9 h» ao lado do deadline (vermelho nas últimas 24 h) e, com Wildcard/Free Hit,
  a lista das trocas a fazer no site (sai → entra, com preços e o banco no fim), que se pode ir marcando.
- Aviso no topo quando os dados frescos (live.json, rivals.json, aovivo.json) não chegam, com «Tentar de novo».
- Acerto: deixa de mostrar o ≈61 do modelo antigo; usa os pontos esperados que a app mostrava antes do deadline
  (lab/advice.json → eps, tirados pelo lab.py conselho).
- Textos sem palavras de programador (API, GitHub, browser, «Modelo V53…»).

Uso (a partir da raiz, depois do patch87.py): python3 _build/patches/patch88.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = ROOT / 'index.html'
s = H.read_text(encoding='utf-8')
assert 'V88 (17 dez 2026): confiança' not in s, 'o patch88 já foi aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140])
    s = s.replace(a, b)


# ---------- dados que não chegaram (F3) ----------
rep("""      if (r.ok) applyLive(await r.json());
      try { if (typeof DUELO_READY !== 'undefined' && DUELO_READY) duelRefresh(); } catch (e) {}   // V70
    } catch (e) { /* sem live.json: fica tudo como no ficheiro */ }""",
    """      if (r.ok) { applyLive(await r.json()); v88Ok('live'); } else v88Fail('live');
      try { if (typeof DUELO_READY !== 'undefined' && DUELO_READY) duelRefresh(); } catch (e) {}   // V70
    } catch (e) { v88Fail('live'); /* sem live.json: fica tudo como no ficheiro */ }""")
rep("""      const r = await fetch('rivals.json?t=' + Date.now(), {cache: 'no-store'});
      if (!r.ok) return;
      RIVF.data = await r.json();""",
    """      const r = await fetch('rivals.json?t=' + Date.now(), {cache: 'no-store'});
      if (!r.ok) { v88Fail('rivals'); return; }
      RIVF.data = await r.json(); v88Ok('rivals');""")
rep("    } catch (e) { /* sem rivals.json: capitão pela regra da app */ }",
    "    } catch (e) { v88Fail('rivals'); /* sem rivals.json: capitão pela regra da app */ }")
rep("""      const r = await fetch('aovivo.json?t=' + Date.now(), {cache: 'no-store'});
      if (!r.ok) return;
      const d = await r.json();""",
    """      const r = await fetch('aovivo.json?t=' + Date.now(), {cache: 'no-store'});
      if (!r.ok) { v88Fail('aovivo'); return; }
      const d = await r.json(); v88Ok('aovivo');""")
rep('    } catch (e) { /* sem aovivo.json: fica a mensagem "sem dados" */ }',
    '    } catch (e) { v88Fail(\'aovivo\'); /* sem aovivo.json: fica a mensagem "sem dados" */ }')

# ---------- um só número (F1) ----------
# Jornada esperada: a coluna da jornada é o número da equipa (o mesmo do topo), as simulações só dão as posições
rep("""      const byG = T.slice().sort((a, b) => b.mean - a.mean), byT = T.slice().sort((a, b) => a.expTRank - b.expTRank);
      T.forEach(t => { t.gRank = byG.indexOf(t) + 1; t.tRank = byT.indexOf(t) + 1; t.gw = t.mean; });""",
    """      const byG = T.slice().sort((a, b) => b.ep - a.ep), byT = T.slice().sort((a, b) => a.expTRank - b.expTRank);
      T.forEach(t => { t.gRank = byG.indexOf(t) + 1; t.tRank = byT.indexOf(t) + 1; t.gw = t.ep; });""")
rep("t.xi.map(p => p.id).join('.') + ':' + t.cap.id + ':' + t.now",
    "t.xi.map(p => p.id).join('.') + ':' + t.cap.id + ':' + t.bench.map(p => p.id).join('.') + ':' + t.now")
rep("'Com o plantel atual de cada um (onze e capitão prováveis; as trocas desta jornada ainda não se sabem)'",
    "'Com o plantel atual de cada um (onze e capitão prováveis; as trocas desta jornada ainda não se sabem); o Bruno e o Marco com a equipa que a app sugere'")
# placar do H2H
rep("""      let D = null; try { D = capH2HData(); } catch (e) { D = null; }
      if (!D) { el.hidden = true; return; }
      const r = D.res[D.best][D.likely];
      a = f1(D.myMean + epAt(D.myCaps[D.best], 0)); b = f1(D.opMean + epAt(D.oppCaps[D.likely].p, 0)); eye = `H2H · J${g} · pontos esperados`;
      below = `<div class="winbar">""",
    """      const r = v88Vs(CMP_ENTRY[m], oe);
      if (!r || r.pw == null) { el.hidden = true; return; }
      a = f1(r.a); b = f1(r.b); eye = `H2H · J${g} · pontos esperados`;
      below = `<div class="winbar">""")
# Frente a frente: o rival com o capitão provável (o mesmo da Jornada esperada) e a % das mesmas simulações
rep("const sqB = [...O.s, ...O.b].map(id => FULL_POOL_BY_ID[id]).filter(Boolean), XB = v74PX(sqB, 0);",
    "const sqB = [...O.s, ...O.b].map(id => FULL_POOL_BY_ID[id]).filter(Boolean), XB = v88X(v88T(oe)) || v74PX(sqB, 0);")
rep("      pw = V76.cache[key] || null;",
    "      const q88 = v88Vs(me, oe); pw = q88 && q88.pw != null ? q88 : (V76.cache[key] || null);")
rep("if (!V76.cache[key]) { try { const T = X =>", "if (!V76.cache[key] && !(v88T(me) && v88T(me).sim)) { try { const T = X =>")
# Capitão para o H2H
rep("""    const mv = (SUGGESTED_MOVES[mgr] || {transfers: []}).transfers;
    const mySq = applyMoves(squadOf(mgr).filter(Boolean), mv);
    const myXi = pickXi(mySq, 0).xi;""",
    """    const v8 = v88T(CMP_ENTRY[mgr]), S8 = v88Squad(mgr), mv = S8.mv;
    const mySq = S8.team;
    const myXi = v8 ? v8.X.xi : pickXi(mySq, 0).xi;""")
rep("""    const myCaps = byEp(myXi).slice(0, 4);
    const oppCapsRaw = [""",
    """    const myCaps = byEp(myXi).slice(0, 4);
    if (v8 && myXi.includes(v8.cap) && !myCaps.includes(v8.cap)) myCaps[3] = v8.cap;
    const oppCapsRaw = [""")
rep("    if (usePred) { const C = rivfCaps(oe, oppXi); if (C.src === 'modelo') oppCaps = C.caps.map(c => ({p: c.cap, w: c.w, why: 'previsão do modelo'})); }",
    "    try { const C = rivfCaps(oe, oppXi); if (C && C.caps && C.caps.length) oppCaps = C.caps.map(c => ({p: c.cap, w: c.w, why: C.src === 'modelo' ? 'previsão do modelo' : (c.why || 'regra da app')})); } catch (e) {}")
rep("    const score = i => oppCaps.reduce((s, oc, j) => s + oc.w * (res[i][j].pw + res[i][j].pd / 2), 0);",
    "    const score = i => oppCaps.reduce((s, oc, j) => s + oc.w * res[i][j].pw, 0);")
rep("    return {mgr, oe, O, myXi, oppXi, myCaps, oppCaps, res, margins, best, likely, score, shared, myMean: mySumAcc / CAP.n, opMean: opSumAcc / CAP.n, mv};",
    """    const ep8 = p => epAt(p, 0), v8o = v88T(oe);
    return {mgr, oe, O, myXi, oppXi, myCaps, oppCaps, res, margins, best, likely, score, shared, myMean: mySumAcc / CAP.n, opMean: opSumAcc / CAP.n, mv, sq: mySq,
      myBase: myXi.reduce((s, p) => s + ep8(p), 0), opBase: oppXi.reduce((s, p) => s + ep8(p), 0), hits: v8 ? v8.hit : 0, v8, v8o: usePred ? null : v8o, pred: !!usePred};""")
rep("""    const r = res[best][likely];
    const mb = myCaps[best], oc = oppCaps[likely];
    const myExp = D.myMean + epAt(mb, 0), opExp = D.opMean + epAt(oc.p, 0);""",
    """    let r = res[best][likely];
    const mb = myCaps[best], oc = oppCaps[likely];
    let myExp = D.myBase + epAt(mb, 0) - D.hits, opExp = D.opBase + epAt(oc.p, 0);
    if (D.v8 && D.v8o && mb.id === D.v8.cap.id && oc.p.id === D.v8o.cap.id) { myExp = D.v8.ep; opExp = D.v8o.ep; const q = v88VsT(D.v8, D.v8o); if (q) r = Object.assign({}, r, q); }""")
rep("${me} vs ${O.tn} (${O.m}) · ${D.mv.length ? 'com a troca sugerida' : 'plantel atual'} ·",
    "${me} vs ${O.tn} (${O.m}) · ${v88What(D.mgr)} ·")
rep("Probabilidade de ganhares (empate conta metade) para cada par de capitães.",
    "Probabilidade de ganhares para cada par de capitães.")
rep("${oppCaps.map((c, j) => { const x = res[i][j], p = x.pw + x.pd / 2; return",
    "${oppCaps.map((c, j) => { const x = res[i][j], p = i === best && j === likely ? r.pw : x.pw; return")
rep("const mySq = applyMoves(squadOf(D.mgr).filter(Boolean), D.mv || []), MX = pickXi(mySq, 0);",
    "const mySq = D.sq || applyMoves(squadOf(D.mgr).filter(Boolean), D.mv || []), MX = pickXi(mySq, 0);")
# Duelo
rep("Pontos esperados com os plantéis de agora; muda se alguém fizer trocas", "Pontos esperados com a equipa que a app sugere a cada um; muda se fizerem outra coisa")
# Onze com a equipa do chip
rep("    const squad = mode === 'sug' ? applyMoves(cur, mv.transfers) : cur;\n    const gi = 0, gw = HZ[0];",
    "    const squad = mode === 'sug' ? v88Squad(mgr).team : cur;\n    const gi = 0, gw = HZ[0];")
# cartão da jornada: o ganho do Wildcard/Free Hit com a mesma conta do topo
rep("<span class=\"sh-big\">≈${sgn(xiValueW(fh, 0) - xiValueW(sq, 0))}</span>", "<span class=\"sh-big\">≈${sgn(v88Gain(mgr))}</span>")
rep('<div class="sh-eye">A sugestão da app para a J${GW_META.next} · deadline ${GW_META.deadlineLabel}</div>',
    '<div class="sh-eye">A sugestão da app para a J${GW_META.next} · fecha ${GW_META.deadlineLabel}</div>')

# ---------- Acerto: sem o ≈61 do modelo antigo ----------
rep("""          <h2>Jornada ${entry.gw}: previsão guardada</h2>
          <div class="card-sub">Modelo ${entry.model}</div>
          <p class="prose">Para o onze e o capitão atuais, o modelo prevê <b>≈ ${Math.round(predTeam)} pontos</b>. Fica registado aqui para comparar com o resultado real quando a jornada fechar.</p>""",
    """          <h2>Jornada ${entry.gw}: previsão guardada</h2>
          <p class="prose">A app espera <b>≈${f1((typeof V88_READY !== 'undefined' && V88_READY ? v88MeEp(mgr) : null) ?? predTeam)} pontos</b> para a equipa que te sugere (o mesmo número do topo e do Onze). Quando a jornada fechar, aparece aqui ao lado dos pontos reais.</p>""")
rep("""        <h2>Jornada ${entry.gw}: previsto vs. real</h2>
        <div class="card-sub">Modelo ${entry.model}</div>""",
    """        <h2>Jornada ${entry.gw}: previsto vs. real</h2>
        <div class="card-sub">${entry.v88 ? 'Pontos esperados que a app mostrava antes do deadline' : 'Pontos esperados do modelo dessa altura'}</div>""")
rep('<div class="card-sub">Modelo ${entry.model} · ${E.n} jogadores dos dois plantéis',
    '<div class="card-sub">${entry.v88 ? \'Pontos esperados que a app mostrava\' : \'Modelo dessa altura\'} · ${E.n} jogadores dos dois plantéis')

# ---------- palavras de programador (F5) ----------
W = [
    ('Dados da API oficial da FPL · atualizado a', 'Dados oficiais da FPL · atualizado a', 1),
    ('Totais e pontos da jornada lidos da API oficial (classificação da liga).', 'Totais e pontos da jornada oficiais da FPL (classificação da liga).', 1),
    ('quem ficou mais perto dos pontos reais (API oficial)', 'quem ficou mais perto dos pontos reais (oficiais da FPL)', 1),
    ('xA (assistências esperadas) da API oficial', 'xA (assistências esperadas) oficiais da FPL', 1),
    ('Pontos reais, xG e xA da API oficial', 'Pontos reais, xG e xA oficiais da FPL', 1),
    ('(confirmado na API):', '(confirmado no site da FPL):', 2),
    ('${sumPts} pts (API oficial).', '${sumPts} pts (oficiais da FPL).', 1),
    ('os horários da J${EU_SEL} na API ainda são provisórios', 'os horários da J${EU_SEL} no site da FPL ainda são provisórios', 1),
    ('horários da PL da API da FPL.', 'horários da Premier League do site da FPL.', 1),
    ('Valor da equipa (API, J', 'Valor da equipa (FPL, J', 1),
    (' (API oficial)${v52After()', ' (oficiais da FPL)${v52After()', 1),
    ('precisa de uma recolha à API da FPL, que entra na próxima atualização semanal.', 'chega com a próxima atualização automática.', 1),
    ('Guardado só neste browser${STORE.err ? ` (a base de dados recusou: ${STORE.err})` : \'\'}. No GitHub Pages é sempre assim; no claude.ai fica na base de dados do artefacto.',
     'Guardado só neste aparelho${STORE.err ? ` (a base de dados recusou: ${STORE.err})` : \'\'}.', 1),
    (' quando a app tiver dados automáticos (GitHub Pages com a atualização semanal ligada).', ' quando a app tiver dados automáticos.', 1),
    ('são da última atualização feita pelo Claude (${GW_META.dataDate})', 'são da última atualização completa (${GW_META.dataDate})', 1),
    ('uma tarefa automática no GitHub vai buscar à API oficial da FPL, de 15 em 15 minutos,', 'a app vai buscar ao site da FPL, de 15 em 15 minutos,', 1),
    ('A API ainda não tem a equipa deste gestor', 'A FPL ainda não mostra a equipa deste gestor', 1),
    ('A API ainda não tem o teu confronto H2H desta jornada.', 'A FPL ainda não mostra o teu confronto H2H desta jornada.', 1),
    ('`A API ainda não tem a tua equipa da J${ev}.`', '`A FPL ainda não mostra a tua equipa da J${ev}.`', 1),
    ('abriste a app neste browser', 'abriste a app neste aparelho', 1),
    ('. No GitHub Pages enche-se sozinho na atualização automática seguinte; no claude.ai pede-me para atualizar.', '. Enche-se sozinho na atualização automática seguinte.', 1),
    ('com os dados da liga inteira no GitHub Pages, ou depois', 'com os dados da liga inteira, ou depois', 1),
    ('pede ao Claude "atualiza os dados" (ou, no GitHub: Actions › Atualizar dados FPL › Run workflow).', 'pede ao Claude Code «atualiza os dados».', 1),
    ('experiências deste browser', 'experiências deste aparelho', 1),
]
for a, b, n in W:
    rep(a, b, n)

# o resto das notas de cada jornada (2.º script): «API oficial» → dados oficiais da FPL
R2 = [(' da API oficial.<br>', ' oficiais da FPL.<br>'), ('(API oficial)', '(dados oficiais da FPL)'), ('a partir da API oficial', 'a partir dos dados oficiais da FPL'), ('a API oficial da FPL está a dar', 'a FPL está a dar'), ('confirmado via API oficial', 'confirmado nos dados oficiais da FPL'), ('(API oficial, jornada', '(dados oficiais da FPL, jornada'), ("onde abras esta app no claude.ai.'", "onde abras esta app.'")]
i2 = s.index('// ======================= DADOS DA JORNADA'); j2 = s.index('</script>', i2)
app2 = s[j2:]
for a, b in R2:
    app2 = app2.replace(a, b)
s = s[:j2] + app2

# ---------- CSS e JS ----------
CSS = (HERE / 'v88.css').read_text(encoding='utf-8')
rep('</style>', CSS + '</style>')
JS = (HERE / 'v88.js').read_text(encoding='utf-8')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, JS.lstrip('\n') + NAV)

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'acabamento87', ", s); assert m
s = s[:m.start()] + ("      {id: 'confianca88', ix: 'semana/resumo', since: 'V88', sel: '#sug-hero', t: 'Os mesmos números em todo o lado', d: () => 'Os pontos esperados da tua equipa são agora os mesmos no topo, no Onze, no placar do H2H, no Frente a frente, no Duelo e na Jornada esperada. O cartão da jornada diz quanto falta para o deadline e, com Wildcard ou Free Hit, lista as trocas a fazer. Se os dados frescos não chegarem, aparece um aviso no topo.'},\n") + s[m.start():]
v = re.search(r"  var APP_VERSION = 'V(\d+)';", s); assert v
s = s.replace(v.group(0), "  var APP_VERSION = 'V88';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V88 aplicado (antes: V' + v.group(1) + ')')

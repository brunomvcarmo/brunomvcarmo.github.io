"""J13 (30 nov 2026): recomendações e textos da J13 (a meio da semana; deadline ter 1 dez, 18:30 em Lisboa).
Medido com a app (ftCompare / autoPlanRule, regra FT_RULE da V66; optimizeTeam para o Wildcard), dados de 30 nov:
  Bruno (2 grátis): guardar = base; usar 1 (Cunha → Szoboszlai) +1,8 na J13 e +3,0 em 5; usar 2 (+ Calafiori → Hill)
         +2,8 e +4,0 → a 2.ª só vale +1,0 → usar 1 e guardar 1 (2 grátis na J14, onde está o Free Hit). Capitão
         Haaland (≈5,2; recebe o Leeds) à frente do Isak (≈4,8).
  Marco (1 grátis; não usou o Free Hit na J12): Wildcard (plano) — a melhor equipa J13-J17 com £99,0M dá ≈251,4 pts
         esperados em 5 jornadas contra ≈225,9 do plantel atual (≈+25); sem Wildcard, a melhor troca (Palmer →
         Szoboszlai) dava ≈+2,2 em 5. Maguire castigado (5.º amarelo), Vušković 75% (tornozelo).
Uso (a partir da raiz): py -X utf8 _build/patches/patch_j13.py   (depois de patch67.py)"""
import re
from pathlib import Path

H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep_re(pat, b):
    global s
    m = re.search(pat, s, re.S)
    assert m, pat[:90]
    s = s[:m.start()] + b + s[m.end():]


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)


WC = [379, 366, 411, 15, 368, 480, 79, 60, 601, 112, 332, 173, 334, 385, 273]
rep_re(r"  const SUGGESTED_MOVES = \{\n.*?\n  \};\n",
       "  const SUGGESTED_MOVES = {\n"
       "    bruno: {transfers: [{out: 428, in: 368}], optional: []},   // J13: Cunha → Szoboszlai e guardar 1 (a 2.ª troca só valia ≈+1 em 5 jornadas)\n"
       f"    marco: {{transfers: [], optional: [], cap: 411, vice: 379, wc: {WC}}},  // J13: Wildcard (equipa nova da Equipa ideal J13-J17, £99,0M)\n"
       "  };\n")
rep_re(r"  // J\d+ \([^)]*\): RECOMENDAÇÕES.*?\n  const SUBS = \[\n.*?\n  \];\n",
       "  // J13 (30 nov 2026): RECOMENDAÇÕES — nada disto está aplicado ao plantel (sexta lição).\n"
       "  const SUBS = [\n"
       "    {type:'transfer', out:'Matheus Santos Carneiro da Cunha', in:'Dominik Szoboszlai', note:'Szoboszlai titular no Liverpool, que recebe o Sunderland; o Cunha vai a Newcastle. Guarda a outra grátis: ficas com 2 para a J14'},\n"
       "  ];\n")
rep_re(r"  const CAPTAIN_CHANGE = \{.*?\};\n",
       "  const CAPTAIN_CHANGE = {out:'Alexander Isak', in:'Erling Haaland', note:'o Haaland recebe o Leeds (sem o Bogle, castigado) e tem mais pontos esperados do que o Isak, que recebe o Sunderland; o Fantasy Football Hub também o põe à frente'};\n")
rep_re(r"  const CAPTAIN_RISK = \[\n.*?\n  \];\n",
       "  const CAPTAIN_RISK = [\n"
       "    {name:\"Erling Haaland\", profile:\"Escolha segura\", note:\"recebe o Leeds (ter/qua), três dias depois de marcar ao Arsenal; quase toda a liga o tem — se marcar e não o tiveres de capitão, perdes terreno.\"},\n"
       "    {name:\"Alexander Isak\", profile:\"Meio-termo\", note:\"recebe o Sunderland; é o capitão do The False 9. Na J12 deu só 2 pts como capitão do Bruno.\"},\n"
       "    {name:\"Florian Wirtz\", profile:\"Diferencial\", note:\"o mais comprado desde a J12; o The False 9 acha-o melhor compra do que capitão.\"},\n"
       "  ];\n")
rep_re(r"  const CHIP_PLAN = \{\n.*?\n  \};\n",
       "  const CHIP_PLAN = {\n"
       "    13: {chip: 'wc', why: 'Wildcard (Marco): a melhor equipa para as J13-J17 dentro de £99,0M dá ≈+25 pts esperados em 5 jornadas face ao plantel atual (contas de 30 nov), e o Maguire está castigado e o Vušković em dúvida. Jornada a meio da semana: deadline ter 1 dez às 18:30.',\n"
       "         bruno: {why: 'Sem chip (Bruno): uma troca (Cunha → Szoboszlai) e guardar a outra, para chegar à J14 com 2 grátis.'}},\n"
       "    14: {why: 'Sem chip (Marco): afinar o plantel do Wildcard e garantir quatro suplentes que joguem, para o Bench Boost da J16.',\n"
       "         bruno: {chip: 'fh', why: 'Free Hit (Bruno): pelas contas de 24 nov era a jornada em que o Free Hit mais rendia (≈+5,4). Confirmar na atualização de sexta, com lesões e rotação.'}},\n"
       "    15: {why: 'Sem chip. Última jornada para acertar o banco antes do Bench Boost.'},\n"
       "    16: {chip: 'bb', why: 'Bench Boost: o Haaland recebe o Hull e as duas jornadas à volta não são a meio da semana. Os 4 suplentes contam pontos.'},\n"
       "    17: {why: 'Sem chip. Época festiva com muita rotação: evitar o Bench Boost aqui e na J18.', marco: {why: 'Sem chip (Marco). O Free Hit que não usaste na J12 continua guardado: decidimos a jornada nas próximas semanas (tem de ser usado até à J19).'}},\n"
       "    18: {why: 'Sem chip. Terceira jornada em pouco mais de uma semana — rotação alta.'},\n"
       "    19: {end: true, why: 'Último prazo dos chips da 1.ª metade: deadline sex 1 jan 2027, 18:30 em Lisboa (valor da API; alguns artigos dizem sáb 2 jan). Os chips que sobrarem perdem-se — não passam para a 2.ª metade.'},\n"
       "  };\n")
rep("const KNOWN_CHIP_PLAN = {5191766: {freehit: 14, bboost: 16}, 1973102: {freehit: 12, wildcard: 13, bboost: 16}};",
    "const KNOWN_CHIP_PLAN = {5191766: {freehit: 14, bboost: 16}, 1973102: {wildcard: 13, bboost: 16}};")
rep_re(r"  document\.getElementById\('chip-advice'\)\.innerHTML = `.*?`;\n",
       "  document.getElementById('chip-advice').innerHTML = `<b>Nenhum chip esta semana.</b> Usa uma das 2 grátis (Cunha → Szoboszlai) e guarda a outra: chegas à J14 com 2, e o plano tem o <b>Free Hit na J14</b> (≈+5,4 pelas contas de 24 nov — confirmamos na sexta, com as lesões e a rotação) e o <b>Bench Boost na J16</b>. Os chips da 1.ª metade perdem-se depois do deadline da J19 (sex 1 jan 2027, 18:30). Os sites falam do Triple Captain no Haaland contra o Leeds, mas tu já o usaste na J3.`;\n")

a = s.index("      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');")
b = s.index("    } catch (e) { console.error(e); }\n  }\n  v53Texts();")
NEW = r'''      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');
      const bAfter = (() => { const st = SQUAD_STATE.bruno, sell = id => (st.players.find(q => q.id === id) || {}).sell || 0; return (st.bank + sell(428) - P(368).price).toFixed(1); })();
      const X = pickXi(applyMoves(squadOf('bruno').filter(Boolean), SUGGESTED_MOVES.bruno.transfers), 0);
      if (el) el.innerHTML = `
        <li><b>Quando: até terça 1 dez às 18:30.</b><span>A J${GW_META.next} joga-se a meio da semana e a J${GW_META.next + 1} vem logo a seguir (deadline sábado 5 dez às 11:00). Vê os onzes prováveis antes de confirmar.</span></li>
        <li><b>Transferências (tens ${SQUAD_STATE.bruno.ft} grátis): Cunha → Szoboszlai, e guarda a outra.</b><span>O Szoboszlai (£${P(368).price.toFixed(1)}M, Liverpool, recebe o Sunderland) tem ≈${e(368)} pts esperados na J${GW_META.next} contra ≈${e(428)} do Cunha (≈${e5(368)} vs ≈${e5(428)} nas próximas cinco); ficas com £${bAfter}M no banco. A app comparou guardar, usar 1 e usar 2: a 2.ª troca (Calafiori → Hill) só renderia ≈+1 pt em cinco jornadas, por isso guardas — chegas à J${GW_META.next + 1} com 2 grátis.</span></li>
        <li><b>Capitão: ${shortName(X.cap.name)} (≈${v53f1(epAt(X.cap, 0))}), vice ${shortName(X.vice.name)} (≈${v53f1(epAt(X.vice, 0))}).</b><span>O Haaland recebe o Leeds, que vem sem o Bogle (castigado). O Isak (≈${e(379)}) recebe o Sunderland e é a alternativa; na J${GW_META.last} deu só 2 pts como capitão.</span></li>
        <li><b>Onze: com a troca, banco ${[...X.benchGk, ...X.benchOut].map(p => shortName(p.name)).join(' → ')}.</b><span>Sem chip esta semana: o Free Hit está planeado para a J${GW_META.next + 1} (ver Chips).</span></li>`;
      const n = document.getElementById('bruno-todo-note'); if (n) n.textContent = `Deadline: ${GW_META.deadlineLabel} em Lisboa. Uma troca e guarda a outra (2 grátis na J${GW_META.next + 1}); nenhum chip esta semana; plano: Free Hit na J14 e Bench Boost na J16.`; }
  { const P = id => FULL_POOL_BY_ID[id], e = (id, g = 0) => v53f1(epAt(P(id), g)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0));
  document.getElementById('transfer-advice').innerHTML = `Tens <b>${FREE_TRANSFERS} transferências grátis</b> para a J${GW_META.next} (na J${GW_META.last} fizeste uma, Cherki → Wirtz, e guardaste a outra). Sugestão: <b>Cunha → Szoboszlai e guarda a outra</b>. O Szoboszlai dá ≈${e(368)} contra ≈${e(428)} do Cunha na J${GW_META.next} (≈${e5(368)} vs ≈${e5(428)} em cinco jornadas). Usar também a 2.ª grátis (Calafiori → Hill) só daria ≈+1 pt a mais em cinco jornadas — não compensa perder a margem para a J${GW_META.next + 1}. No cartão roxo do Resumo, «Usar ou guardar? Comparar» refaz estas contas com os dados do momento.`; }
  { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), H = HISTORY.find(h => h.gw === GW_META.last) || {};
  document.getElementById('gw2-suggestion').innerHTML = `
    <b>O que aconteceu na J${GW_META.last}:</b> ${H.points} pts (média ${H.avgPoints}). Cherki → Wirtz (guardaste a outra grátis); capitão Isak (2 pts). No H2H perdeste 43-51 com o Sergio Casinha.
    <br><br>
    <b>Para a J${GW_META.next} (deadline ${GW_META.deadlineLabel} em Lisboa):</b> jornada a meio da semana, e a J${GW_META.next + 1} logo a seguir (sábado). No H2H defrontas o Miguel Bengalinha.
    <br><br>
    Recomendação: <b>Cunha → Szoboszlai</b> e <b>guardar a outra grátis</b> (ficas com 2 para a J${GW_META.next + 1}); capitão <b>Haaland</b>; <b>sem chip</b> — o Free Hit está planeado para a J${GW_META.next + 1}.
  `; }
    { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0));
    const WC = SUGGESTED_MOVES.marco.wc.map(P), wcX = pickXi(WC, 0), mSq = squadOf('marco').filter(Boolean);
    let w5 = 0, m5 = 0; HZ.forEach((g, i) => { w5 += xiValueW(WC, i); m5 += xiValueW(mSq, i); });
    const wcCost = WC.reduce((t, p) => t + p.price, 0).toFixed(1), mBud = (SQUAD_STATE.marco.bank + SQUAD_STATE.marco.players.reduce((t, x) => t + x.sell, 0)).toFixed(1);
    document.getElementById('marco-todo-list').innerHTML = `
      <li><b>Chip: Wildcard nesta jornada.</b><span>Medido com a app: a melhor equipa para as J${HZ[0]}-J${HZ[HZ.length - 1]} dentro do teu orçamento dá ≈${v53f1(w5)} pts esperados nas próximas cinco jornadas, contra ≈${v53f1(m5)} do plantel atual (≈+${v53f1(w5 - m5)}). Sem Wildcard, a melhor troca (Palmer → Szoboszlai) dava só ≈+2 em cinco jornadas. O Maguire está castigado (5.º amarelo) e o Vušković em dúvida (tornozelo).</span></li>
      <li><b>A equipa do Wildcard (£${wcCost}M de £${mBud}M):</b><span>${wcX.xi.map(p => shortName(p.name)).join(', ')}; banco ${[...wcX.benchGk, ...wcX.benchOut].map(p => shortName(p.name)).join(', ')}. É a Equipa ideal de 5 jornadas (Jogadores › Laboratório › Equipa ideal) com os dados de 30 nov — confirma lá antes de a montar, porque muda com as notícias.</span></li>
      <li><b>Capitão: Haaland (≈${e(411)}), vice Isak (≈${e(379)}).</b><span>O Haaland recebe o Leeds; o Isak recebe o Sunderland.</span></li>
      <li><b>Sem Wildcard?</b><span>Então: Palmer → Szoboszlai (a tua grátis), capitão Haaland, e o Maguire no banco (está castigado).</span></li>
    `;
    document.getElementById('marco-todo-note').textContent = `Plano de chips: Wildcard na J13 e Bench Boost na J16; o Free Hit que não usaste na J12 continua guardado (tem de ser usado até à J19). Deadline: ${GW_META.deadlineLabel} em Lisboa.`;
    document.getElementById('marco-subs-note').innerHTML = `<b>O que mudou na J${GW_META.last} (confirmado na API):</b> não usaste o Free Hit; fizeste Barry → Calvert-Lewin e Sangare → Wirtz (sem custo); capitão Mbeumo (1 pt, 45 minutos); ${(MARCO_HISTORY.find(h => h.gw === GW_META.last) || {}).points} pts, e perdeste o H2H 39-53 com o Pedro Guerreiro. Na J${GW_META.next} defrontas o Dan Robinson. <b>A vigiar:</b> o <b>Maguire</b> (castigado na J${GW_META.next}), o <b>Vušković</b> (75%, tornozelo) e o <b>Palmer</b> (≈${e(154)} pts esperados).`; }
'''
s = s[:a] + NEW + s[b:]
H.write_text(s, encoding='utf-8', newline='\n')
print('J13 aplicado')

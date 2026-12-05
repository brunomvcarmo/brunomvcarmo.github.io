"""J14 (5 dez 2026, depois do deadline da J14): a app passa a J14 em curso com os plantéis reais dos 20, e os
textos e o plano de chips ficam certos para o que cada um fez. A sugestão de trocas da J15 sai quando a J14 acabar.
- J13: Bruno 68 pts com o Bench Boost (plano dizia J16), Cunha → Gibbs-White, capitão Isak (2 pts), ganhou o H2H
  68-62; Marco 72 pts sem o Wildcard (fez Maguire → Ajayi), capitão Haaland (8), ganhou 72-45.
- J14: Bruno Dasilva → Elvedi e Henderson → dos Santos (2 grátis), capitão Haaland; Marco sem trocas, capitão Haaland.
- Grátis para a J15: Bruno 1, Marco 2.
- Chips (contas de 5 dez, optimizeTeam): Bruno só tem o Free Hit — ganho J15 ≈+3,2, J16 ≈+3,3, J17 ≈+4,3, J18 ≈+4,0
  → J17. Marco tem Wildcard, Free Hit e Bench Boost para J15-J19: Wildcard J15 (≈+17 nas J15-J18), Bench Boost J16
  (banco da equipa do Wildcard ≈10,6), Free Hit J18 (ou J19).
Uso (a partir da raiz): py -X utf8 _build/patches/patch_j14.py"""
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


rep_re(r"  const SUGGESTED_MOVES = \{\n.*?\n  \};\n",
       "  const SUGGESTED_MOVES = {\n"
       "    bruno: {transfers: [], optional: []},   // J14 em curso: a sugestão da J15 sai quando a J14 acabar\n"
       "    marco: {transfers: [], optional: []},\n"
       "  };\n")
rep_re(r"  // J\d+ \([^)]*\): RECOMENDAÇÕES.*?\n  const SUBS = \[\n.*?\n  \];\n",
       "  // J14 (5 dez 2026): RECOMENDAÇÕES — nada disto está aplicado ao plantel (sexta lição). J14 em curso: sem trocas a sugerir.\n"
       "  const SUBS = [\n  ];\n")
rep_re(r"  const CAPTAIN_CHANGE = \{.*?\};\n",
       "  const CAPTAIN_CHANGE = {out:'Alexander Isak', in:'Erling Haaland', note:'na J13 o Isak deu 2 pts como capitão; o Haaland é o de mais pontos esperados do plantel nas próximas jornadas (≈5,8 na J15)'};\n")
rep_re(r"  const CAPTAIN_RISK = \[\n.*?\n  \];\n",
       "  const CAPTAIN_RISK = [\n"
       "    {name:\"Erling Haaland\", profile:\"Escolha segura\", note:\"o de mais pontos esperados do plantel do Bruno e do Marco (≈5,8 na J15); quase toda a liga o tem de capitão.\"},\n"
       "    {name:\"Alexander Isak\", profile:\"Meio-termo\", note:\"a alternativa no plantel do Bruno (≈4,2 na J15); como capitão deu 2 pts na J12 e na J13.\"},\n"
       "  ];\n")
rep_re(r"  const CHIP_PLAN = \{\n.*?\n  \};\n",
       "  const CHIP_PLAN = {\n"
       "    15: {why: 'Sem chip (Bruno).', marco: {chip: 'wc', why: 'Wildcard (Marco): a melhor equipa para as J15-J18 dá ≈+17 pts esperados face ao plantel atual (contas de 5 dez). Fica com 15 jogadores escolhidos também para o Bench Boost da jornada seguinte.'}},\n"
       "    16: {why: 'Sem chip (Bruno): o Bench Boost já foi usado na J13.', marco: {chip: 'bb', why: 'Bench Boost (Marco): logo a seguir ao Wildcard — o banco da equipa nova vale ≈10,6 pts esperados na J16 (contas de 5 dez).'}},\n"
       "    17: {why: 'Sem chip (Marco). Época festiva com muita rotação.', bruno: {chip: 'fh', why: 'Free Hit (Bruno): pelas contas de 5 dez é a jornada em que mais rende (≈+4,3 face ao onze do plantel; J15 ≈+3,2, J16 ≈+3,3, J18 ≈+4,0). Rever mais perto, com as lesões e a rotação do Natal.'}},\n"
       "    18: {why: 'Sem chip (Bruno). Terceira jornada em pouco mais de uma semana — rotação alta.', marco: {chip: 'fh', why: 'Free Hit (Marco): o último dos três chips; J18 ou J19 decide-se depois do Wildcard, conforme as lesões e a rotação do Natal.'}},\n"
       "    19: {end: true, why: 'Último prazo dos chips da 1.ª metade: deadline sex 1 jan 2027, 18:30 em Lisboa (valor da API; alguns artigos dizem sáb 2 jan). Os chips que sobrarem perdem-se — não passam para a 2.ª metade.'},\n"
       "  };\n")
rep_re(r"const KNOWN_CHIP_PLAN = \{.*?\};", "const KNOWN_CHIP_PLAN = {5191766: {freehit: 17}, 1973102: {wildcard: 15, bboost: 16, freehit: 18}};")
rep_re(r"  document\.getElementById\('chip-advice'\)\.innerHTML = `.*?`;\n",
       "  document.getElementById('chip-advice').innerHTML = `<b>Usaste o Bench Boost na J13</b> (68 pts). Resta-te o <b>Free Hit</b>: pelas contas de 5 dez rende mais na <b>J17</b> (≈+4,3 face ao onze do plantel; J15 ≈+3,2, J16 ≈+3,3, J18 ≈+4,0). Revemos mais perto — o Natal traz rotação. Tem de ser usado até ao deadline da J19 (sex 1 jan 2027, 18:30); depois perde-se.`;\n")

a = s.index("      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');")
b = s.index("    } catch (e) { console.error(e); }\n  }\n  v53Texts();")
NEW = r'''      { const P = id => FULL_POOL_BY_ID[id], e1 = id => v53f1(epAt(P(id), 1)), el = document.getElementById('bruno-todo-list');
      if (el) el.innerHTML = `
        <li><b>J${GW_META.next} em curso: fizeste Dasilva → Elvedi e Henderson → dos Santos.</b><span>As 2 grátis, sem custo; capitão Haaland, vice Evanilson. Os pontos ao vivo estão em Jogos › Ao vivo.</span></li>
        <li><b>J${GW_META.next + 1}: tens 1 grátis.</b><span>A sugestão de trocas sai quando a J${GW_META.next} acabar, com os dados da jornada toda (deadline sábado 12 dez às 13:30). Pelos números de hoje, o Haaland é o capitão (≈${e1(411)} na J${GW_META.next + 1}).</span></li>
        <li><b>Chips: resta-te o Free Hit.</b><span>Usaste o Bench Boost na J13. Plano: Free Hit na J17 (ver Chips).</span></li>`;
      const n = document.getElementById('bruno-todo-note'); if (n) n.textContent = `Deadline da J${GW_META.next + 1}: sábado 12 dez às 13:30 em Lisboa. Plano: Free Hit na J17; os chips da 1.ª metade perdem-se depois da J19.`; }
  { document.getElementById('transfer-advice').innerHTML = `O deadline da J${GW_META.next} já passou: fizeste Dasilva → Elvedi e Henderson → dos Santos (as 2 grátis, sem custo). Para a J${GW_META.next + 1} tens <b>1 grátis</b>; a sugestão (e se compensa usá-la ou guardá-la) sai quando a J${GW_META.next} acabar.`; }
  { const H = HISTORY.find(h => h.gw === GW_META.last) || {};
  document.getElementById('gw2-suggestion').innerHTML = `
    <b>O que aconteceu na J${GW_META.last}:</b> ${H.points} pts (média ${H.avgPoints}) com o <b>Bench Boost</b>; fizeste Cunha → Gibbs-White; capitão Isak (2 pts). No H2H ganhaste 68-62 ao Miguel Bengalinha.
    <br><br>
    <b>J${GW_META.next} (em curso):</b> Dasilva → Elvedi e Henderson → dos Santos; capitão Haaland. No H2H defrontas o Tomás Corregedor.
    <br><br>
    <b>A seguir:</b> 1 grátis para a J${GW_META.next + 1} (deadline sábado 12 dez às 13:30); Free Hit planeado para a J17.
  `; }
    { const P = id => FULL_POOL_BY_ID[id], e1 = id => v53f1(epAt(P(id), 1));
    document.getElementById('marco-todo-list').innerHTML = `
      <li><b>J${GW_META.next} em curso: sem trocas.</b><span>Capitão Haaland, vice Calvert-Lewin. Os pontos ao vivo estão em Jogos › Ao vivo.</span></li>
      <li><b>J${GW_META.next + 1}: Wildcard (plano).</b><span>Tens 2 grátis, mas pelas contas de hoje o Wildcard rende ≈+17 pts esperados nas J15-J18 face ao plantel atual. A equipa sugerida sai quando a J${GW_META.next} acabar (deadline sábado 12 dez às 13:30).</span></li>
      <li><b>Três chips em cinco jornadas.</b><span>Ainda tens o Wildcard, o Free Hit e o Bench Boost, e perdem-se depois da J19. Plano: Wildcard J15, Bench Boost J16 (o banco da equipa nova vale ≈10,6) e Free Hit J18 ou J19.</span></li>
    `;
    document.getElementById('marco-todo-note').textContent = `Plano de chips: Wildcard na J15, Bench Boost na J16 e Free Hit na J18 (ou J19); os chips da 1.ª metade perdem-se depois da J19 (sex 1 jan 2027, 18:30).`;
    document.getElementById('marco-subs-note').innerHTML = `<b>O que mudou na J${GW_META.last} (confirmado na API):</b> não usaste o Wildcard; fizeste Maguire → Ajayi; capitão Haaland (8 pts); ${(MARCO_HISTORY.find(h => h.gw === GW_META.last) || {}).points} pts, e ganhaste o H2H 72-45 ao Dan Robinson. Na J${GW_META.next} não fizeste trocas e defrontas o marco milhano no H2H.`; }
'''
s = s[:a] + NEW + s[b:]
H.write_text(s, encoding='utf-8', newline='\n')
print('J14 aplicado')

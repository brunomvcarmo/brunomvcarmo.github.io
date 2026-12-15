"""J16 (15 dez 2026): recomendações e textos da J16 (deadline sáb 19 dez, 11:00 em Lisboa).
Medido com a app (ftCompare / autoPlanRule, regra FT_RULE da V66; optimizeTeam para o Wildcard e o Free Hit), dados de 15 dez:
  Bruno (1 grátis): guardar = base; usar 1 (Calafiori → Hill) ≈+1,9 na J16 mas só ≈+1,75 em 5 contra guardar → abaixo
         dos 2 pts → GUARDAR (2 grátis na J17). Capitão Haaland (≈6,0; recebe o Hull). Free Hit: J16 ≈+4,0, J17 ≈+4,4,
         J18 ≈+5,2, J19 ≈+3,6 → J18.
  Marco (1 grátis; Wildcard, Bench Boost e Free Hit por usar até à J19): Wildcard já — a melhor equipa J16-J20 com £99,3M
         dá ≈247,8 contra ≈237,6 do plantel (≈+10,2); Bench Boost J17 (banco da equipa nova ≈13,0); Free Hit J18 (depois do
         Wildcard rende pouco, ≈+0,7). Total ≈+24. A ordem Free Hit J16 (≈+2,8) → Wildcard J17 (≈+8,1) → Bench Boost J18
         (≈13,5) dá o mesmo (≈+24): fica como alternativa. Sem Wildcard: guardar a grátis (Palmer → Ødegaard só ≈+0,5).
Uso (a partir da raiz): python3 _build/patches/patch_j16.py"""
import re
from pathlib import Path

H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep_re(pat, b):
    global s
    m = re.search(pat, s, re.S)
    assert m, pat[:90]
    s = s[:m.start()] + b + s[m.end():]


WC = [572, 334, 504, 60, 4, 109, 539, 366, 411, 489, 480, 15, 183, 223, 346]
rep_re(r"  const SUGGESTED_MOVES = \{\n.*?\n  \};\n",
       "  const SUGGESTED_MOVES = {\n"
       "    bruno: {transfers: [], optional: [], alt: {why: 'Calafiori → Hill (o Calafiori jogou 0, 60 e 70 minutos nas últimas três; o Hill, do Bournemouth, recebe o Coventry). Não é a sugestão porque, contra guardar a grátis e ter 2 na J17, só ganha ≈+1,75 em 5 jornadas — abaixo dos 2 pts que a app pede', transfers: [{out: 8, in: 60}]}},   // J16: guardar a grátis (2 na J17)\n"
       f"    marco: {{transfers: [], optional: [], cap: 411, vice: 60, wc: {WC}, alt: {{why: 'Sem Wildcard: guardar a grátis (a melhor troca, Palmer → Ødegaard, só dá ≈+0,5 em 5 jornadas). Os 3 chips têm de ser usados até à J19', transfers: []}}}},  // J16: Wildcard (Equipa ideal J16-J20, £99,3M)\n"
       "  };\n")
rep_re(r"  // J\d+ \([^)]*\): RECOMENDAÇÕES[^\n]*\n  const SUBS = \[.*?\n  \];\n",
       "  // J16 (15 dez 2026): RECOMENDAÇÕES — nada disto está aplicado ao plantel (sexta lição). Bruno guarda a grátis.\n"
       "  const SUBS = [\n  ];\n")
rep_re(r"  const CAPTAIN_CHANGE = (?:\{.*?\}|null);[^\n]*\n", "  const CAPTAIN_CHANGE = null;   // J16: o capitão continua a ser o Haaland (recebe o Hull)\n")
rep_re(r"  const CAPTAIN_RISK = \[\n.*?\n  \];\n",
       "  const CAPTAIN_RISK = [\n"
       "    {name:\"Erling Haaland\", profile:\"Escolha segura\", note:\"recebe o Hull (sábado, 15:00); ≈8,4 pts esperados no FPL Copilot e ≈6,4 no FPL Dave. O City joga a Taça da Liga na quarta (Bradford): confirma que joga no sábado.\"},\n"
       "    {name:\"Pascal Groß\", profile:\"Diferencial\", note:\"o 2.º capitão do FPL Copilot (≈6,5): o Brighton recebe o Ipswich no domingo. Está no plantel do Marco.\"},\n"
       "    {name:\"Jean-Philippe Mateta\", profile:\"Meio-termo\", note:\"13 pts na J15 (2 golos ao Villa); o Palace vai a Sunderland no domingo, depois de jogar a Taça na quarta.\"},\n"
       "  ];\n")
rep_re(r"  const CHIP_PLAN = \{\n.*?\n  \};\n",
       "  const CHIP_PLAN = {\n"
       "    16: {why: 'Sem chip (Bruno): guarda a grátis e chega à J17 com 2.', marco: {chip: 'wc', why: 'Wildcard (Marco): a melhor equipa para as J16-J20 dentro de £99,3M dá ≈+10 pts esperados em 5 jornadas face ao plantel atual (contas de 15 dez). Como os 3 chips (Wildcard, Bench Boost e Free Hit) acabam na J19, o Wildcard já deixa a J17 livre para o Bench Boost.'}},\n"
       "    17: {why: 'Sem chip (Bruno). Época festiva com muita rotação.', marco: {chip: 'bb', why: 'Bench Boost (Marco): logo a seguir ao Wildcard — o banco da equipa nova vale ≈13 pts esperados na J17 (contas de 15 dez).'}},\n"
       "    18: {chip: 'fh', why: 'Free Hit (Bruno e Marco). Bruno: pelas contas de 15 dez é a jornada em que mais rende (≈+5,2; J16 ≈+4,0, J17 ≈+4,4, J19 ≈+3,6) — a 3.ª jornada em pouco mais de uma semana, com muita rotação. Marco: depois do Wildcard o Free Hit rende pouco (≈+0,7), mas tem de ser usado até à J19.'},\n"
       "    19: {end: true, why: 'Último prazo dos chips da 1.ª metade: deadline sex 1 jan 2027, 18:30 em Lisboa — o que sobrar perde-se.'},\n"
       "  };\n")
rep_re(r"const KNOWN_CHIP_PLAN = \{.*?\};", "const KNOWN_CHIP_PLAN = {5191766: {freehit: 18}, 1973102: {wildcard: 16, bboost: 17, freehit: 18}};")
rep_re(r"  document\.getElementById\('chip-advice'\)\.innerHTML = `.*?`;\n",
       "  document.getElementById('chip-advice').innerHTML = `<b>Nenhum chip esta semana.</b> Resta-te o <b>Free Hit</b>: pelas contas de 15 dez rende mais na <b>J18</b> (≈+5,2 face ao onze do plantel; J16 ≈+4,0, J17 ≈+4,4, J19 ≈+3,6) — a terceira jornada em pouco mais de uma semana, com muita rotação. Tem de ser usado até ao deadline da J19 (sex 1 jan 2027, 18:30); depois perde-se.`;\n")

a = s.index("      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');")
b = s.index("    } catch (e) { console.error(e); }\n  }\n  v53Texts();")
NEW = r'''      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');
      const X = pickXi(squadOf('bruno').filter(Boolean), 0);
      if (el) el.innerHTML = `
        <li><b>Quando: até sábado 19 dez às 11:00.</b><span>A J${GW_META.next} começa às 12:30 (Brentford-Newcastle); o Man City-Hull é às 15:00 e o Liverpool-Tottenham às 17:30. Há Taça da Liga na quarta (City e Liverpool jogam): vê os onzes prováveis antes de confirmar.</span></li>
        <li><b>Transferências: guarda a grátis (ficas com 2 na J${GW_META.next + 1}).</b><span>A app comparou guardar e usar: a melhor troca (Calafiori → Hill) dá ≈+1,9 na J${GW_META.next}, mas contra guardar (e ter 2 grátis na J${GW_META.next + 1}) só ganha ≈+1,75 em cinco jornadas — abaixo dos 2 pts que pedimos para gastar uma grátis. O Calafiori (≈${e(8)} pts esperados) jogou 0, 60 e 70 minutos nas últimas três; o Hill (≈${e(60)}) recebe o Coventry. Se preferires fazê-la, está no cartão roxo como alternativa.</span></li>
        <li><b>Capitão: ${shortName(X.cap.name)} (≈${v53f1(epAt(X.cap, 0))}), vice ${shortName(X.vice.name)} (≈${v53f1(epAt(X.vice, 0))}).</b><span>O Haaland recebe o Hull, o jogo com mais golos esperados da jornada. O City joga a taça na quarta: confirma que ele é titular no sábado.</span></li>
        <li><b>Onze: banco ${[...X.benchGk, ...X.benchOut].map(p => shortName(p.name)).join(' → ')}.</b><span>O van Hecke falhou a J${GW_META.last} com uma doença (75% na FPL) e fica no banco. Sem chip esta semana: o Free Hit fica para a J18 (ver Chips).</span></li>`;
      const n = document.getElementById('bruno-todo-note'); if (n) n.textContent = `Deadline: ${GW_META.deadlineLabel} em Lisboa. Guarda a grátis (2 na J${GW_META.next + 1}); nenhum chip esta semana; plano: Free Hit na J18.`; }
  { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0));
  document.getElementById('transfer-advice').innerHTML = `Tens <b>${FREE_TRANSFERS} transferência grátis</b> para a J${GW_META.next} (na J${GW_META.last} usaste a tua: Doku → Ouattara). Sugestão: <b>guardar</b> — chegas à J${GW_META.next + 1} com 2. A melhor troca, Calafiori → Hill, dá ≈${e(60)} contra ≈${e(8)} na J${GW_META.next} (≈${e5(60)} vs ≈${e5(8)} em cinco jornadas), mas, contando com o que vale ter 2 grátis na J${GW_META.next + 1}, o ganho fica em ≈+1,75 — abaixo dos 2 pts que pedimos para gastar uma grátis. No cartão roxo do Resumo, «Usar ou guardar? Comparar» refaz estas contas com os dados do momento.`; }
  { const H = HISTORY.find(h => h.gw === GW_META.last) || {};
  document.getElementById('gw2-suggestion').innerHTML = `
    <b>O que aconteceu na J${GW_META.last}:</b> ${H.points} pts (média ${H.avgPoints}). Fizeste Doku → Ouattara; capitão Haaland (6 pts, 12 a dobrar); o dos Santos fez 13 pts em 15 minutos. No H2H perdeste 63-76 com o Filipe Borges.
    <br><br>
    <b>Para a J${GW_META.next} (deadline ${GW_META.deadlineLabel} em Lisboa):</b> no H2H defrontas o Luis Pico.
    <br><br>
    Recomendação: <b>guardar a grátis</b> (ficas com 2 para a J${GW_META.next + 1}); capitão <b>Haaland</b>; <b>sem chip</b> — o Free Hit fica para a J18.
  `; }
    { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0));
    const WC = SUGGESTED_MOVES.marco.wc.map(P), wcX = pickXi(WC, 0), mSq = squadOf('marco').filter(Boolean);
    let w5 = 0, m5 = 0; HZ.forEach((g, i) => { w5 += xiValueW(WC, i); m5 += xiValueW(mSq, i); });
    const wcCost = WC.reduce((t, p) => t + p.price, 0).toFixed(1), mBud = (SQUAD_STATE.marco.bank + SQUAD_STATE.marco.players.reduce((t, x) => t + x.sell, 0)).toFixed(1);
    document.getElementById('marco-todo-list').innerHTML = `
      <li><b>Chip: Wildcard nesta jornada.</b><span>Medido com a app: a melhor equipa para as J${HZ[0]}-J${HZ[HZ.length - 1]} dentro do teu orçamento dá ≈${v53f1(w5)} pts esperados nas próximas cinco jornadas, contra ≈${v53f1(m5)} do plantel atual (≈+${v53f1(w5 - m5)}). E há pressa: o Wildcard, o Bench Boost e o Free Hit acabam todos na J19 e só cabe um por jornada. Sem Wildcard, o melhor era guardar a grátis.</span></li>
      <li><b>A equipa do Wildcard (£${wcCost}M de £${mBud}M):</b><span>${wcX.xi.map(p => shortName(p.name)).join(', ')}; banco ${[...wcX.benchGk, ...wcX.benchOut].map(p => shortName(p.name)).join(', ')}. É a Equipa ideal de 5 jornadas (Jogadores › Laboratório › Equipa ideal) com os dados de 15 dez — confirma lá antes de a montar, porque muda com as notícias.</span></li>
      <li><b>Capitão: Haaland (≈${e(411)}), vice ${shortName(wcX.vice.name)} (≈${v53f1(epAt(wcX.vice, 0))}).</b><span>O Haaland recebe o Hull, o jogo com mais golos esperados da jornada.</span></li>
      <li><b>Depois:</b><span>Bench Boost na J${HZ[1]} (o banco da equipa nova vale ≈13 pts esperados) e Free Hit na J18. Se preferires esperar: Free Hit agora, Wildcard na J17 e Bench Boost na J18 dá quase o mesmo (≈+24 nas contas de 15 dez).</span></li>
    `;
    document.getElementById('marco-todo-note').textContent = `Plano de chips: Wildcard na J16, Bench Boost na J17 e Free Hit na J18; os chips da 1.ª metade perdem-se depois da J19 (sex 1 jan 2027, 18:30). Deadline: ${GW_META.deadlineLabel} em Lisboa.`;
    document.getElementById('marco-subs-note').innerHTML = `<b>O que mudou na J${GW_META.last} (confirmado na API):</b> Egan → Jair e Jackson → Mateta, sem custo (o Wildcard ficou por usar); capitão Haaland (6 pts, 12 a dobrar); ${(MARCO_HISTORY.find(h => h.gw === GW_META.last) || {}).points} pts (12 ficaram no banco) e perdeste o H2H 63-68 com o Nelson Rodrigues. O Mateta fez 13 pts. Na J${GW_META.next} defrontas o Henrique Rodrigues. <b>A vigiar:</b> o <b>Barnes</b> (o FFS sugere vendê-lo se der jeito) e a Taça da Liga a meio da semana (Palace e Liverpool jogam).`; }
'''
s = s[:a] + NEW + s[b:]
H.write_text(s, encoding='utf-8', newline='\n')
print('J16 aplicado')

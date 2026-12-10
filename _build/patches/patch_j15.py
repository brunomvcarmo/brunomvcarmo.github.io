"""J15 (10 dez 2026): recomendações e textos da J15 (deadline sáb 12 dez, 13:30 em Lisboa).
Medido com a app (ftCompare / autoPlanRule, regra FT_RULE da V66; optimizeTeam para o Wildcard e o Free Hit), dados de 10 dez:
  Bruno (1 grátis): guardar = base; usar 1 (Doku → Barnes) +1,1 na J15 e +1,4 em 5 → não passa os 2 pts → GUARDAR
         (2 grátis na J16). Capitão Haaland (≈5,8; recebe o Chelsea) à frente do Isak (≈3,9). Free Hit: J15 ≈+4,1,
         J16 ≈+4,3, J17 ≈+4,2, J18 ≈+4,1, J19 ≈+4,6 → J19 (a que mais rende e a última; até lá serve de reserva para o Natal).
  Marco (2 grátis): Wildcard — a melhor equipa J15-J19 com £99,1M dá ≈240,1 pts esperados em 5 jornadas contra ≈221,6
         do plantel (≈+18,5); sem Wildcard, usar as 2 (Jackson → Barry, Palmer → Gibbs-White) dava ≈+3,2. Bench Boost J16
         (banco da equipa nova ≈12,0). Free Hit depois do Wildcard rende pouco (≈+1 em qualquer jornada) → J19.
Uso (a partir da raiz): python3 _build/patches/patch_j15.py"""
import re
from pathlib import Path

H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep_re(pat, b):
    global s
    m = re.search(pat, s, re.S)
    assert m, pat[:90]
    s = s[:m.start()] + b + s[m.end():]


WC = [109, 572, 4, 504, 533, 334, 60, 453, 480, 366, 183, 489, 411, 249, 346]
rep_re(r"  const SUGGESTED_MOVES = \{\n.*?\n  \};\n",
       "  const SUGGESTED_MOVES = {\n"
       "    bruno: {transfers: [], optional: [], alt: {why: 'Doku → Barnes (o Doku jogou só 24 minutos na J14 e o Barnes vai ao Ipswich). Não é a sugestão porque, comparada com guardar a grátis e ter 2 na J16, só ganha ≈+1,4 em 5 jornadas — abaixo dos 2 pts que a app pede', transfers: [{out: 400, in: 453}]}},   // J15: guardar a grátis (2 na J16)\n"
       f"    marco: {{transfers: [], optional: [], cap: 411, vice: 4, wc: {WC}, alt: {{why: 'Sem Wildcard: usar as 2 grátis', transfers: [{{out: 166, in: 249}}, {{out: 154, in: 480}}]}}}},  // J15: Wildcard (Equipa ideal J15-J19, £99,1M)\n"
       "  };\n")
rep_re(r"  // J\d+ \([^)]*\): RECOMENDAÇÕES[^\n]*\n  const SUBS = \[.*?\n  \];\n",
       "  // J15 (10 dez 2026): RECOMENDAÇÕES — nada disto está aplicado ao plantel (sexta lição). Bruno guarda a grátis.\n"
       "  const SUBS = [\n  ];\n")
rep_re(r"  const CAPTAIN_CHANGE = \{.*?\};\n",
       "  const CAPTAIN_CHANGE = {out:'Alexander Isak', in:'Erling Haaland', note:'o Haaland recebe o Chelsea e tem ≈5,8 pts esperados na J15, contra ≈3,9 do Isak (Leeds em casa); o Fantasy Football Hub, o FPL Dave e o Onside também o escolhem'};\n")
rep_re(r"  const CAPTAIN_RISK = \[\n.*?\n  \];\n",
       "  const CAPTAIN_RISK = [\n"
       "    {name:\"Erling Haaland\", profile:\"Escolha segura\", note:\"recebe o Chelsea (sábado, 17:30); ≈6,7 pts previstos no Fantasy Football Hub, e marca os penáltis. Quase toda a liga o tem de capitão.\"},\n"
       "    {name:\"Harvey Barnes\", profile:\"Diferencial\", note:\"o capitão n.º 1 do fplpilot (≈6,9 no Ipswich); 37 pts nas últimas 6 jornadas. Está no plantel do Marco e na equipa do Wildcard.\"},\n"
       "    {name:\"Alexander Isak\", profile:\"Meio-termo\", note:\"recebe o Leeds, mas o Liverpool joga sem o Mac Allister e o Barcola (castigados) e talvez sem o Van Dijk; como capitão deu 2 pts na J12 e na J13.\"},\n"
       "  ];\n")
rep_re(r"  const CHIP_PLAN = \{\n.*?\n  \};\n",
       "  const CHIP_PLAN = {\n"
       "    15: {why: 'Sem chip (Bruno): guarda a grátis e chega à J16 com 2.', marco: {chip: 'wc', why: 'Wildcard (Marco): a melhor equipa para as J15-J19 dentro de £99,1M dá ≈+18 pts esperados em 5 jornadas face ao plantel atual (contas de 10 dez), muito mais do que usar só as 2 grátis. Escolhe 15 que joguem, para o Bench Boost da jornada seguinte.'}},\n"
       "    16: {why: 'Sem chip (Bruno): o Bench Boost já foi usado na J13.', marco: {chip: 'bb', why: 'Bench Boost (Marco): logo a seguir ao Wildcard — o banco da equipa nova vale ≈12 pts esperados na J16 (contas de 10 dez).'}},\n"
       "    17: {why: 'Sem chip. Época festiva com muita rotação.'},\n"
       "    18: {why: 'Sem chip. Terceira jornada em pouco mais de uma semana — rotação alta.'},\n"
       "    19: {end: true, chip: 'fh', why: 'Free Hit (Bruno e Marco): pelas contas de 10 dez é a jornada em que o do Bruno mais rende (≈+4,6; as outras ≈+4,1 a +4,3), e até lá fica de reserva para uma emergência no Natal. O do Marco, depois do Wildcard, só rende ≈+1 em qualquer jornada. Último prazo dos chips da 1.ª metade: deadline sex 1 jan 2027, 18:30 em Lisboa — o que sobrar perde-se.'},\n"
       "  };\n")
rep_re(r"const KNOWN_CHIP_PLAN = \{.*?\};", "const KNOWN_CHIP_PLAN = {5191766: {freehit: 19}, 1973102: {wildcard: 15, bboost: 16, freehit: 19}};")
rep_re(r"  document\.getElementById\('chip-advice'\)\.innerHTML = `.*?`;\n",
       "  document.getElementById('chip-advice').innerHTML = `<b>Nenhum chip esta semana.</b> Resta-te o <b>Free Hit</b>: pelas contas de 10 dez rende quase o mesmo em todas as jornadas até à J19 (≈+4,1 a +4,6 face ao onze do plantel), e mais na <b>J19</b>. Por isso fica guardado até lá, como reserva para lesões e rotação no Natal. Tem de ser usado até ao deadline da J19 (sex 1 jan 2027, 18:30); depois perde-se.`;\n")

a = s.index("      { const P = id => FULL_POOL_BY_ID[id], e1 = id => v53f1(epAt(P(id), 1)), el = document.getElementById('bruno-todo-list');")
b = s.index("    } catch (e) { console.error(e); }\n  }\n  v53Texts();")
NEW = r'''      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');
      const X = pickXi(squadOf('bruno').filter(Boolean), 0);
      if (el) el.innerHTML = `
        <li><b>Quando: até sábado 12 dez às 13:30.</b><span>A J${GW_META.next} começa às 15:00 (Liverpool-Leeds, Ipswich-Newcastle) e o Man City-Chelsea é às 17:30. Vê os onzes prováveis antes de confirmar.</span></li>
        <li><b>Transferências: guarda a grátis (ficas com 2 na J${GW_META.next + 1}).</b><span>A app comparou guardar e usar: a melhor troca (Doku → Barnes) dá ≈+1 na J${GW_META.next}, mas contra guardar (e ter 2 grátis na J${GW_META.next + 1}) só ganha ≈+1,4 em cinco jornadas — abaixo dos 2 pts que pedimos para gastar uma grátis. O Doku (≈${e(400)} pts esperados) jogou só 24 minutos na J${GW_META.last}; o Barnes (≈${e(453)}) vai ao Ipswich. Se preferires fazê-la, está no cartão roxo como alternativa.</span></li>
        <li><b>Capitão: ${shortName(X.cap.name)} (≈${v53f1(epAt(X.cap, 0))}), vice ${shortName(X.vice.name)} (≈${v53f1(epAt(X.vice, 0))}).</b><span>O Haaland recebe o Chelsea. O Isak recebe o Leeds, mas o Liverpool joga sem o Mac Allister e o Barcola (castigados) e talvez sem o Van Dijk.</span></li>
        <li><b>Onze: banco ${[...X.benchGk, ...X.benchOut].map(p => shortName(p.name)).join(' → ')}.</b><span>Sem chip esta semana: o Free Hit fica para a J19 (ver Chips).</span></li>`;
      const n = document.getElementById('bruno-todo-note'); if (n) n.textContent = `Deadline: ${GW_META.deadlineLabel} em Lisboa. Guarda a grátis (2 na J${GW_META.next + 1}); nenhum chip esta semana; plano: Free Hit na J19.`; }
  { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0));
  document.getElementById('transfer-advice').innerHTML = `Tens <b>${FREE_TRANSFERS} transferência grátis</b> para a J${GW_META.next} (na J${GW_META.last} usaste as 2: Dasilva → Elvedi e Henderson → dos Santos). Sugestão: <b>guardar</b> — chegas à J${GW_META.next + 1} com 2. A melhor troca, Doku → Barnes, dá ≈${e(453)} contra ≈${e(400)} na J${GW_META.next} (≈${e5(453)} vs ≈${e5(400)} em cinco jornadas), mas, contando com o que vale ter 2 grátis na J${GW_META.next + 1}, o ganho fica em ≈+1,4 — abaixo dos 2 pts que pedimos para gastar uma grátis. No cartão roxo do Resumo, «Usar ou guardar? Comparar» refaz estas contas com os dados do momento.`; }
  { const H = HISTORY.find(h => h.gw === GW_META.last) || {};
  document.getElementById('gw2-suggestion').innerHTML = `
    <b>O que aconteceu na J${GW_META.last}:</b> ${H.points} pts (média ${H.avgPoints}). Fizeste Dasilva → Elvedi e Henderson → dos Santos; capitão Haaland (6 pts, 12 a dobrar). No H2H ganhaste 53-40 ao Tomás Corregedor.
    <br><br>
    <b>Para a J${GW_META.next} (deadline ${GW_META.deadlineLabel} em Lisboa):</b> no H2H defrontas o Filipe Borges.
    <br><br>
    Recomendação: <b>guardar a grátis</b> (ficas com 2 para a J${GW_META.next + 1}); capitão <b>Haaland</b>; <b>sem chip</b> — o Free Hit fica para a J19.
  `; }
    { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0));
    const WC = SUGGESTED_MOVES.marco.wc.map(P), wcX = pickXi(WC, 0), mSq = squadOf('marco').filter(Boolean);
    let w5 = 0, m5 = 0; HZ.forEach((g, i) => { w5 += xiValueW(WC, i); m5 += xiValueW(mSq, i); });
    const wcCost = WC.reduce((t, p) => t + p.price, 0).toFixed(1), mBud = (SQUAD_STATE.marco.bank + SQUAD_STATE.marco.players.reduce((t, x) => t + x.sell, 0)).toFixed(1);
    document.getElementById('marco-todo-list').innerHTML = `
      <li><b>Chip: Wildcard nesta jornada.</b><span>Medido com a app: a melhor equipa para as J${HZ[0]}-J${HZ[HZ.length - 1]} dentro do teu orçamento dá ≈${v53f1(w5)} pts esperados nas próximas cinco jornadas, contra ≈${v53f1(m5)} do plantel atual (≈+${v53f1(w5 - m5)}). Sem Wildcard, o melhor era usar as 2 grátis (Jackson → Barry e Palmer → Gibbs-White), bem abaixo do Wildcard.</span></li>
      <li><b>A equipa do Wildcard (£${wcCost}M de £${mBud}M):</b><span>${wcX.xi.map(p => shortName(p.name)).join(', ')}; banco ${[...wcX.benchGk, ...wcX.benchOut].map(p => shortName(p.name)).join(', ')}. É a Equipa ideal de 5 jornadas (Jogadores › Laboratório › Equipa ideal) com os dados de 10 dez — confirma lá antes de a montar, porque muda com as notícias.</span></li>
      <li><b>Capitão: Haaland (≈${e(411)}), vice Gabriel (≈${e(4)}).</b><span>O Haaland recebe o Chelsea; o Gabriel recebe o Bournemouth no domingo.</span></li>
      <li><b>Depois:</b><span>Bench Boost na J${HZ[1]} (o banco da equipa nova vale ≈12 pts esperados) e Free Hit na J19.</span></li>
    `;
    document.getElementById('marco-todo-note').textContent = `Plano de chips: Wildcard na J15, Bench Boost na J16 e Free Hit na J19; os chips da 1.ª metade perdem-se depois da J19 (sex 1 jan 2027, 18:30). Deadline: ${GW_META.deadlineLabel} em Lisboa.`;
    document.getElementById('marco-subs-note').innerHTML = `<b>O que mudou na J${GW_META.last} (confirmado na API):</b> sem trocas; capitão Haaland (6 pts, 12 a dobrar); ${(MARCO_HISTORY.find(h => h.gw === GW_META.last) || {}).points} pts (24 ficaram no banco), e perdeste o H2H 54-58 com o marco milhano. Na J${GW_META.next} defrontas o Nelson Rodrigues. <b>A vigiar:</b> o <b>Jackson</b> (82, 73 e 59 minutos nas J12-J14, ≈${e(166)} pts esperados) e o <b>Mbeumo</b> (45, 45 e 75 minutos).`; }
'''
s = s[:a] + NEW + s[b:]
H.write_text(s, encoding='utf-8', newline='\n')
print('J15 aplicado')

"""J17 (22 dez 2026): recomendações e textos da J17 (deadline sáb 26 dez, 11:00 em Lisboa).
Medido com a app (ftCompare / regra FT_RULE da V66; Wildcard com procura própria a contar com o banco), dados de 22 dez:
  Bruno (2 grátis): guardar 15.7 · usar 1 (Evanilson → Calvert-Lewin) 17.6 (≈+1.8) · usar 2 (mais Calafiori → Muharemović)
         18.4 (≈+2.6 pelas duas) → nenhuma passa dos 2 pts POR TROCA → GUARDAR (3 grátis na J18). Capitão Haaland (≈6.1).
         Free Hit: J17 ≈+5.2, J18 ≈+7.2, J19 ≈+6.2 → J18.
  Marco (1 grátis; Wildcard, Bench Boost e Free Hit por usar até à J19 = um por jornada). Ganho nas J17-J21 contra não usar
         nada: FH17·WC18·BB19 ≈+34.4 · WC17·FH18·BB19 ≈+34.0 · WC17·BB18·FH19 ≈+33.1 (empate); as que começam pelo Bench
         Boost ≈+28. Escolhida WC17 (resolve já o Mateta e deixa o Free Hit para a J18, três dias depois da J17).
         Sem chip: guardar a grátis (Raya → Trafford só ≈+1.6).
Uso (a partir da raiz): python3 _build/patches/patch_j17.py"""
import re
from pathlib import Path

H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep_re(pat, b):
    global s
    m = re.search(pat, s, re.S)
    assert m, pat[:90]
    s = s[:m.start()] + b + s[m.end():]


WC = [385, 572, 4, 334, 504, 60, 534, 127, 15, 453, 367, 483, 411, 166, 346]
rep_re(r"  const SUGGESTED_MOVES = \{\n.*?\n  \};\n",
       "  const SUGGESTED_MOVES = {\n"
       "    bruno: {transfers: [], optional: [], alt: {why: 'Evanilson → Calvert-Lewin (o Evanilson leva três jornadas seguidas de 2 pts; o Calvert-Lewin fez 13 e 11 em duas das últimas três). Não é a sugestão porque, contra guardar as grátis, só ganha ≈+1.8 em 5 jornadas — abaixo dos 2 pts que a app pede', transfers: [{out: 79, in: 346}]}},   // J17: guardar as 2 grátis (3 na J18)\n"
       f"    marco: {{transfers: [], optional: [], cap: 411, vice: 166, wc: {WC}, alt: {{why: 'Sem Wildcard: guardar a grátis (a melhor troca, Raya → Trafford, só dá ≈+1.6 em 5 jornadas). Os 3 chips têm de ser usados até à J19, um por jornada', transfers: []}}}},  // J17: Wildcard, a contar com o Bench Boost da J19\n"
       "  };\n")
rep_re(r"  // J\d+ \([^)]*\): RECOMENDAÇÕES[^\n]*\n  const SUBS = \[.*?\n  \];\n",
       "  // J17 (22 dez 2026): RECOMENDAÇÕES — nada disto está aplicado ao plantel (sexta lição). Bruno guarda as duas grátis.\n"
       "  const SUBS = [\n  ];\n")
rep_re(r"  const CAPTAIN_CHANGE = (?:\{.*?\}|null);[^\n]*\n", "  const CAPTAIN_CHANGE = null;   // J17: o capitão continua a ser o Haaland (vai a Newcastle)\n")
rep_re(r"  const CAPTAIN_RISK = \[\n.*?\n  \];\n",
       "  const CAPTAIN_RISK = [\n"
       "    {name:\"Erling Haaland\", profile:\"Escolha segura\", note:\"vai a Newcastle (sábado, 20:00), que não tem o Wissa e tem o Burn em dúvida; marcou dois ao Hull. ≈6.7 pts esperados no FPL Copilot, o 1.º da jornada.\"},\n"
       "    {name:\"Bruno Fernandes\", profile:\"Diferencial\", note:\"recebe o Forest no domingo; 15 pts na J16 no campo do Arsenal. ≈6.2 no FPL Copilot e à frente do Haaland no Beat FPL. Nenhum dos dois o tem.\"},\n"
       "    {name:\"Florian Wirtz\", profile:\"Meio-termo\", note:\"vai a Hull (sábado, 17:30); 3.º no FPL Copilot (≈5.8). Está nos dois plantéis.\"},\n"
       "  ];\n")
rep_re(r"  const CHIP_PLAN = \{\n.*?\n  \};\n",
       "  const CHIP_PLAN = {\n"
       "    17: {why: 'Sem chip (Bruno): o Free Hit rende menos nesta jornada (≈+5.2) do que na J18 (≈+7.2). Guarda as duas grátis.', marco: {chip: 'wc', why: 'Wildcard (Marco): faltam três jornadas para o fim da 1.ª metade e três chips por usar, um em cada. Começar pelo Wildcard ou pelo Free Hit dá praticamente o mesmo (≈+33 a ≈+34 pts esperados nas J17-J21 contra não usar nada; contas de 22 dez); começar pelo Bench Boost rende menos (≈+28). Escolhemos o Wildcard já: resolve o Mateta, que está em dúvida, e deixa o Free Hit para a J18, três dias depois. A equipa foi escolhida a contar com o banco da J19.'}},\n"
       "    18: {chip: 'fh', why: 'Free Hit (Bruno): pelas contas de 22 dez é a jornada em que mais rende (≈+7.2; J17 ≈+5.2, J19 ≈+6.2) — joga-se três dias depois da J17, com muita rotação.', marco: {chip: 'fh', why: 'Free Hit (Marco): a J18 é a jornada em que mais rende (≈+6.2 face ao plantel atual) e a equipa do Wildcard volta intacta na J19 para o Bench Boost.'}},\n"
       "    19: {end: true, why: 'Último prazo dos chips da 1.ª metade: deadline sex 1 jan 2027, 18:30 em Lisboa — o que sobrar perde-se.', marco: {chip: 'bb', why: 'Bench Boost (Marco): a última jornada para o usar (deadline sex 1 jan 2027, 18:30). O banco da equipa do Wildcard vale ≈16 pts esperados na J19 (contas de 22 dez).'}},\n"
       "  };\n")
rep_re(r"const KNOWN_CHIP_PLAN = \{.*?\};", "const KNOWN_CHIP_PLAN = {5191766: {freehit: 18}, 1973102: {wildcard: 17, freehit: 18, bboost: 19}};")
rep_re(r"  document\.getElementById\('chip-advice'\)\.innerHTML = `.*?`;\n",
       "  document.getElementById('chip-advice').innerHTML = `<b>Nenhum chip nesta jornada.</b> Resta-te o <b>Free Hit</b>: pelas contas de 22 dez rende mais na <b>J18</b> (≈+7.2 face ao onze do plantel; J17 ≈+5.2, J19 ≈+6.2), que se joga três dias depois da J17, com muita rotação. Tem de ser usado até ao deadline da J19 (sex 1 jan 2027, 18:30); depois perde-se.`;\n")
if "os quartos de final jogaram-se a 15-17 dez" not in s: rep_re(r"Taça da Liga: 4\.ª eliminatória a 27-29 out; os quartos de final são na semana de 14 dez.*?quando forem conhecidos\.",
       "Taça da Liga: os quartos de final jogaram-se a 15-17 dez; as meias-finais (Everton-City e Liverpool-Palace) são nas semanas de 11 jan e 1 fev, depois da J19.")

a = s.index("      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');")
b = s.index("    } catch (e) { console.error(e); }\n  }\n  v53Texts();")
NEW = r'''      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');
      const mv = SUGGESTED_MOVES.bruno.transfers, X = pickXi(squadOf('bruno').filter(Boolean).map(p => { const t = mv.find(x => x.out === p.id); return t ? P(t.in) : p; }), 0);
      if (el) el.innerHTML = `
        <li><b>Quando: até sábado 26 dez às 11:00.</b><span>A J${GW_META.next} começa às 12:30 (Aston Villa-Leeds); o Hull-Liverpool é às 17:30 e o Newcastle-Man City às 20:00. A J${GW_META.next + 1} fecha logo na terça, 29 dez, às 18:00.</span></li>
        <li><b>Transferências: guarda as duas grátis (ficas com 3 na J${GW_META.next + 1}).</b><span>A melhor troca, Evanilson → Calvert-Lewin (≈${e(79)} contra ≈${e(346)}), só ganha ≈+1.8 em cinco jornadas contra guardar; com uma segunda, Calafiori → Muharemović, as duas juntas dão ≈+2.6. Pedimos mais de 2 pts por cada troca, por isso guarda. E na J18 vais usar o Free Hit, por isso uma troca feita agora só contava na J${GW_META.next} antes da J19. O Calafiori não saiu do banco na J${GW_META.last}: é o primeiro a vender quando gastares uma.</span></li>
        <li><b>Capitão: ${shortName(X.cap.name)} (≈${v53f1(epAt(X.cap, 0))}), vice ${shortName(X.vice.name)} (≈${v53f1(epAt(X.vice, 0))}).</b><span>O Haaland marcou dois ao Hull e vai a Newcastle, que não tem o Wissa e tem o Burn em dúvida. É o último jogo de sábado.</span></li>
        <li><b>Onze: banco ${[...X.benchGk, ...X.benchOut].map(p => shortName(p.name)).join(' → ')}.</b><span>O Alysson fez 15 pts no teu banco na J${GW_META.last}, mas não está no onze provável do Villa: confirma antes do deadline. Sem chip nesta jornada: o Free Hit fica para a J18 (ver Chips).</span></li>`;
      const n = document.getElementById('bruno-todo-note'); if (n) n.textContent = `Deadline: ${GW_META.deadlineLabel} em Lisboa. Guarda as duas grátis (3 na J${GW_META.next + 1}); nenhum chip nesta jornada; plano: Free Hit na J18.`; }
  { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0));
  document.getElementById('transfer-advice').innerHTML = `Tens <b>${FREE_TRANSFERS} transferências grátis</b> para a J${GW_META.next} (na J${GW_META.last} guardaste a tua). Sugestão: <b>guardar as duas</b> — chegas à J${GW_META.next + 1} com 3. A melhor troca, Evanilson → Calvert-Lewin, dá ≈${e(346)} contra ≈${e(79)} na J${GW_META.next} (≈${e5(346)} vs ≈${e5(79)} em cinco jornadas), mas, contando com o que vale ter mais uma grátis guardada, o ganho fica em ≈+1.8 — abaixo dos 2 pts que pedimos por troca. No cartão da jornada do Resumo, «Usar ou guardar? Comparar» refaz estas contas com os dados do momento.`; }
  { const H = HISTORY.find(h => h.gw === GW_META.last) || {};
  document.getElementById('gw2-suggestion').innerHTML = `
    <b>O que aconteceu na J${GW_META.last}:</b> ${H.points} pts (média ${H.avgPoints}). Guardaste a grátis; capitão Haaland (13 pts, 26 a dobrar); o De Cuyper fez 14. O van Hecke entrou pelo Calafiori, que não jogou, e o Alysson fez 15 no banco. ${(R => R ? `No H2H ${R.mine > R.theirs ? 'ganhaste' : R.mine < R.theirs ? 'perdeste' : 'empataste'} ${R.mine}-${R.theirs} com o ${R.opp}.` : '')(((GW_META.h2h.bruno || {}).results || []).find(r => r.gw === GW_META.last))}
    <br><br>
    <b>Para a J${GW_META.next} (deadline ${GW_META.deadlineLabel} em Lisboa):</b> no H2H defrontas o rui moreira.
    <br><br>
    Recomendação: <b>guardar as duas grátis</b> (ficas com 3 para a J${GW_META.next + 1}); capitão <b>Haaland</b>; <b>sem chip</b> — o Free Hit fica para a J18.
  `; }
    { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0));
    const WC = SUGGESTED_MOVES.marco.wc.map(P), wcX = pickXi(WC, 0), mSq = squadOf('marco').filter(Boolean);
    let w5 = 0, m5 = 0; HZ.forEach((g, i) => { w5 += xiValueW(WC, i); m5 += xiValueW(mSq, i); });
    const wcCost = WC.reduce((t, p) => t + p.price, 0).toFixed(1), mBud = (SQUAD_STATE.marco.bank + SQUAD_STATE.marco.players.reduce((t, x) => t + x.sell, 0)).toFixed(1);
    document.getElementById('marco-todo-list').innerHTML = `
      <li><b>Chip: Wildcard nesta jornada.</b><span>Tens três chips (Wildcard, Free Hit e Bench Boost) e três jornadas para os usar: a partir de agora é um em cada uma, ou perde-se. Wildcard já, Free Hit na J18 e Bench Boost na J19 rende ≈+34 pts esperados nas J${HZ[0]}-J${HZ[HZ.length - 1]} contra não usar nada. Só o onze da equipa nova dá ≈${v53f1(w5)} nas cinco jornadas, contra ≈${v53f1(m5)} do plantel atual.</span></li>
      <li><b>A equipa do Wildcard (£${wcCost}M de £${mBud}M):</b><span>${wcX.xi.map(p => shortName(p.name)).join(', ')}; banco ${[...wcX.benchGk, ...wcX.benchOut].map(p => shortName(p.name)).join(', ')}. Foi escolhida a contar com o Bench Boost da J19, por isso tem os 15 a jogar. Contas de 22 dez: volta a ver a app na véspera, porque muda com as notícias.</span></li>
      <li><b>Capitão: Haaland (≈${e(411)}), vice Jackson (≈${e(166)}).</b><span>O Haaland marcou dois ao Hull e vai a Newcastle, no último jogo de sábado.</span></li>
      <li><b>Depois:</b><span>Free Hit na J18 (terça, 29 dez) e Bench Boost na J19, com um banco de ≈16 pts esperados. Trocar a ordem (Free Hit agora, Wildcard na J18 e Bench Boost na J19) dá o mesmo ≈+34: serve se quiseres ver as lesões antes de montar a equipa.</span></li>
    `;
    document.getElementById('marco-todo-note').textContent = `Plano de chips: Wildcard na J17, Free Hit na J18 e Bench Boost na J19; os chips da 1.ª metade perdem-se depois da J19 (sex 1 jan 2027, 18:30). Deadline: ${GW_META.deadlineLabel} em Lisboa.`;
    document.getElementById('marco-subs-note').innerHTML = `<b>O que mudou na J${GW_META.last} (confirmado no site da FPL):</b> Barnes → Ødegaard, sem custo (o Wildcard ficou por usar); capitão Haaland (13 pts, 26 a dobrar); ${(MARCO_HISTORY.find(h => h.gw === GW_META.last) || {}).points} pts; ${(R => R ? `no H2H ${R.mine > R.theirs ? 'ganhaste' : R.mine < R.theirs ? 'perdeste' : 'empataste'} ${R.mine}-${R.theirs} com o ${R.opp}` : '')(((GW_META.h2h.marco || {}).results || []).find(r => r.gw === GW_META.last))}. O Barnes, que saiu, fez 18 pts. Na J${GW_META.next} defrontas o Pedro Bengalinha. <b>A vigiar:</b> o <b>Mateta</b> (saiu agarrado à coxa em Sunderland, 75% na FPL) e o <b>Palmer</b> (28 minutos por causa de uma constipação).`; }
'''
s = s[:a] + NEW + s[b:]
# ---------- «Usar ou guardar»: os 2 pts são por cada troca a mais (antes, usar as duas passava com ≈+2.6 pelas duas juntas) ----------
A = "if (Math.round((r.tot - rec.tot) * 10) / 10 > FT_RULE) rec = r;"
if A in s:
    s = s.replace(A, "if (Math.round((r.tot - rec.tot) * 10) / 10 > FT_RULE * (r.n - rec.n)) rec = r;")
    s = s.replace("se ela render MAIS de FT_RULE pts (no empate, guarda)", "se render MAIS de FT_RULE pts por cada troca a mais (no empate, guarda)")
    s = s.replace("Uma troca a mais só é recomendada se render mais de ${FT_RULE} pts nas 5 jornadas", "Cada troca a mais só é recomendada se render mais de ${FT_RULE} pts nas 5 jornadas")

# ---------- a tabela «Pontos esperados» do plantel era escrita antes da calibração e dizia outros números (Haaland 7.2 em vez de 6.1) ----------
if 'function j17Tabela' not in s:
    k = "  applyCalibration();\n  renderHistKpi();\n"
    assert s.count(k) == 1
    s = s.replace(k, """  applyCalibration();
  // J17: as tabelas antigas do plantel são escritas antes da calibração; aqui ficam com os mesmos pontos esperados do resto da app
  function j17Tabela(body, m, tot) {
    const el = document.getElementById(body); if (!el) return;
    const X = pickXi(squadOf(m).filter(Boolean), 0), xi = new Set(X.xi.map(p => p.id)), mx = Math.max(...X.xi.map(p => epAt(p, 0)));
    el.querySelectorAll('tr').forEach(tr => {
      const nm = tr.querySelector('.player-name'), p = nm && FULL_POOL_BY_NAME[nm.textContent]; if (!p) return;
      const v = epAt(p, 0), val = tr.querySelector('.ep-val'), bar = tr.querySelector('.ep-bar-fill'), full = tr.querySelector('.why .full'), pos = tr.children[2];
      if (val) val.textContent = f1(v);
      if (bar) bar.style.width = Math.round(v / mx * 100) + '%';
      if (pos) pos.textContent = xi.has(p.id) ? 'titular' : 'suplente';
      if (full) full.innerHTML = full.innerHTML.replace(/≈[\\d.]+ pts esperados/, `≈${f1(v)} pts esperados`);
    });
    const sum = X.xi.reduce((a, p) => a + epAt(p, 0), 0), cap = epAt(X.cap, 0), put = (id, t) => { const e = document.getElementById(id); if (e) e.textContent = t; };
    put(tot, '≈ ' + (sum + cap).toFixed(0) + ' pts');
    if (m === 'bruno') { put('pts-sub-xi-jornada', f1(sum) + ' pts'); put('pts-sub-cap-jornada', '+' + f1(cap) + ' pts (' + shortName(X.cap.name) + ')'); }
  }
  try { j17Tabela('pts-body-jornada', 'bruno', 'pts-total-jornada'); j17Tabela('marco-pts-body', 'marco', 'marco-pts-total'); } catch (e) { console.error(e); }
  renderHistKpi();
""")
if "'Diego Gómez Amarilla': " not in s:
    s = s.replace("  const SHORT_NAME = {\n", "  const SHORT_NAME = {\n    'Diego Gómez Amarilla': 'D. Gómez',\n", 1)

# ---------- Laboratório: a troca de exemplo respeita o máximo de 3 por clube e o preço (o guia do Marco propunha um 4.º do Brighton) ----------
A = "p.cls === 'mid' && !ps.includes(p) && p.status === 'a' && p.price <= mid.price + 0.5)"
if A in s:
    s = s.replace(A, "p.cls === 'mid' && !ps.includes(p) && p.status === 'a' && p.price <= mid.price && ps.filter(q => q !== mid && q.team === p.team).length < 3)")

# ---------- jornada fechada pela FPL: o Duelo usa os pontos oficiais, não os do último ficheiro ao vivo (dizia 74-80 com 77-80 oficial) ----------
A = "if (AV.d && +AV.d.event === g && AV.d.entries[e] && !(AV.d.finished && AV.d.checked)) { const t = avTeam(e); if (t) return {v: t.net, live: true}; }"
if A in s:
    s = s.replace(A, A.replace("!(AV.d.finished && AV.d.checked))", "!(AV.d.finished && AV.d.checked) && !pgFinal(g))"))

H.write_text(s, encoding='utf-8', newline='\n')
print('J17 aplicado')

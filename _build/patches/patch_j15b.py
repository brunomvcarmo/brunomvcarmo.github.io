"""J15 (10 dez 2026, mais tarde): o Bruno confirmou que fez Doku → Dango Ouattara (£6,2M) para a J15 — a grátis foi
usada (0 grátis; 1 na J16; banco £1,5M). A troca está em _build/research/confirmadas.json (o gen25.py aplica-a ao
SQUAD_STATE até o deadline passar). Textos do Bruno reescritos; sem alternativa (já não tem grátis).
Contas de 10 dez: Ouattara ≈3,2 na J15 (vai a Fulham) contra ≈2,5 do Doku; ≈16,2 vs ≈12,3 nas 5 jornadas.
Uso (a partir da raiz, depois do patch_j15.py): python3 _build/patches/patch_j15b.py"""
import re
from pathlib import Path

H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep_re(pat, b):
    global s
    m = re.search(pat, s, re.S)
    assert m, pat[:90]
    s = s[:m.start()] + b + s[m.end():]


rep_re(r"    bruno: \{transfers: \[\], optional: \[\], alt: \{why: 'Doku → Barnes.*?\n",
       "    bruno: {transfers: [], optional: []},   // J15: já fez Doku → Dango Ouattara (confirmado a 10 dez); 0 grátis\n")
rep_re(r"    15: \{why: 'Sem chip \(Bruno\): guarda a grátis e chega à J16 com 2\.'",
       "    15: {why: 'Sem chip (Bruno): já usaste a grátis (Doku → Dango Ouattara); 1 grátis na J16.'")

a = s.index("      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');")
b = s.index("  { const H = HISTORY.find(h => h.gw === GW_META.last) || {};\n  document.getElementById('gw2-suggestion')")
NEW = r'''      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5 = id => v53f1(P(id).epH.reduce((a, b) => a + b, 0)), el = document.getElementById('bruno-todo-list');
      const X = pickXi(squadOf('bruno').filter(Boolean), 0);
      if (el) el.innerHTML = `
        <li><b>Quando: até sábado 12 dez às 13:30.</b><span>A J${GW_META.next} começa às 15:00 (Liverpool-Leeds, Ipswich-Newcastle, Fulham-Brentford) e o Man City-Chelsea é às 17:30. Vê os onzes prováveis antes de confirmar o onze.</span></li>
        <li><b>Transferência feita: Doku → Dango Ouattara ✓</b><span>Usaste a tua grátis (sem custo). O Ouattara (£${P(95).price.toFixed(1)}M, Brentford, vai a Fulham) tem ≈${e(95)} pts esperados na J${GW_META.next} contra ≈${e(400)} do Doku (≈${e5(95)} vs ≈${e5(400)} nas próximas cinco). Ficas com £${SQUAD_STATE.bruno.bank.toFixed(1)}M no banco e 1 grátis na J${GW_META.next + 1}.</span></li>
        <li><b>Capitão: ${shortName(X.cap.name)} (≈${v53f1(epAt(X.cap, 0))}), vice ${shortName(X.vice.name)} (≈${v53f1(epAt(X.vice, 0))}).</b><span>O Haaland recebe o Chelsea. O Isak recebe o Leeds, mas o Liverpool joga sem o Mac Allister e o Barcola (castigados) e talvez sem o Van Dijk.</span></li>
        <li><b>Onze: banco ${[...X.benchGk, ...X.benchOut].map(p => shortName(p.name)).join(' → ')}.</b><span>Sem chip esta semana: o Free Hit fica para a J19 (ver Chips).</span></li>`;
      const n = document.getElementById('bruno-todo-note'); if (n) n.textContent = `Deadline: ${GW_META.deadlineLabel} em Lisboa. Troca feita (Doku → Ouattara); 1 grátis na J${GW_META.next + 1}; nenhum chip esta semana; plano: Free Hit na J19.`; }
  { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0));
  document.getElementById('transfer-advice').innerHTML = `Já usaste a transferência grátis da J${GW_META.next}: <b>Doku → Dango Ouattara</b> (sem custo). O Ouattara tem ≈${e(95)} pts esperados contra ≈${e(400)} do Doku, que jogou só 24 minutos na J${GW_META.last}. Não faças mais trocas esta semana (cada uma custaria −4); na J${GW_META.next + 1} tens 1 grátis.`; }
'''
s = s[:a] + NEW + s[b:]
rep_re(r"    Recomendação: <b>guardar a grátis</b> \(ficas com 2 para a J\$\{GW_META\.next \+ 1\}\); capitão <b>Haaland</b>; <b>sem chip</b> — o Free Hit fica para a J19\.\n",
       "    Já fizeste <b>Doku → Dango Ouattara</b> (a grátis desta jornada; 1 grátis na J${GW_META.next + 1}). Capitão <b>Haaland</b>; <b>sem chip</b> — o Free Hit fica para a J19.\n")
H.write_text(s, encoding='utf-8', newline='\n')
print('J15b aplicado')

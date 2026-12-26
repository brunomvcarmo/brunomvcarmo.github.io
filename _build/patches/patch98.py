"""V98 (26 dez 2026): depois do deadline a app diz o que o gestor fez mesmo: a chip ativa no topo dos Chips, «O que fizeste na J<n>» à vista nas
Transferências, sem «a app sugere» com o capitão real, trocas em cadeia do Wildcard resumidas; o tutorial salta os passos do plano (escondido)."""
from pathlib import Path
H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')
assert 'function v98Done' not in s, 'o patch98 já foi aplicado'
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:90], s.count(a)); s = s.replace(a, b)
# Chips: a resposta do topo com a chip real
rep("    const nx = Object.keys(P).map(Number).sort((a, b) => a - b).find(k => k > g && P[k].chip && !P[k].used);\n    el.innerHTML = `",
    """    const nx = Object.keys(P).map(Number).sort((a, b) => a - b).find(k => k > g && P[k].chip && !P[k].used);
    if (v52After()) {   // V98: a jornada já começou: o que ficou ativo no site
      const c = (LEAGUE_SQUADS[CMP_ENTRY[mgr]] || {})['chip' + g];
      el.innerHTML = `<div class="v89-cv-k">Na J${g}</div><div class="v89-cv-v">${c ? `<b>${CHIP_PT[c] || c}</b> ativo` : '<b>Sem chip</b>'}</div><p class="note">${nx ? `A seguir, pelo plano de antes do deadline: ${CHIP_NAMES[P[nx].chip]} na J${nx}. ` : ''}O plano novo vem com a atualização da J${g + 1}.</p>`; return;
    }
    el.innerHTML = `""")
# o texto do Contexto não volta a «sugerir» depois do deadline
rep("<br><br>A app sugere: <b>${big ? pl93Nm(chip)", "${v52After() ? '' : `<br><br>A app sugere: <b>${big ? pl93Nm(chip)")
rep("(${pl93And(rest.map(x => `${pl93Nm(P.o[x])} na J${x}`))})` : ''}`}.`);", "(${pl93And(rest.map(x => `${pl93Nm(P.o[x])} na J${x}`))})` : ''}`}.`}`);")
rep("<b>Para a J${g} (deadline ${GW_META.deadlineLabel} em Lisboa):</b> no H2H", "<b>${v52After() ? `J${g} (a decorrer)` : `Para a J${g} (deadline ${GW_META.deadlineLabel} em Lisboa)`}:</b> no H2H")
# trocas em cadeia (A → B e depois B → C) contam como A → C; quem saiu e voltou não aparece
rep("const tr = D ? (D.transfers || []).filter(t => t[0] === g) : null, H = D", "const tr = D ? v98Net((D.transfers || []).filter(t => t[0] === g)) : null, H = D")
rep("  function v82Done(m) {\n", """  function v98Net(L) {   // [jornada, entrou, saiu, …] → só o resultado final, por posição
    const c = {}; L.forEach(t => { c[t[1]] = (c[t[1]] || 0) + 1; c[t[2]] = (c[t[2]] || 0) - 1; });
    const cl = id => (FULL_POOL_BY_ID[id] || {}).cls, I = Object.keys(c).filter(i => c[i] > 0).map(Number), O = Object.keys(c).filter(i => c[i] < 0).map(Number);
    return O.map(o => { const k = I.findIndex(i => cl(i) === cl(o)); return [L[0][0], I.splice(k < 0 ? 0 : k, 1)[0], o]; });
  }
  function v82Done(m) {
""")
# «O que fizeste» no topo das Transferências
rep("  var V97_READY = true;\n", """  function v98Done() {
    const n = document.getElementById('v52-note'); let el = document.getElementById('v98-done');
    if (!v52After() || !n) { if (el) el.remove(); return; }
    const L = document.getElementById(curMgr() + '-todo-list'); if (!L) return;
    if (!el) { el = document.createElement('section'); el.className = 'card'; el.id = 'v98-done'; } if (n.nextElementSibling !== el) n.after(el);
    el.innerHTML = `<h2>O que fizeste na J${GW_META.next}</h2><ol class="todo-list">${L.innerHTML}</ol>`;
  }
  var V97_READY = true;
""")
rep("[v97Cal, v97Gaps, v97Budget, v97Quiet, v97Names].forEach", "[v97Cal, v97Gaps, v97Budget, v98Done, v97Quiet, v97Names].forEach")
rep("#pl93, #v89-chipv, #pl-body,", "#pl93, #v89-chipv, #v52-note, #v98-done, #pl-body,")
# tutorial: depois do deadline o plano e a troca sugerida estão escondidos
rep("    L = L.filter(x => !x.labTut);\n", "    L = L.filter(x => !x.labTut && !(v52After() && (x.id === 'plano93' || x.id === 'sug')));\n")
H.write_text(s, encoding='utf-8', newline='\n'); print('V98 aplicado')

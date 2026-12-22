"""V93 (22 dez 2026): planeador de trocas e chips num só plano, pedido pelo Bruno.

- Um só motor (v93.js, `pl93Search`) para as trocas, as chips, o «Usar ou guardar?» e o Plano automático; saem as contas antigas
  (`autoPlan`/`ftCompare` da V66), que não sabiam das chips.
- `SUGGESTED_MOVES`, `CHIP_PLAN`, `KNOWN_CHIP_PLAN`, `SUBS`, `CAPTAIN_CHANGE` e os textos com contas saem da `const PLANO`
  (_build/pool/plano.py); as frases de opinião e o «Risco do capitão» vêm da `const NOTAS_J` (_build/research/notas_jornada.json).
- Cartão «Trocas e chips num só plano» em Chips. O conselho guardado do Laboratório passa a levar a chip e a equipa dela.

Aplica-se ao index.html da V92 (com a J17); recusa correr duas vezes. Depois: python3 _build/pool/plano.py
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
assert '/* ===== V93: planeador' not in s, 'o patch93 já foi aplicado'
assert "var APP_VERSION = 'V92';" in s, 'aplicar primeiro o patch92'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a))
    s = s.replace(a, b)


def corta(ini, fim, novo):
    """troca tudo desde `ini` (incluído) até `fim` (excluído)"""
    global s
    assert s.count(ini) == 1, (ini[:90], s.count(ini))
    i = s.index(ini); j = s.index(fim, i)
    s = s[:i] + novo + s[j:]


# ---------- sugestões, chips e previsão da liga: saem do plano ----------
corta('  // Trocas sugeridas para a jornada seguinte. NÃO estão', '  const PITCH_MODE = ', '''  // Sugestões para a jornada seguinte. NÃO estão aplicadas ao plantel (sexta lição): só mudam o que o campo mostra no modo
  // "Com a troca sugerida". V93: preenchidas com a PLANO (pl93ApplyMoves). Para mandar à mão: {manual: true, transfers: […], …}.
  const SUGGESTED_MOVES = {
    bruno: {transfers: [], optional: []},
    marco: {transfers: [], optional: []},
  };
  try { pl93ApplyMoves(); } catch (e) { console.error(e); }
''')
corta('  const CHIP_PLAN = {\n', '  const CP_GWS = ', '''  const CHIP_PLAN = {   // V93: preenchido com a PLANO (pl93ApplyChips); isto é só o que fica sem plano
    [GW_META.next]: {why: 'O plano de chips desta jornada ainda não está feito.'},
  };
  try { pl93ApplyChips(); } catch (e) { console.error(e); }
''')
m = re.search(r'^  const KNOWN_CHIP_PLAN = .*;\n', s, re.M); assert m
s = s[:m.start()] + '  const KNOWN_CHIP_PLAN = {5191766: {}, 1973102: {}};   // V93: do plano de cada um (pl93ApplyKnown)\n  try { pl93ApplyKnown(); } catch (e) { console.error(e); }\n' + s[m.end():]

# ---------- cartões da jornada ----------
corta('  const CAPTAIN_RISK = [\n', "  document.getElementById('captain-risk-body')", '''  // V93: as leituras do capitão estão em _build/research/notas_jornada.json («risco»)
  const CAPTAIN_RISK = typeof NOTAS_J !== 'undefined' && NOTAS_J.gw === GW_META.next ? NOTAS_J.risco || [] : [];
''')
corta('  // J17 (22 dez 2026): RECOMENDAÇÕES', '  function v53f1(v)', '  // V93: preenchidas com o plano (pl93Texts). RECOMENDAÇÕES — nada disto está aplicado ao plantel (sexta lição).\n  var SUBS = [];\n')
m = re.search(r'^  const CAPTAIN_CHANGE = .*\n', s, re.M); assert m
s = s[:m.start()] + '  var CAPTAIN_CHANGE = null;\n' + s[m.end():]
m = re.search(r"^  document\.getElementById\('chip-advice'\)\.innerHTML = .*\n", s, re.M); assert m
s = s[:m.start()] + s[m.end():]
corta("      { const P = id => FULL_POOL_BY_ID[id], e = id => v53f1(epAt(P(id), 0)), e5", "    } catch (e) { console.error(e); }\n  }\n  v53Texts();", '      pl93Texts();   // V93: tudo o que tem contas sai do plano\n')

# ---------- contas antigas (V66): fora ----------
corta('  function autoPlan(mgr, mode, opt) {\n', '  function ftAt(ft0, moves, gw)', '')
corta('  function ftCompare(mgr) {\n', '  // o Plano automático com a regra', '')
rep("e uma grátis guardada dá margem para lesões e jornadas a meio da semana.</p>`;", "e uma grátis guardada dá margem para lesões e jornadas a meio da semana.${C.o && Object.keys(C.o).length ? ` Já conta com ${pl93And(pl93Seq(C.o))}.` : ''}</p>`;")

# ---------- Laboratório e Decisões: a chip aconselhada conta (uma vez por metade) ----------
rep("    const rows = [], states = {}; let total = 0;\n", "    const rows = [], states = {}, CH = new Set(); let total = 0;\n")
rep("      row.hits = Math.max(0, row.done.length - T.ft) * 4;\n      T.ft = Math.min(5, Math.max(0, T.ft - row.done.length) + 1);\n      if (A) {\n",
    "      const use = pl93Use(T, G.mode === 'advice' ? A : null, CH, g), team = !!(use && use.old); if (use) row.chip = use.c;   // V93: a chip aconselhada\n      const undo = () => { if (team && use.c === 'fh') Object.assign(T, use.old); T.chip = null; };\n      row.hits = team ? 0 : Math.max(0, row.done.length - T.ft) * 4;\n      if (!team) T.ft = Math.min(5, Math.max(0, T.ft - row.done.length) + 1);\n      if (A && !team) {\n")
rep("      if (!H) { row.pending = true; rows.push(row); continue; }", "      if (!H) { undo(); row.pending = true; rows.push(row); continue; }")
rep("      const sc = labScore(T, H);\n      total += sc.total - row.hits;", "      const sc = labScore(T, H); undo();\n      total += sc.total - row.hits;")
rep("    const rows = [];\n    for (let g = gs[0]; g <= L; g++) {\n      if (real[g] == null) continue;", "    const rows = [], CH = new Set();\n    for (let g = gs[0]; g <= L; g++) {\n      if (real[g] == null) continue;")
rep("      if (!T.xi.includes(T.cap)) T.cap = T.xi[0];\n      if (!T.xi.includes(T.vice) || T.vice === T.cap) T.vice = T.xi.find(id => id !== T.cap);\n      const hits = ",
    "      const use = pl93Use(T, A, CH, g);   // V93: a chip aconselhada\n      if (!T.xi.includes(T.cap)) T.cap = T.xi[0];\n      if (!T.xi.includes(T.vice) || T.vice === T.cap) T.vice = T.xi.find(id => id !== T.cap);\n      const hits = use && use.old ? 0 : ")
rep("rows.push({g, app: sc.total - hits, real: real[g], done, hits, cap: T.cap});", "rows.push({g, app: sc.total - hits, real: real[g], done, hits, cap: T.cap, chip: use ? use.c : null});")
rep("a troca, o onze e o capitão que a app aconselhava (com −4 por troca a mais), contra o que fizeste.", "a troca, a chip, o onze e o capitão que a app aconselhava (com −4 por troca a mais), contra o que fizeste. Uma chip que a app repetiu por não a teres usado só conta na primeira vez.")
rep("(r.hits ? ` (−${r.hits})` : '') : 'sem trocas'} · cap. ${n(r.cap)}`}</td>", "(r.hits ? ` (−${r.hits})` : '') : r.chip === 'wc' ? 'equipa nova' : r.chip === 'fh' ? 'equipa só para a jornada' : 'sem trocas'}${r.chip ? ` · <b>${pl93Nm(r.chip)}</b>` : ''} · cap. ${n(r.cap)}`}</td>")

rep("alt.innerHTML = `Alternativa: <b>${mv}</b> — ≈${sgn(A.g1)} na J${GW_META.next} · ≈${sgn(A.g5)} em ${HZ.length} jornadas.", "alt.innerHTML = `Alternativa: <b>${mv}</b> — ≈${sgn(A.g1)} na J${GW_META.next}${M.alt.gain != null ? ` · ≈${sgn(M.alt.gain)} em ${HZ.length} jornadas contra guardar` : ` · ≈${sgn(A.g5)} em ${HZ.length} jornadas`}.")
rep("— ≈${sgn(A.g1)} na J${GW_META.next} e ≈${sgn(A.g5)} nas próximas ${HZ.length}${mv.length ?", "— ≈${sgn(A.g1)} na J${GW_META.next}${M.alt.gain != null ? '' : ` e ≈${sgn(A.g5)} nas próximas ${HZ.length}`}${mv.length ?")
# Chips: «Usar algum chip nesta jornada?» era a mesma resposta do topo (V89), agora com o porquê lá
rep('''            <section class="card">
              <h2>Usar algum chip nesta jornada?</h2>
              <p class="prose" id="chip-advice"></p>
            </section>
''', '')
rep("{id: 'chips', ix: 'semana/chips', since: 'V27', sel: '#chip-plan',", "{id: 'chips', ix: 'semana/chips', pre: () => v72Open('v93-cp'), since: 'V27', sel: '#chip-plan',")

# gráfico das Decisões: o número da app ficava cortado em cima quando as duas linhas acabam juntas
rep("const ys = v => H - 18 - (v - lo) * (H - 30) / (hi - lo || 1);\n    const line = k => R.map(", "const ys = v => H - 18 - (v - lo) * (H - 42) / (hi - lo || 1);\n    const line = k => R.map(")
# pesquisa
m = re.search(r'(\{"v": "semana", "s": "chips"[^}]*"syn": \[)', s); assert m
s = s[:m.end()] + '"plano de trocas e chips", "ordem das chips", "planeador", ' + s[m.end():]

rep("${S.cap ? (S.cap === X.cap.id ? 'O mesmo que a app sugeria.' : `A app sugeria o ${nm(S.cap)}.`) : 'Dados oficiais da FPL.'}", "${S.cap || S.pcap ? ((S.cap || S.pcap) === X.cap.id ? 'O mesmo que a app sugeria.' : `A app sugeria o ${nm(S.cap || S.pcap)}.`) : 'Dados oficiais da FPL.'}")

# ---------- progresso do botão ----------
rep("var V86_PROG = ['ap-go', 'idl-go', 'fsim-auto'];", "var V86_PROG = ['ap-go', 'idl-go', 'fsim-auto', 'pl93-go'];")

# ---------- CSS e JS ----------
rep('</style>', (HERE / 'v93.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v93.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); } catch (e) { console.error(e); }   // V86\n",
    "    try { if (typeof V93_READY !== 'undefined' && V93_READY) v93Refresh(); } catch (e) { console.error(e); }   // V93\n    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); } catch (e) { console.error(e); }   // V86\n")

# ---------- versão e tutorial ----------
m = re.search(r"      \{id: 'calmo92', ", s); assert m
s = s[:m.start()] + ("      {id: 'plano93', ix: 'semana/chips', since: 'V93', sel: '#pl93', t: 'Trocas e chips num só plano', d: () => 'A app experimenta todas as ordens possíveis das tuas chips e, em cada uma, as melhores trocas das próximas 5 jornadas. Aqui vês o plano jornada a jornada, a equipa de cada chip em campo e quanto perdias por outra ordem. É daqui que saem agora a troca sugerida, a chip e o «Usar ou guardar?».'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V92';", "  var APP_VERSION = 'V93';")

# ---------- PLANO e NOTAS_J no bloco de dados ----------
sys.path.insert(0, str(HERE.parent / 'pool'))
import plano
s = plano.escrever(s)
H.write_text(s, encoding='utf-8', newline='\n')
print('V93 aplicado')

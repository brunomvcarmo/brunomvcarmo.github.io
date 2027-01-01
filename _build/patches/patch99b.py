"""1 jan 2027: antes do deadline, a equipa do Bruno e do Marco na Jornada esperada não contava com o Bench Boost nem com o Triple Captain do plano
(só com o Wildcard/Free Hit): o H2H, o Duelo e a % de ganhar saíam errados (Bruno-Marco da J19: 53% em vez de 23%). Também na tabela dos capitães, no Resumo e no Onze."""
from pathlib import Path
H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')
a = "chip: null, hit: L.hits, ep: L.total, v88: m});\n"
assert s.count(a) == 1, 'já aplicado?'
s = s.replace(a, a + """      let c = null; try { c = (pl93Plan(m) || {o: {}}).o[GW_META.next]; } catch (e) {}   // 1 jan 2027: a chip do plano também conta (patch99b.py)
      if (c === 'bb') Object.assign(t, {chip: 'bboost', xi: [...L.xi, ...L.bench], bench: [], ep: L.total + L.bench.reduce((a, p) => a + epAt(p, 0), 0)});
      else if (c === 'tc') Object.assign(t, {chip: '3xc', ep: L.total + epAt(L.cap, 0)});
""")
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:80], s.count(a)); s = s.replace(a, b)
# tabela «E se ele escolher outro capitão?»: a equipa sugerida do outro (se for o Bruno ou o Marco) e o banco quando há Bench Boost
rep("    const oppXi = pickXi(oppSq, 0).xi;\n    const byEp", "    const o8 = usePred ? null : v88T(oe), oppXi = o8 && o8.v88 ? o8.X.xi : pickXi(oppSq, 0).xi;\n    const byEp")
rep("    const ids = [...new Set([...myXi, ...oppXi].map(p => p.id))];\n    const rnd = mulberry(7", "    const myAll = v8 && v8.chip === 'bboost' ? v8.xi : myXi, opAll = o8 && o8.chip === 'bboost' ? o8.xi : oppXi, myS = new Set(myAll.map(p => p.id)), opS = new Set(opAll.map(p => p.id));\n    const ids = [...new Set([...myAll, ...opAll].map(p => p.id))];\n    const rnd = mulberry(7")
rep("v[id] = x; if (myIds.has(id)) my += x; if (opIds.has(id)) op += x; });", "v[id] = x; if (myS.has(id)) my += x; if (opS.has(id)) op += x; });")
# totais com o banco
rep("≈${sgn(gain)} face a não mexer.` : ''}</p>` : ''}</div>", "≈${sgn(gain)} face a não mexer.${chip === 'bb' ? ` Com o banco (Bench Boost): ≈${f1(L.total + L.bench.reduce((a, p) => a + epAt(p, 0), 0))}.` : ''}` : ''}</p>` : ''}</div>")
rep("+ capitão a dobrar ${f1(epAt(r.cap, gi))}</span></div>\n      ${moveBox}", "+ capitão a dobrar ${f1(epAt(r.cap, gi))}${(t => t && t.chip === 'bboost' ? `. Com o banco (Bench Boost): ≈${f1(t.ep)}` : '')(v88T(CMP_ENTRY[mgr]))}</span></div>\n      ${moveBox}")
H.write_text(s, encoding='utf-8', newline='\n')

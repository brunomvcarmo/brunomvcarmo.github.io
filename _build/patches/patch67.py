"""V67 (30 nov 2026): o cartão da sugestão também mostra o Wildcard (SUGGESTED_MOVES[mgr].wc = [15 ids]), como já
fazia com o Free Hit (.fh): a equipa nova, o custo, os pontos esperados na jornada e nas próximas 5 face a não mexer.
Uso (a partir da raiz): py -X utf8 _build/patches/patch67.py   (Linux: python3)"""
from pathlib import Path

H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:100], s.count(a))
    s = s.replace(a, b)


rep("    const fh = cp.chip === 'fh' && !cp.used && Array.isArray(M.fh) ? M.fh.map(id => FULL_POOL_BY_ID[id]).filter(Boolean) : null;",
    "    // V67: Free Hit (.fh) ou Wildcard (.wc): a equipa que a app sugere para o chip desta jornada\n"
    "    const chipK = (cp.chip === 'fh' || cp.chip === 'wc') && !cp.used && Array.isArray(M[cp.chip]) ? cp.chip : null;\n"
    "    const fh = chipK ? M[chipK].map(id => FULL_POOL_BY_ID[id]).filter(Boolean) : null, isWc = chipK === 'wc';")
rep("      rows.push(`<div class=\"sh-row\"><span class=\"sh-k\">Chip</span><span class=\"sh-v\"><b>Free Hit nesta jornada</b><span class=\"sh-fh\">Uma equipa só para a J${GW_META.next}; o plantel volta ao que era na J${GW_META.next + 1}. As ${st.ft} grátis ficam guardadas.</span></span></div>`);",
    "      rows.push(isWc ? `<div class=\"sh-row\"><span class=\"sh-k\">Chip</span><span class=\"sh-v\"><b>Wildcard nesta jornada</b><span class=\"sh-fh\">Transferências ilimitadas e sem custo: refazes o plantel todo e a equipa nova fica para as jornadas seguintes.</span></span></div>`\n"
    "        : `<div class=\"sh-row\"><span class=\"sh-k\">Chip</span><span class=\"sh-v\"><b>Free Hit nesta jornada</b><span class=\"sh-fh\">Uma equipa só para a J${GW_META.next}; o plantel volta ao que era na J${GW_META.next + 1}. As ${st.ft} grátis ficam guardadas.</span></span></div>`);")
rep("    const tot = fh ? `<div class=\"sh-tot\"><span class=\"sh-big\">≈${sgn(xiValueW(fh, 0) - xiValueW(sq, 0))}</span><span class=\"note\">pts na J${GW_META.next} com o Free Hit, face a não mexer</span></div>`",
    "    const tot = fh ? `<div class=\"sh-tot\"><span class=\"sh-big\">≈${sgn(xiValueW(fh, 0) - xiValueW(sq, 0))}</span><span class=\"note\">pts na J${GW_META.next} com o ${isWc ? 'Wildcard' : 'Free Hit'}, face a não mexer${isWc ? (() => { let d = 0; HZ.forEach((g, i) => { d += xiValueW(fh, i) - xiValueW(sq, i); }); return ` · ≈${sgn(d)} nas próximas ${HZ.length}`; })() : ''}</span></div>`")
rep("      <h2>${done ? 'Trocas sugeridas feitas ✓' : fh ? 'Usa o Free Hit' :",
    "      <h2>${done ? 'Trocas sugeridas feitas ✓' : fh ? (isWc ? 'Usa o Wildcard' : 'Usa o Free Hit') :")
rep("  var APP_VERSION = 'V66';", "  var APP_VERSION = 'V67';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V67 aplicado')

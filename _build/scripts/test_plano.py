"""Testes do planeador de trocas e chips (V93), com Playwright: o plano do Bruno e do Marco respeita as regras da FPL, os números
são os mesmos em toda a app (cartão da jornada, Chips, «Usar ou guardar?», Plano automático, textos) e «Refazer as contas»,
as chips no Laboratório e nas Decisões funcionam. Uso: python3 _build/scripts/test_plano.py → tem de dar ERRORS 0."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
URL = (ROOT / 'index.html').as_uri()
SHOTS = ROOT / '_build' / 'shots'; SHOTS.mkdir(parents=True, exist_ok=True)

# 1. regras: refaz o plano passo a passo sem usar o motor (preços, banco, 2-5-5-3, 3 por clube, grátis, pontos)
REGRAS = """m => { const bad = [], P = pl93Plan(m), st = SQUAD_STATE[m], pr = id => FULL_POOL_BY_ID[id].price; if (!P) return ['sem plano'];
  if (!pl93Fresh(m)) bad.push('plano desatualizado (o plantel não é o das contas)');
  const legal = (ids, w) => { const c = {gk: 0, def: 0, mid: 0, fwd: 0}, cl = {}; ids.forEach(id => { const p = FULL_POOL_BY_ID[id]; c[p.cls]++; cl[p.team] = (cl[p.team] || 0) + 1; });
    if (new Set(ids).size !== 15 || c.gk !== 2 || c.def !== 5 || c.mid !== 5 || c.fwd !== 3) bad.push(w + ': não é 2-5-5-3'); if (Math.max(...Object.values(cl)) > 3) bad.push(w + ': mais de 3 por clube'); };
  let ids = st.players.map(x => x.id), sell = Object.fromEntries(st.players.map(x => [x.id, x.sell])), bank = st.bank, ft = st.ft, sum = 0, hits = 0;
  const chips = Object.values(P.o); if (new Set(chips).size !== chips.length) bad.push('chip repetida'); if (chips.length !== Math.min(P.chips.length, P.end - P.gw + 1)) bad.push('ficou uma chip por usar');
  Object.keys(P.o).forEach(g => { if (+g > P.end || +g < GW_META.next) bad.push('chip fora do prazo: J' + g); });
  HZ.forEach((g, k) => { const c = P.o[g], mv = P.moves.filter(x => x.gw === g); let team = ids;
    if (c === 'wc' || c === 'fh') { if (mv.length) bad.push('J' + g + ': trocas com ' + c); const T = P.teams[g], w = bank + ids.reduce((a, id) => a + sell[id], 0), v = T.reduce((a, id) => a + pr(id), 0);
      if (v > w + 1e-6) bad.push(`J${g}: a equipa custa ${v.toFixed(1)} e só há ${w.toFixed(1)}`); team = T; if (c === 'wc') { ids = T.slice(); bank = w - v; sell = Object.fromEntries(T.map(id => [id, pr(id)])); } }
    else { mv.forEach(x => { if (!ids.includes(x.out) || ids.includes(x.in)) bad.push(`J${g}: troca impossível`); bank += sell[x.out] - pr(x.in); ids = ids.map(i => i === x.out ? x.in : i); delete sell[x.out]; sell[x.in] = pr(x.in); });
      if (bank < -1e-6) bad.push(`J${g}: banco negativo`); hits += Math.max(0, mv.length - ft) * 4; ft = Math.min(5, Math.max(0, ft - mv.length) + 1); team = ids; }
    legal(team, 'J' + g); const ps = team.map(id => FULL_POOL_BY_ID[id]), X = pickXi(ps, k), ep = p => epAt(p, k);
    const v = c === 'bb' ? ps.reduce((a, p) => a + ep(p), 0) + ep(X.cap) : c === 'tc' ? X.total + ep(X.cap) : X.total; sum += v;
    if (Math.abs(v - P.by[k]) > 0.02 && !hits) bad.push(`J${g}: ${v.toFixed(2)} pts e o plano diz ${P.by[k]}`); });
  const gain = sum - hits - P.base.reduce((a, b) => a + b, 0); if (Math.abs(gain - P.gain) > 0.06) bad.push(`ganho ${gain.toFixed(2)} e o plano diz ${P.gain}`);
  if (hits !== P.hits) bad.push(`hits ${hits} / ${P.hits}`); if (ft !== P.ftEnd) bad.push(`grátis no fim ${ft} / ${P.ftEnd}`); if (Math.abs(bank - P.bank) > 0.11) bad.push(`banco ${bank.toFixed(1)} / ${P.bank}`);
  const r = P.ft[P.rec], r0 = P.ft[0]; if (r.n && !(Math.round((r.tot - r0.tot) * 10) / 10 > FT_RULE * r.n)) bad.push('sugere trocas abaixo dos 2 pts cada');
  const top = P.alts[0]; if (P.alts.some(a => a.tot > top.tot)) bad.push('ordens mal ordenadas'); const me = P.alts.find(a => JSON.stringify(a.o) === JSON.stringify(P.o)); if (!me || top.tot - me.tot >= 1) bad.push('não é a melhor ordem nem um empate');
  return bad; }"""

# 2. a mesma resposta em toda a app
IGUAL = """m => { const bad = [], P = pl93Plan(m), g = GW_META.next, M = SUGGESTED_MOVES[m], cp = chipPlanFor(m), T = s => (document.querySelector(s) || {textContent: ''}).textContent.replace(/\\s+/g, ' ');
  const mv = x => x.map(t => t.out + '>' + t.in).join(), nm = id => shortName(FULL_POOL_BY_ID[id].name), big = P.o[g] === 'wc' || P.o[g] === 'fh';
  Object.entries(P.o).forEach(([k, c]) => { if (!cp[k] || cp[k].chip !== c) bad.push(`CHIP_PLAN J${k} não é ${c}`); });
  if (big ? mv(M[P.o[g]].map(i => ({out: i, in: i}))) !== mv(P.teams[g].map(i => ({out: i, in: i}))) : mv(M.transfers) !== mv(P.ft[P.rec].first)) bad.push('SUGGESTED_MOVES ≠ plano');
  const C = ftCompare(m); if (C.rec.n !== P.ft[P.rec].n || Math.abs(C.rec.tot - P.ft[P.rec].tot) > 0.01) bad.push('ftCompare ≠ plano'); const A = autoPlanRule(m, 'pontos'); if (mv(A.moves) !== mv(P.moves) || Math.abs(A.gain - P.gain) > 0.01) bad.push('autoPlan ≠ plano');
  if (!v52After()) { const hero = T('#sug-hero'); if (P.o[g] && !hero.includes(CHIP_NAMES[P.o[g]])) bad.push('cartão da jornada sem a chip'); if (!big) P.ft[P.rec].first.forEach(t => { if (!hero.includes(nm(t.in))) bad.push('cartão da jornada sem ' + nm(t.in)); });
    const L = v88Line(m); if (Math.abs(L.total - (P.by[0])) > 0.06 && !L.custom && P.o[g] !== 'bb' && P.o[g] !== 'tc') bad.push(`cartão ≈${L.total.toFixed(1)} e plano ≈${P.by[0]}`);
    if (P.cap !== L.cap.id && !L.custom) bad.push('capitão do plano ≠ cartão');
    const t8 = v88T(CMP_ENTRY[m]); if (!L.custom && Math.abs(t8.ep - P.by[0]) > 0.06) bad.push(`H2H/Duelo ≈${t8.ep.toFixed(1)} e plano ≈${P.by[0]}`); const D8 = capH2HData(), q8 = v88Vs(CMP_ENTRY[m], h2hOppEntry(m)); if (D8 && Math.abs(D8.res[D8.best][D8.likely].pw - q8.pw) > 0.08) bad.push(`tabela dos capitães ${D8.res[D8.best][D8.likely].pw.toFixed(2)} e placar ${q8.pw.toFixed(2)}`);
    const li = document.querySelectorAll('#pl93 .pl93-l li'); if (li.length !== HZ.length) bad.push('cartão do plano sem as 5 jornadas'); if (!T('#pl93 .pl93-tot').includes(pl93N(P.gain))) bad.push('total do plano');
    if (document.querySelectorAll('#pl93 .pl93-a li.on').length !== (P.alts.length > 1 ? 1 : 0)) bad.push('a ordem escolhida não está marcada');
    const todo = T(`#${m}-todo-list`); if (!todo.includes(big ? CHIP_NAMES[P.o[g]] : P.ft[P.rec].n ? nm(P.ft[P.rec].first[0].in) : 'guarda')) bad.push('texto «Antes do deadline» ≠ plano'); }
  ['#pl93', `#${m}-todo-list`, `#${m}-todo-note`, '#v89-chipv', '#transfer-advice', '#gw2-suggestion', '#marco-subs-note', '#sug-hero'].forEach(s => { if (/undefined|NaN|null|\\[object|\\$\\{/.test(T(s))) bad.push(s + ' com texto partido'); });
  return bad; }"""

# 2b. depois do deadline: nada do plano antigo à vista como sugestão; chip, trocas e capitão reais; as contas novas continuam a funcionar
DEPOIS = """async m => { const bad = [], g = GW_META.next, S = LEAGUE_SQUADS[CMP_ENTRY[m]], T = s => (document.querySelector(s) || {textContent: ''}).textContent.replace(/\\s+/g, ' '), nm = id => shortName(FULL_POOL_BY_ID[id].name);
  if (!document.getElementById('pl93').hidden) bad.push('o plano antigo continua à vista'); const c = S['chip' + g];
  if (!T('#v89-chipv .v89-cv-v').includes(c ? CHIP_PT[c] : 'Sem chip')) bad.push('Chips: topo «' + T('#v89-chipv .v89-cv-v') + '» e a chip real é ' + c);
  const d = T('#v98-done'); if (!d.includes('O que fizeste na J' + g) || !d.includes('Capitão: ' + S.c.split(' ').pop()) && !d.includes('Capitão: ' + shortName(S.c))) bad.push('Transferências sem o que fizeste: ' + d.slice(0, 80));
  if (/A app sugere:/.test(T('#gw2-suggestion') + T('#marco-subs-note'))) bad.push('«A app sugere» depois do deadline');
  const st = new Set(SQUAD_STATE[m].players.map(x => x.id)), C = ftCompare(m), A = autoPlanRule(m, 'pontos'); if (!C || !isFinite(C.rec.tot) || !isFinite(A.gain)) bad.push('contas com o plantel novo');
  if (A.moves[0] && !st.has(A.moves[0].out)) bad.push('plano automático vende quem já não está');
  ['#v89-chipv', '#v98-done', '#gw2-suggestion', '#marco-subs-note', '#sug-hero'].forEach(s => { if (/undefined|NaN|null|\\[object|\\$\\{/.test(T(s))) bad.push(s + ' com texto partido'); });
  return bad; }"""

# 3. Laboratório: chips do conselho (Wildcard fica, Free Hit só uma jornada, Bench Boost soma o banco, Triple Captain triplica)
LAB = """() => { const bad = [], st = SQUAD_STATE.bruno, X = pickXi(st.players.map(x => FULL_POOL_BY_ID[x.id]), 0), xi = X.xi.map(p => p.id), bench = [...X.benchGk, ...X.benchOut].map(p => p.id);
  const H = {final: true, get: id => [id % 7, 90]}, T0 = () => ({ids: [...xi, ...bench], xi: xi.slice(), bench: bench.slice(), cap: X.cap.id, vice: X.vice.id}), n = labScore(T0(), H).total, b = bench.reduce((s, id) => s + id % 7, 0);
  if (labScore(Object.assign(T0(), {chip: 'bb'}), H).total !== n + b) bad.push('Bench Boost'); if (labScore(Object.assign(T0(), {chip: 'tc'}), H).total !== n + X.cap.id % 7) bad.push('Triple Captain');
  const t = Object.values(pl93Plan('marco').teams)[0]; if (t) { const Y = pickXi(t.map(i => FULL_POOL_BY_ID[i]), 0), A = {ch: {c: 'fh', team: t, xi: Y.xi.map(p => p.id), bench: [...Y.benchGk, ...Y.benchOut].map(p => p.id), cap: Y.cap.id, vice: Y.vice.id}}, T = T0(), U = new Set(), use = pl93Use(T, A, U, 17);
    if (T.ids.join() !== t.join() || !use || use.old.ids.join() !== [...xi, ...bench].join()) bad.push('equipa da chip'); if (pl93Use(T0(), A, U, 18)) bad.push('a mesma chip contou duas vezes'); if (!pl93Use(T0(), A, U, 20)) bad.push('a chip da 2.ª metade não conta'); }
  ['bruno', 'marco'].forEach(m => { const a = labLiveAdvice(m), P = pl93Plan(m), c = P.o[GW_META.next]; if (!v52After()) { if ((a.ch || {}).c !== c) bad.push('conselho sem a chip ' + m); if ((c === 'wc' || c === 'fh') && (a.ch.team || []).length !== 15) bad.push('conselho sem a equipa ' + m); } });
  const F = dcFollow('marco'); if (F) F.rows.forEach(r => { if (!isFinite(r.app)) bad.push('Decisões J' + r.g); });
  return bad; }"""


async def um(b, m, w):
    out = []
    pg = await b.new_page(viewport={'width': w, 'height': 850}, reduced_motion='reduce')
    pg.on('pageerror', lambda e: out.append('JS: ' + str(e)[:160])); pg.on('console', lambda c: out.append('consola: ' + c.text[:160]) if c.type == 'error' and 'ERR_' not in c.text and 'Failed to load' not in c.text else None)
    await pg.add_init_script("try{localStorage.setItem('fpl-tour-done','\"off\"');localStorage.setItem('fpl-mgr','%s')}catch(e){}" % m)
    await pg.goto(URL); await pg.wait_for_timeout(2000)
    # depois do deadline o plano (feito com o plantel de antes) já não se aplica: a app esconde-o e mostra o que o gestor fez mesmo (DEPOIS)
    out += await pg.evaluate(DEPOIS, m) if await pg.evaluate('v52After()') else await pg.evaluate(REGRAS, m) + await pg.evaluate(IGUAL, m)
    if w > 1000: out += await pg.evaluate(LAB)
    after = await pg.evaluate('v52After()')
    if not after:
        await pg.evaluate("showView('semana','chips')"); await pg.wait_for_timeout(300)
        if not await pg.is_visible('#pl93'): out.append('o cartão do plano não se vê')
        for i in range(await pg.locator('#pl93 .pl93-team').count()):
            await pg.locator('#pl93 .pl93-team summary').nth(i).click(); await pg.wait_for_timeout(150)
            if await pg.locator('#pl93 .pl93-team').nth(i).locator('.dp').count() != 15: out.append('campo da chip sem 15 jogadores')
        over = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        if over > 1: out.append(f'a página desliza para o lado {over}px')
        await pg.locator('#pl93').screenshot(path=str(SHOTS / f'plano-{m}-{w}.png'))
        if (m, w) in (('bruno', 390), ('marco', 1280)):   # refazer as contas no aparelho: tem de dar o mesmo plano (os dados são os mesmos)
            a = await pg.evaluate("m => JSON.stringify([pl93Plan(m).o, pl93Plan(m).ft[pl93Plan(m).rec].n])", m)
            await pg.click('#pl93-go'); await pg.wait_for_function("() => PL93.live[curMgr()] && !PL93.busy", timeout=90000); await pg.wait_for_timeout(400)
            z = await pg.evaluate("m => JSON.stringify([pl93Plan(m).o, pl93Plan(m).ft[pl93Plan(m).rec].n])", m)
            if a != z: out.append(f'refazer mudou o plano: {a} → {z}')
            out += ['depois de refazer: ' + x for x in await pg.evaluate(REGRAS, m) + await pg.evaluate(IGUAL, m)]
        # um plantel diferente: o aviso aparece e nada rebenta
        r = await pg.evaluate("""m => { const st = SQUAD_STATE[m], k = st.ft; st.ft = Math.min(5, k + 1); pl93Render(); const v = !!document.querySelector('#pl93 .pl93-old'); st.ft = k; pl93Render(); return v; }""", m)
        if not r: out.append('sem aviso de plano desatualizado')
    await pg.evaluate("showView('semana','transferencias')"); await pg.wait_for_timeout(200)
    await pg.evaluate("m => { AUTO.mode = 'estrategia'; const r = autoPlanRule(m, 'estrategia'); if (!isFinite(r.gain)) throw new Error('plano estratégia'); AUTO.mode = 'pontos'; }", m)
    await pg.close()
    return f'{m} {w}', out


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        R = await asyncio.gather(*[um(b, m, w) for m in ('bruno', 'marco') for w in (1280, 390)])
        await b.close()
    n = 0
    for k, e in R:
        print(k, 'ok' if not e else ''); n += len(e); [print('   ✗', x) for x in e]
    print('ERRORS', n); sys.exit(1 if n else 0)

asyncio.run(main())

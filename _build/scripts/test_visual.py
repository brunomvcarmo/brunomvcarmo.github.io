"""Testes do aspeto (V94): camisolas, Resumo (resposta, campo, três linhas, confirmar o capitão), Jogos por dia e hora com os teus
jogadores, Pesquisa (filtros, ordem, comparar vários) e Top 300 (V95). Uso: python3 _build/scripts/test_visual.py → tem de dar ERRORS 0."""
import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]

TOP = (ROOT / 'history' / 'top300.json').read_text(encoding='utf-8')
RIVAIS = json.loads((ROOT / 'rivals.json').read_text(encoding='utf-8'))

DADOS = """m => { const bad = [], T = (s, e) => ((e || document).querySelector(s) || {textContent: ''}).textContent, g = GW_META.next, sq = squadOf(m).filter(Boolean);
  const K = Object.keys(TEAMS).map(t => shirtSvg(+t, 'mid')); if (K.some(x => /undefined|#999999/.test(x))) bad.push('clube sem camisola'); if (new Set(K).size < 17) bad.push('camisolas repetidas: ' + new Set(K).size);
  const F = FIX_AHEAD[g] || [], G = document.querySelectorAll('#gw2-body .v94-g'); if (G.length !== F.length) bad.push(`Jogos: ${G.length} de ${F.length}`);
  const comJogo = sq.filter(p => fixturesFor(p.team, g).length), nomes = [...document.querySelectorAll('#gw2-body .v94-me b')].flatMap(b => b.textContent.split(', ')); comJogo.forEach(p => { if (!nomes.includes(shortName(p.name))) bad.push('Jogos sem o ' + shortName(p.name)); });
  if (v74Passed()) return bad;
  const L = v88Line(m), H = document.getElementById('sug-hero'); if (H.querySelectorAll('.v94-pit .dp-pitch .dp').length !== 11) bad.push('Resumo: o campo não tem 11');
  L.xi.forEach(p => { if (!T('.v94-pit', H).includes(shortName(p.name))) bad.push('Resumo sem o ' + shortName(p.name)); });
  const soma = [...H.querySelectorAll('.v94-pit .dp-pitch .dp-v')].reduce((a, e) => a + +e.textContent, 0); if (Math.abs(soma - L.total - L.hits) > 0.6) bad.push(`Resumo: o campo soma ${soma.toFixed(1)} e o total é ${L.total.toFixed(1)}`);
  if (!T('h2', H).includes('a capitão')) bad.push('Resumo sem a resposta'); if (H.querySelectorAll('.v94-l li').length < 2) bad.push('Resumo sem as linhas');
  const e = GW_META.h2h[m].nextEntry, V = v88Vs(CMP_ENTRY[m], e); if (e && !T('#v94-h2h').includes(f1(V.b))) bad.push('H2H ≠ Jornada esperada');
  if (!T('#sug-hero-t h2')) bad.push('Transferências sem a decisão');
  ['#sug-hero', '#sug-hero-t', '#v94-h2h', '#gw2-body', '#pl-body'].forEach(s => { if (/undefined|NaN|null|\\[object|\\$\\{/.test(T(s))) bad.push(s + ' com texto partido'); });
  return bad; }"""


async def um(b, m, w):
    out = []; ctx = await b.new_context(viewport={'width': w, 'height': 850}, has_touch=w < 900, reduced_motion='reduce'); pg = await ctx.new_page()
    pg.on('pageerror', lambda e: out.append('JS: ' + str(e)[:160])); pg.on('console', lambda c: out.append('consola: ' + c.text[:160]) if c.type == 'error' and 'ERR_' not in c.text and 'Failed to load' not in c.text else None)
    await pg.add_init_script("try{localStorage.setItem('fpl-tour-done','\"off\"');localStorage.setItem('fpl-mgr','%s')}catch(e){}" % m + ';window.__TOP300 = ' + TOP)
    await pg.goto((ROOT / 'index.html').as_uri()); await pg.wait_for_timeout(2000)
    out += await pg.evaluate(DADOS, m)
    txt = lambda s: pg.evaluate("s => (document.querySelector(s) || {textContent: ''}).textContent.trim()", s)
    async def ve(a, s):
        await pg.evaluate("([a, s]) => showView(a, s)", [a, s]); await pg.wait_for_timeout(250)
        o = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        if o > 1: out.append(f'{a}/{s} desliza para o lado {o}px')
    await ve('semana', 'resumo')
    if not await pg.evaluate('v74Passed()'):
        await pg.click('#sug-hero [data-v74cap]'); await pg.wait_for_timeout(300)
        if await pg.locator('#sug-hero [data-v74cap]').count(): out.append('confirmar o capitão não mudou o cartão')
    await ve('semana', 'transferencias'); await ve('jogos', 'jornada')
    await pg.click('#gw2-body .v94-g summary >> nth=0')
    if 'Golos esperados' not in await txt('#gw2-body .v94-g[open]') and 'Ainda sem odds' not in await txt('#gw2-body .v94-g[open]'): out.append('Jogos: tocar não abre as odds')
    await ve('mercado', 'pesquisa')
    if await pg.is_visible('#pl-body [data-sel]'): out.append('Pesquisa: caixas à vista sem «Comparar vários»')
    await pg.click('#v94-pos [data-pos="def"]'); await pg.click('#v94-fil'); await pg.select_option('#pl-sort', 'total'); await pg.check('#pl-mine'); await pg.wait_for_timeout(200)
    r = await pg.evaluate("m => { const n = squadOf(m).filter(p => p && p.cls === 'def').length, L = [...document.querySelectorAll('#pl-body .v94-rv')].map(x => +x.textContent); return [n, L.length, L.every((v, i) => !i || L[i - 1] >= v), document.getElementById('v94-fil').textContent]; }", m)
    if r[0] != r[1] or not r[2] or r[3] != 'Filtros · 2': out.append(f'Pesquisa: filtros {r}')
    await pg.click('#v94-cmp'); await pg.check('#pl-body [data-sel] >> nth=0'); await pg.check('#pl-body [data-sel] >> nth=1'); await pg.click('#v94-cmp'); await pg.wait_for_timeout(300)
    if 'Comparador' not in await txt('#crumbs'): out.append('Comparar vários não abre o comparador')
    # V95: top 300 — as percentagens batem com o ficheiro, os filtros e a ordem funcionam
    await ve('mercado', 'top300')
    out += await pg.evaluate("""m => { const bad = [], d = T300.d, R = () => [...document.querySelectorAll('#t300-list .v94-rb')], go = s => document.querySelector(s).click(); if (!d) return ['top 300 sem dados'];
      const S = k => Object.values(d.el).reduce((a, e) => a + e[k], 0); if (S(0) !== 15 * d.n || S(1) !== 11 * d.n || S(2) !== d.n || (d.prev && S(3) !== 15 * d.nPrev)) bad.push('top 300: contagens erradas');
      const fora = Object.keys(d.el).filter(i => !FULL_POOL_BY_ID[i]); if (fora.length > 3) bad.push('top 300: jogadores desconhecidos ' + fora);
      if (document.querySelectorAll('#t300-root .dp-pitch .dp').length !== 11) bad.push('top 300: campo sem 11');
      R().forEach(b => { const w = Math.round(d.el[b.dataset.pid][0] / d.n * 100) + '%'; if (b.querySelector('.v94-rv').textContent !== w) bad.push('top 300: ' + b.textContent.slice(0, 40)); });
      go('[data-t3pos="def"]'); if (R().some(b => FULL_POOL_BY_ID[b.dataset.pid].cls !== 'def')) bad.push('top 300: posição');
      go('[data-t3falta]'); const my = mineIds(); if (!R().length || R().some(b => my.has(+b.dataset.pid))) bad.push('top 300: os que não tenho');
      go('[data-t3by="up"]'); const D = R().map(b => t300Of(+b.dataset.pid).dif); if (D.some((v, i) => v <= 0 || (i && D[i - 1] < v))) bad.push('top 300: ordem dos comprados');
      if (/undefined|NaN|null/.test(document.getElementById('t300-root').textContent)) bad.push('top 300 com texto partido'); return bad; }""", m)
    # V96: os três valores do plantel de cada gestor, com os preços de compra oficiais, contra o valor de equipa da FPL
    out += await pg.evaluate("""R => { const bad = []; RIVF.data = R; Object.keys(LEAGUE_SQUADS).forEach(e => { const V = v96Vals(+e), h = R.entries[e].history.at(-1), n = LEAGUE_SQUADS[e].m;
        if (!V.exact || V.items.length !== 15) bad.push('valores: ' + n + ' sem os 15 exatos'); if (Math.abs(V.now + V.bank - h[6] / 10) > 1.5) bad.push(`valores: ${n} £${(V.now + V.bank).toFixed(1)}M e a FPL diz £${h[6] / 10}M`);
        V.items.forEach(x => { if (x.sell > x.now + .01 || (x.now > x.buy ? x.sell < x.buy - .01 : Math.abs(x.sell - x.now) > .01)) bad.push('valores: venda errada ' + x.p.name); });
        v78Open(+e); const t = document.querySelector('#v78-ms .v96'); if (!t || t.querySelectorAll('tbody tr').length !== 15 || ![V.buy, V.now, V.sell].every(v => t.querySelector('.v96-3').textContent.includes('£' + (v + V.bank).toFixed(1) + 'M')) || /undefined|NaN/.test(t.textContent)) bad.push('valores: folha de ' + n); });
      return bad; }""", RIVAIS)
    # V97: calendário dos 20 clubes, lista «A ver» no telemóvel, «?» que abre, linhas de jogador iguais, tabelas inteiras no telemóvel
    await pg.evaluate("document.querySelectorAll('[role=dialog] [aria-label=\"Fechar\"], .v78-x').forEach(b => b.offsetParent && b.click())")
    await ve('avancado', 'equipas')
    out += await pg.evaluate("""() => { const bad = [], c = document.getElementById('v97-cal'), G = Object.keys(FIX_AHEAD).length; if (c.querySelectorAll('.n').length !== 20 || c.querySelectorAll('i').length !== 20 * G) bad.push('calendário: não tem os 20 clubes');
      const my = new Set(squadOf(curMgr()).filter(Boolean).map(p => p.team)); if (c.querySelectorAll('.n.me').length !== my.size) bad.push('calendário: clubes com jogadores teus'); if (c.scrollWidth > c.clientWidth + 1) bad.push('calendário mais largo do que o ecrã'); return bad; }""")
    await ve('mercado', 'precos')
    if w < 961:
        await pg.select_option('.view:not([hidden]) [data-v97="mercado/pesquisa"]', label='Lesões'); await pg.wait_for_timeout(300)
        if not await pg.is_visible('#av58-list'): out.append('«A ver» não muda de parte')
    elif await pg.locator('.v97-sel:visible').count(): out.append('«A ver» à vista no computador')
    await ve('mercado', 'lesoes'); await pg.wait_for_timeout(200)
    q = pg.locator('.v97-f:visible').first; await q.click(); await pg.wait_for_timeout(100)
    if await pg.evaluate("[...document.querySelectorAll('.view:not([hidden]) [data-q97=\"1\"]')].filter(e => e.offsetParent && !e.classList.contains('v97-f') && e.getBoundingClientRect().height > 14).length") != 1: out.append('«?» não abre a explicação')
    out += await pg.evaluate("""async () => { const bad = [], z = ms => new Promise(r => setTimeout(r, ms));
      for (const [v, s, id] of [['mercado', 'precos', 'price-body'], ['mercado', 'forma', 'hot-players-body'], ['mercado', 'lesoes', 'av58-list'], ['mercado', 'discorda', 'dis59-list'], ['avancado', 'lacunas', 'liga-template-gaps'], ['competicao', 'comparar', ''], ['competicao', 'orcamentos', ''], ['semana', 'capitao', ''], ['jogos', 'plantelcal', ''], ['epoca', 'jornada', ''], ['epoca', 'orcamento', '']]) {
        showView(v, s); await z(350); const e = id && document.getElementById(id === 'price-body' && curMgr() === 'marco' ? 'price-body-marco' : id);
        if (id && (!e.querySelector('.pcard.v97') || [...e.querySelectorAll('.pcard:not(.v97)')].length)) bad.push(`${v}/${s}: linhas de jogador diferentes`);
        const T = [...document.querySelectorAll('.view:not([hidden]) .subview:not([hidden])')].filter(x => x.offsetParent); if (T.some(x => /undefined|NaN/.test(x.innerText))) bad.push(`${v}/${s}: texto partido`);
        if (innerWidth < 600) document.querySelectorAll('.view:not([hidden]) .table-scroll').forEach(x => { if (x.offsetParent && x.scrollWidth > x.clientWidth + 8) bad.push(`${v}/${s}: tabela cortada (${x.scrollWidth}/${x.clientWidth})`); }); }
      const zz = FULL_POOL.filter(p => p.epRaw && p.epRaw.some((v, i) => v === 0 && p.epH[i] > 0)); if (zz.length) bad.push('pontos esperados para quem não joga: ' + zz.slice(0, 3).map(p => p.name));
      const my = mineIds(); if ([...document.querySelectorAll('#liga-template-gaps .pcard')].some(c => my.has(+c.dataset.pid))) bad.push('o que a liga tem e tu não: mostra jogadores teus'); return bad; }""")
    await ctx.close(); return f'{m} {w}', out


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); R = await asyncio.gather(*[um(b, m, w) for m in ('bruno', 'marco') for w in (1280, 390)]); await b.close()
    n = 0
    for k, e in R: print(k, 'ok' if not e else ''); n += len(e); [print('   ✗', x) for x in e]
    print('ERRORS', n); sys.exit(1 if n else 0)

asyncio.run(main())

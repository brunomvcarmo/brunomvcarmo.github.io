"""Testes do aspeto (V94): camisolas, Resumo (resposta, campo, três linhas, confirmar o capitão), Jogos por dia e hora com os teus
jogadores, Pesquisa (filtros, ordem, comparar vários). Uso: python3 _build/scripts/test_visual.py → tem de dar ERRORS 0."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]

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
    await pg.add_init_script("try{localStorage.setItem('fpl-tour-done','\"off\"');localStorage.setItem('fpl-mgr','%s')}catch(e){}" % m)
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
    await ctx.close(); return f'{m} {w}', out


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); R = await asyncio.gather(*[um(b, m, w) for m in ('bruno', 'marco') for w in (1280, 390)]); await b.close()
    n = 0
    for k, e in R: print(k, 'ok' if not e else ''); n += len(e); [print('   ✗', x) for x in e]
    print('ERRORS', n); sys.exit(1 if n else 0)

asyncio.run(main())

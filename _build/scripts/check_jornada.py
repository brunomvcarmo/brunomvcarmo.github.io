"""V81: confirma que a atualização de meio da jornada (atualizar.py deadline) chegou a todo o lado: plantéis,
capitães e chips reais dos 20 no bloco de dados e no rivals.json, e a app a mostrá-los (folha de cada gestor,
Capitães da liga, Jornada esperada, adversário H2H). Termina com «ERRORS 0» quando está tudo certo.
Uso (a partir da raiz): python3 _build/scripts/check_jornada.py"""
import asyncio, json, re
from pathlib import Path
from playwright.async_api import async_playwright

R = Path(__file__).resolve().parents[2]
LV = json.loads((R / 'live.json').read_text(encoding='utf-8'))
RV = (R / 'rivals.json').read_text(encoding='utf-8')
H = (R / 'index.html').read_text(encoding='utf-8')
err = []
GM = json.loads(re.search(r'const GW_META = (\{.*?\});\n', H).group(1))
LS = json.loads(re.search(r'const LEAGUE_SQUADS = (\{.*?\});\n', H).group(1))
g = LV.get('picks_event')
if GM.get('squadsGw') != g:
    err.append(f'GW_META.squadsGw = {GM.get("squadsGw")} mas o live.json tem os plantéis da J{g} (correr apply_picks.py)')
if GM.get('next') != g:
    print(f'Aviso: a próxima jornada da app é a J{GM.get("next")} e os plantéis são da J{g} (ainda antes do deadline?)')
RVd = json.loads(RV)
for e, L in LS.items():
    if len(L.get('s', [])) != 11 or len(L.get('b', [])) != 4 or not L.get('c'):
        err.append(f'{L.get("m")}: plantel incompleto no LEAGUE_SQUADS')
    if f'chip{g}' not in L:
        err.append(f'{L.get("m")}: falta a chip da J{g} no LEAGUE_SQUADS')
    if str(g) not in ((RVd.get('entries', {}).get(e) or {}).get('gws') or {}):
        err.append(f'{L.get("m")}: o rivals.json não tem a equipa da J{g}')


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844})).new_page()
        pe = []
        pg.on('pageerror', lambda x: pe.append(str(x)))
        await pg.add_init_script("try{localStorage.setItem('fpl-tour-done','\"off\"')}catch(e){}")
        await pg.goto((R / 'index.html').as_uri())
        await pg.wait_for_timeout(1500)
        await pg.evaluate("(t)=>{RIVF.data=JSON.parse(t); try{duelRefresh()}catch(e){}}", RV)
        await pg.wait_for_timeout(500)
        if not await pg.evaluate('v52After()'):
            print('Ainda antes do deadline: só os dados foram verificados.')
            await b.close(); return
        await pg.evaluate("showView('competicao','classificacao')"); await pg.wait_for_timeout(600)
        for e in list(LS)[:20]:
            t = await pg.evaluate(f"(()=>{{V78.tab=0; v78Open({e}); const s=document.getElementById('v78-ms'); const r=[s.querySelector('[data-v78tab=\"0\"]').textContent, s.querySelector('.v78-panel:not([hidden])').innerText]; v78Close(); return r;}})()")
            if f'J{g} ·' not in t[0] or 'previsão' in t[0]:
                err.append(f'{LS[e]["m"]}: a folha do gestor abre em «{t[0]}» (devia ser a J{g})')
            if t[1].count('—') > 3:
                err.append(f'{LS[e]["m"]}: a folha da J{g} tem números em falta')
        cap = await pg.evaluate("(()=>{const c=document.getElementById('liga-captains').closest('.card');return c.querySelector('h2').textContent})()")
        if cap.strip() != f'Capitães na J{g}':
            err.append(f'Capitães da liga: título «{cap}» (devia ser a J{g})')
        n = await pg.evaluate("(()=>{let n=0; document.querySelectorAll('.card-sub').forEach(s=>{if(/^Plantel real dele na J/.test(s.textContent)) n++}); return n})()")
        if n:
            err.append('Adversário H2H: ainda diz «Plantel real dele na J…» (antes do deadline)')
        await pg.evaluate("showView('competicao','jornadaesp')"); await pg.wait_for_timeout(1500)
        rows = await pg.evaluate("document.querySelectorAll('#jesp-root .jesp-row').length")
        if rows != len(LS):
            err.append(f'Jornada esperada: {rows} linhas (devia ter {len(LS)})')
        err.extend('Erro na página: ' + x for x in pe)
        await b.close()

asyncio.run(main())
for x in err:
    print('✗', x)
print(f'Jornada {g}: plantéis, capitães e chips dos {len(LS)} gestores verificados')
print('ERRORS', len(err))

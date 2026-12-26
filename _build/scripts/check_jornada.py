"""V81: confirma que a atualização de meio da jornada (atualizar.py deadline) chegou a todo o lado: plantéis,
capitães e chips reais dos 20 no bloco de dados e no rivals.json, e a app a mostrá-los (folha de cada gestor,
Capitães da liga, Jornada esperada, adversário H2H). Termina com «ERRORS 0» quando está tudo certo.
A app é aberta como no site (servidor local com ?live=1, a ler o live.json e o rivals.json), e o onze e o capitão
do Bruno e do Marco são comparados com os oficiais em todo o lado (Onze, Duelo, Frente a frente, Jornada esperada).
Uso (a partir da raiz): python3 _build/scripts/check_jornada.py"""
import asyncio, json, re, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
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
        pg = await (await b.new_context(viewport={'width': 1280, 'height': 900})).new_page()
        pe = []
        pg.on('pageerror', lambda x: pe.append(str(x)))
        await pg.add_init_script("try{localStorage.setItem('fpl-tour-done','\"off\"')}catch(e){}")
        srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=str(R)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?live=1')
        await pg.wait_for_timeout(3500)
        if not await pg.evaluate('!!window.__LIVE && !!(RIVF && RIVF.data)'):
            err.append('A app não leu o live.json/rivals.json')
        if not await pg.evaluate('v52After()'):
            print('Ainda antes do deadline: só os dados foram verificados.')
            await b.close(); return
        # o onze e o capitão do Bruno e do Marco em todo o lado = os oficiais do live.json
        for m, e in (('bruno', '5191766'), ('marco', '1973102')):
            pk = LV['entries'][e]['picks']; real = sorted(pk['starters']); cap = pk['captain']
            await pg.click(f'.mswitch-btn[data-manager="{m}"]'); await pg.wait_for_timeout(700)
            r = await pg.evaluate("""(m)=>{const ids=X=>X.xi.map(p=>p.id).sort((a,b)=>a-b);
              const sq=squadOf(m).filter(Boolean), X=pickXi(sq,0), L=v74Lineup(m), g=pgDuelGw(), P=duelPreview(g), Y=m==='bruno'?P.XA:P.XB;
              const t=jespCalc().T.find(t=>t.e===CMP_ENTRY[m]);
              return {onze:ids(X), capOnze:X.cap.id, lineup:ids(L.r), duelGw:g, duel:ids(Y), capDuel:Y.cap.id, jesp:t.xi.map(p=>p.id).sort((a,b)=>a-b), capJesp:t.cap.id,
                      chip:(chipPlanFor(m)[GW_META.next]||{}).chip||null, chipUsed:!!(chipPlanFor(m)[GW_META.next]||{}).used}}""", m)
            nm = m.capitalize()
            for k in ('onze', 'lineup', 'duel', 'jesp'):
                if r[k] != real: err.append(f'{nm}: o onze em «{k}» não é o real da J{g}')
            for k in ('capOnze', 'capDuel', 'capJesp'):
                if r[k] != cap: err.append(f'{nm}: o capitão em «{k}» não é o real da J{g}')
            if r['duelGw'] != g: err.append(f'Duelo: mostra a J{r["duelGw"]} (devia ser a J{g}, a que está a decorrer)')
            h2 = await pg.evaluate(f"(document.getElementById('{m}-todo-list').closest('.card').querySelector('h2')||{{}}).textContent")
            if f'O que fizeste na J{g}' not in (h2 or ''): err.append(f'{nm}: «Antes do deadline» não passou a «O que fizeste na J{g}»')
            rc = pk.get('active_chip')
            if r['chip'] and not r['chipUsed'] and not rc: err.append(f'{nm}: o plano de chips diz {r["chip"]} na J{g}, mas não ativou nenhuma')
        # V84: com jogos a decorrer, os pontos ao vivo de cada gestor = os da FPL (sem substituições automáticas antes do fim)
        AVd = json.loads((R / 'aovivo.json').read_text(encoding='utf-8'))
        if AVd.get('event') == g and any(f.get('s') for f in AVd.get('fixtures', [])):
            av = await pg.evaluate("Object.keys(AV.d.entries).map(e=>{const t=avTeam(+e);return [AV.d.entries[e].player, t.gross, AV.d.entries[e].api]})")
            # às vezes a FPL devolve 0 a todos nos picks com jogos a decorrer: compara-se com os pontos da jornada na classificação oficial
            if av and all(not x[2] for x in av) and any(x[1] for x in av):
                st = {x['player_name']: x['event_total'] for x in LV['standings']}
                print('Aviso: a FPL ainda dá 0 a todos nos picks; comparo com a classificação oficial')
                av = [[n, gr, st.get(n)] for n, gr, _ in av]
            for nm2, gross, api in av:
                if api is None: continue
                if abs(gross - api) >= 2: err.append(f'Ao vivo: {nm2} tem {gross} na app e {api} na FPL')
                elif gross != api: print(f'Aviso: {nm2} tem {gross} na app e {api} na FPL (1 ponto: bónus ainda a acertar na FPL)')
        await pg.click('.mswitch-btn[data-manager="bruno"]'); await pg.wait_for_timeout(500)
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
        srv.shutdown()
        await b.close()

asyncio.run(main())
for x in err:
    print('✗', x)
print(f'Jornada {g}: plantéis, capitães e chips dos {len(LS)} gestores verificados')
print('ERRORS', len(err))

#!/usr/bin/env python3
"""Testa a app de previsões (previsoes/index.html) com o Playwright.

Abre a app por um servidor local (como no site), no computador (1280) e no telemóvel (390),
passa pelos 4 separadores e por todas as competições e confere que:
  - não há erros na consola nem na página;
  - os jogos têm 1X2 que soma 100% e o resultado mais provável;
  - as tabelas têm as linhas da classificação e as percentagens;
  - o acerto mostra números.
Tira fotografias para _build/shots/previsoes-*.png. Uso: python3 _build/scripts/test_previsoes.py
"""
import functools
import http.server
import json
import os
import sys
import threading

from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(RAIZ, '_build', 'shots')
os.makedirs(SHOTS, exist_ok=True)
ERROS = []


def erro(msg):
    ERROS.append(msg)
    print('  ERRO:', msg)


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    with open(os.path.join(RAIZ, 'previsoes', 'dados.json'), encoding='utf-8') as fh:
        D = json.load(fh)
    # dados coerentes
    for j in D['jogos']:
        s = sum(j['p'])
        if abs(s - 1) > 0.002:
            erro(f'jogo {j["id"]}: 1X2 soma {s}')
        if j['casa'] not in D['equipas'] or j['fora'] not in D['equipas']:
            erro(f'jogo {j["id"]}: equipa sem nome')
    for c, t in D['tabelas'].items():
        if not t['linhas']:
            erro(f'tabela {c} vazia')
        tot = sum(l['z'][0] for l in t['linhas'])
        k = int(''.join(ch for ch in t['zonas'][0] if ch.isdigit()) or 1)  # Campeão = 1, Top 8 = 8
        if abs(tot - k) > 0.01 * k:
            erro(f'tabela {c}: % de {t["zonas"][0]} soma {tot:.3f}')

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencioso, directory=RAIZ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}/previsoes/index.html'

    with sync_playwright() as pw:
        try:
            br = pw.chromium.launch()
        except Exception:  # noqa: BLE001  (na nuvem: o Chromium já instalado)
            br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
        for nome, vp in (('pc', {'width': 1280, 'height': 900}), ('tel', {'width': 390, 'height': 844})):
            print(f'== {nome}')
            ctx = br.new_context(viewport=vp, device_scale_factor=1)
            # sem internet para fora: os emblemas falham e aparece a inicial (também testa isso)
            ctx.route(lambda u: not u.startswith('http://127.0.0.1'), lambda r: r.abort())
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: erro(f'{nome}: erro na página: {e}'))
            pg.on('console', lambda m: erro(f'{nome}: consola: {m.text}') if m.type == 'error' and 'net::' not in m.text and 'Failed to load resource' not in m.text else None)
            pg.goto(url)
            pg.wait_for_selector('#v-jogos .jogo, #v-jogos .vazio', timeout=15000)
            n = pg.locator('#v-jogos .jogo').count()
            print(f'  jogos: {n} (dados: {len(D["jogos"])})')
            if n != len(D['jogos']):
                erro(f'{nome}: {n} cartões de jogo, esperava {len(D["jogos"])}')
            if n:
                pg.locator('#v-jogos .jogo').first.click()
                if not pg.locator('#v-jogos .jogo.aberto .scores div').count():
                    erro(f'{nome}: o cartão não abre')
                # as 4 partes do cartão aberto (V2: mais previsões)
                cart = '#v-jogos .jogo.aberto'
                for sec, texto in (('golos', 'Mais ou menos golos'), ('equipas', 'Marca primeiro'), ('intervalo', 'Intervalo / final'), ('resultado', 'Margem de vitória')):
                    pg.locator(f'{cart} [data-sec="{sec}"]').click()
                    if not pg.locator(cart).count():
                        erro(f'{nome}: o cartão fechou ao mudar para {sec}')
                        break
                    t = pg.locator(cart).text_content()
                    if texto not in t:
                        erro(f'{nome}: parte {sec} sem «{texto}»')
                    if sec == 'golos':
                        pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-golos.png'))
                    if sec == 'intervalo' and nome == 'tel':
                        pg.locator(cart).screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-intervalo.png'))
                    if sec == 'equipas' and nome == 'tel':
                        pg.locator(cart).screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-equipas.png'))
                # contas do browser: distribuições a somar 100%
                somas = pg.evaluate('''() => D.jogos.map(j => { var M = mercados(j);
                    return [M.tot.reduce((a, b) => a + b, 0), M.hd.reduce((a, b) => a + b, 0), M.ht[0] + M.ht[1] + M.ht[2],
                            M.htft.flat().reduce((a, b) => a + b, 0), M.parte[0] + M.parte[1] + M.parte[2],
                            M.primC + M.primF + M.nada, Math.abs(M.over(2.5) - j.o25)]; })''')
                for i, sm in enumerate(somas):
                    if any(abs(x - 1) > 0.01 for x in sm[:6]) or sm[6] > 0.01:
                        erro(f'{nome}: jogo {D["jogos"][i]["id"]}: contas dos mercados não batem {sm}')
                        break
                # destaques: tocar num abre esse jogo
                if pg.locator('#v-jogos details.dest').count():
                    pg.locator('#v-jogos details.dest summary').click()
                    alvo = pg.locator('#v-jogos details.dest [data-ir]').first.get_attribute('data-ir')
                    pg.locator('#v-jogos details.dest [data-ir]').first.click()
                    if not pg.locator(f'#v-jogos .jogo.aberto[data-j="{alvo}"]').count():
                        erro(f'{nome}: o destaque não abre o jogo')
                # fechar: tocar no topo do cartão
                pg.locator(f'{cart} .meta').first.click()
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-jogos.png'))
            # filtros
            for c in ['todas'] + [k for k in D['comps']]:
                pg.locator(f'#v-jogos [data-comp="{c}"]').click()
                esp = len([j for j in D['jogos'] if c == 'todas' or j['comp'] == c])
                got = pg.locator('#v-jogos .jogo').count()
                if got != esp:
                    erro(f'{nome}: filtro {c}: {got} jogos, esperava {esp}')
            pg.locator('#v-jogos [data-comp="todas"]').click()
            # resultados
            pg.locator('#tabs [data-v="resultados"]').click()
            nr = pg.locator('#v-resultados .res').count()
            if any(r.get('prev') and r['prev'].get('o25') is not None for r in D['recentes']) and not pg.locator('#v-resultados .res .extra').count():
                erro(f'{nome}: resultados sem a linha dos golos')
            print(f'  resultados: {nr}')
            if nr != len(D['recentes']):
                erro(f'{nome}: {nr} resultados, esperava {len(D["recentes"])}')
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-resultados.png'))
            # tabelas
            pg.locator('#tabs [data-v="tabelas"]').click()
            for c, t in D['tabelas'].items():
                pg.locator(f'#v-tabelas [data-tab="{c}"]').click()
                linhas = pg.locator('#v-tabelas tbody tr').count()
                if linhas != len(t['linhas']):
                    erro(f'{nome}: tabela {c}: {linhas} linhas, esperava {len(t["linhas"])}')
                if c == 'por.1':
                    pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-tabela.png'))
            pg.locator('#v-tabelas [data-tab="forca"]').click()
            if pg.locator('#v-tabelas tbody tr').count() < 20:
                erro(f'{nome}: força das equipas com poucas linhas')
            # largura: nada a sair do ecrã (a tabela desliza dentro do cartão)
            larg = pg.evaluate('document.documentElement.scrollWidth')
            if larg > vp['width'] + 1:
                erro(f'{nome}: a página é mais larga do que o ecrã ({larg} px)')
            # acerto
            pg.locator('#tabs [data-v="acerto"]').click()
            txt = pg.locator('#v-acerto').inner_text()
            if 'Acerta no vencedor' not in txt and D['acerto'].get('todos'):
                erro(f'{nome}: acerto sem números')
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-acerto.png'), full_page=True)
            # volta a abrir: lembra-se do separador
            pg.reload()
            pg.wait_for_selector('#v-acerto:not([hidden])', timeout=10000)
            pg.locator('#tabs [data-v="jogos"]').click()
            ctx.close()
        # ao vivo: a app pede o marcador à ESPN (aqui uma resposta de imitação)
        if D['jogos']:
            print('== ao vivo')
            j0, j1 = D['jogos'][0], (D['jogos'][1] if len(D['jogos']) > 1 else None)
            from datetime import datetime
            t0 = datetime.fromisoformat(j0['data'].replace('Z', '+00:00')).timestamp() * 1000

            def ev(j, estado, gc, gf, completo, nomeest):
                return {'id': j['id'], 'status': {'displayClock': "55'", 'type': {'state': estado, 'completed': completo, 'name': nomeest}},
                        'competitions': [{'competitors': [{'homeAway': 'home', 'score': str(gc)}, {'homeAway': 'away', 'score': str(gf)}]}]}
            eventos = [ev(j0, 'in', 1, 0, False, 'STATUS_SECOND_HALF')]
            if j1:
                eventos.append(ev(j1, 'post', j1['top'][0][0], j1['top'][0][1], True, 'STATUS_FULL_TIME'))
            pedidos = []

            def espn(route):
                pedidos.append(route.request.url)
                route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'},
                              body=json.dumps({'events': eventos}))
            ctx = br.new_context(viewport={'width': 390, 'height': 844})
            ctx.route(lambda u: not u.startswith('http://127.0.0.1') and 'site.api.espn.com' not in u, lambda r: r.abort())
            ctx.route('**/site.api.espn.com/**', espn)
            ctx.add_init_script(f'window.__PREV_AGORA = {t0 + 30 * 60000};')
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: erro(f'vivo: erro na página: {e}'))
            pg.goto(url)
            pg.wait_for_selector(f'.jogo[data-j="{j0["id"]}"] .live', timeout=10000)
            txt = pg.locator(f'.jogo[data-j="{j0["id"]}"]').inner_text()
            if "55'" not in txt or '1\n' not in txt and '1' not in txt.split('\n'):
                erro(f'vivo: o marcador ao vivo não aparece: {txt[:120]!r}')
            if j1:
                t1 = pg.locator(f'.jogo[data-j="{j1["id"]}"]').inner_text()
                if 'Terminado' not in t1 or 'Exato' not in t1:
                    erro(f'vivo: jogo terminado sem marca de acerto: {t1[:160]!r}')
            if not pedidos:
                erro('vivo: a app não pediu o marcador')
            pg.screenshot(path=os.path.join(SHOTS, 'previsoes-tel-vivo.png'))
            print(f'  pedidos à ESPN: {len(pedidos)}')
            ctx.close()
        br.close()
    srv.shutdown()
    print(f'ERRORS {len(ERROS)}')
    sys.exit(1 if ERROS else 0)


if __name__ == '__main__':
    main()

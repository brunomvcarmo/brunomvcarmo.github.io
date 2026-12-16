#!/usr/bin/env python3
"""Testa a app de previsões (previsoes/index.html) com o Playwright.

Abre a app por um servidor local (como no site), no computador (1280) e no telemóvel (390),
e passa por tudo:
  - Jogos: cartões, as 5 partes do cartão aberto, contas dos mercados (somam 100%), destaques,
    jogo em destaque, filtros de competição e de dia, partilhar;
  - Resultados (com a linha dos golos), Tabelas (corrida ao título, tocar numa equipa abre a página dela);
  - Equipas: procurar, página da equipa, seguir (⭐ e filtro «Minhas»), frente a frente, força;
  - Acerto (gráficos), marcador ao vivo (resposta da ESPN de imitação);
  - sem erros na consola e nada mais largo do que o ecrã.
Tira fotografias para _build/shots/previsoes-*.png. Uso: python3 _build/scripts/test_previsoes.py
"""
import functools
import http.server
import json
import os
import sys
import threading
from datetime import datetime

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


def verifica_dados(D, E):
    for j in D['jogos']:
        if not j.get('ap'):
            continue
        if len(j['ap']) != 3:
            erro(f'jogo {j["id"]}: apostas sem 3 escalões')
        for k, a in enumerate(j['ap']):
            if not a:
                continue
            lo, hi = ((0.6, 1.01), (0.38, 0.6), (0, 0.38))[k]
            if not lo <= a['p'] < hi or a['v'] != int(a['p'] * a['o'] > 1) or not 1 < a['o'] <= 10:
                erro(f'jogo {j["id"]}: aposta {k} fora das regras: {a}')
    for j in D['jogos']:
        if abs(sum(j['p']) - 1) > 0.002:
            erro(f'jogo {j["id"]}: 1X2 soma {sum(j["p"])}')
        if abs(sum(map(sum, j['g'])) - 1) > 0.003:
            erro(f'jogo {j["id"]}: a grelha de resultados soma {sum(map(sum, j["g"]))}')
        if j['casa'] not in D['equipas'] or j['fora'] not in D['equipas']:
            erro(f'jogo {j["id"]}: equipa sem nome')
    for c, t in D['tabelas'].items():
        if not t['linhas']:
            erro(f'tabela {c} vazia')
        tot = sum(l['z'][0] for l in t['linhas'])
        sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
        import previsoes as PV0
        k = dict(PV0.COMPS.get(c, {}).get('zonas', [])).get(t['zonas'][0]) or int(''.join(ch for ch in t['zonas'][0] if ch.isdigit()) or 1)  # Campeão = 1, Top 8 = 8, Sobe = 2
        if abs(tot - k) > 0.01 * k:
            erro(f'tabela {c}: % de {t["zonas"][0]} soma {tot:.3f}')
    for j in D.get('calendario', []):
        if j['casa'] not in D['equipas'] or j['fora'] not in D['equipas']:
            erro(f'calendário {j["id"]}: equipa sem nome')
    for t, fs in D.get('forma', {}).items():
        for x in fs:
            if x[2] not in D['equipas']:
                erro(f'forma de {t}: adversário {x[2]} sem nome')
                break
    for c, e in (E or {}).items():
        n = len(e['datas'])
        if any(len(v) != n for v in e['z'].values()):
            erro(f'evolução {c}: séries com tamanho diferente das datas')


def main():
    with open(os.path.join(RAIZ, 'previsoes', 'dados.json'), encoding='utf-8') as fh:
        D = json.load(fh)
    E = None
    fe = os.path.join(RAIZ, 'previsoes', 'evolucao.json')
    if os.path.exists(fe):
        with open(fe, encoding='utf-8') as fh:
            E = json.load(fh).get('comps')
    verifica_dados(D, E)
    mostra = [c for c, v in D['comps'].items() if v.get('mostra', True)]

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

            def largura(onde):
                lg = pg.evaluate('document.documentElement.scrollWidth')
                if lg > vp['width'] + 1:
                    erro(f'{nome}: {onde}: a página é mais larga do que o ecrã ({lg} px)')

            pg.goto(url)
            pg.wait_for_selector('#v-jogos .jogo, #v-jogos .vazio', timeout=15000)
            n = pg.locator('#v-jogos .jogo').count()
            print(f'  jogos: {n} (dados: {len(D["jogos"])})')
            if n != len(D['jogos']):
                erro(f'{nome}: {n} cartões de jogo, esperava {len(D["jogos"])}')
            if D['jogos'] and not pg.locator('#v-jogos .hero').count():
                erro(f'{nome}: falta o jogo em destaque')
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-jogos.png'))
            if pg.locator('#titulo').inner_text() != 'Jogos' or not any(x in pg.locator('#sub').inner_text() for x in ('hoje', 'próximo jogo')):
                erro(f'{nome}: topo sem o título «Jogos» ou sem os jogos de hoje: {pg.locator("#sub").inner_text()!r}')
            largura('jogos')
            if n:
                pg.locator('#v-jogos .jogo').first.click()
                if not pg.locator('#v-jogos .jogo.aberto .scores div').count():
                    erro(f'{nome}: o cartão não abre')
                cart = '#v-jogos .jogo.aberto'
                for sec, texto in (('golos', 'Mais ou menos golos'), ('equipas', 'Marca primeiro'), ('intervalo', 'Intervalo / final'),
                                   ('forma', 'Confrontos diretos'), ('resultado', 'Margem de vitória')):
                    pg.locator(f'{cart} [data-sec="{sec}"]').click()
                    if not pg.locator(cart).count():
                        erro(f'{nome}: o cartão fechou ao mudar para {sec}')
                        break
                    t = pg.locator(cart).text_content()
                    if texto not in t:
                        erro(f'{nome}: parte {sec} sem «{texto}»')
                    if nome == 'tel' and sec in ('golos', 'forma', 'resultado'):
                        pg.locator(cart).screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-cartao-{sec}.png'))
                largura('cartão aberto')
                # apostas (segura · média · arriscada) num jogo com odds
                ja = next((j for j in D['jogos'] if j.get('ap')), None)
                if ja:
                    pg.locator('#v-jogos .jogo.aberto .meta').first.click()
                    pg.locator(f'#v-jogos .jogo[data-j="{ja["id"]}"]').click()
                    c2 = f'#v-jogos .jogo.aberto[data-j="{ja["id"]}"]'
                    if pg.locator(f'{c2} .ap-linha .apc').count() != sum(1 for a in ja['ap'] if a):
                        erro(f'{nome}: o cartão não mostra as apostas')
                    pg.locator(f'{c2} [data-sec="apostas"]').click()
                    if pg.locator(f'{c2} .ap').count() != 3 or 'odd justa' not in pg.locator(c2).text_content():
                        erro(f'{nome}: a parte «Apostas» não mostra as 3 apostas')
                    if nome == 'tel':
                        pg.locator(c2).screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-cartao-apostas.png'))
                    pg.locator(f'{c2} [data-sec="resultado"]').click()
                    pg.locator(f'{c2} .meta').first.click()
                    pg.locator('#v-jogos .jogo').first.click()
                # separador Apostas: múltipla (a melhor combinação, comparada com todas as combinações em 6 jogos), barra,
                # odd máxima por jogo, «muitos jogos de odd baixa?» e raspadinha (odd ≥ 500/1000, raspar e revelar)
                if any(j.get('od') for j in D['jogos']):
                    if pg.locator('#v-jogos .mult').count():
                        erro(f'{nome}: a múltipla ainda está nos Jogos')
                    mc = pg.evaluate("""() => {
                      var js = D.jogos.filter(j => j.od && estadoJogo(j).st === 'MARCADO').slice(0, 6), out = [];
                      [[1.8, 2, 0], [3, 3, 0], [15, 3, 0], [40, 3, 0], [40, 6, 0], [6, 6, 1.5], [12, 6, 2]].forEach(function (c) {
                        ['real', 'app'].forEach(function (por) {
                          var op = {maxJ: c[1], por: por, oMax: c[2]}, r = multCalc(js, c[0], op), k = por === 'app' ? 'p' : 'r';
                          var P = r.legs.reduce((a, l) => a * l[k], 1), O = r.legs.reduce((a, l) => a * l.o, 1), best = 0;
                          var bad = r.legs.some(l => c[2] && l.o > c[2]);
                          var ls = js.map(j => multPernas(j, op));
                          (function rec(i, o, pp, n) {
                            if (i === ls.length) { if (n > 0 && o >= c[0] - 1e-9 && pp > best) best = pp; return; }
                            rec(i + 1, o, pp, n);
                            if (n < c[1]) ls[i].forEach(m => rec(i + 1, o * m[1], pp * (por === 'app' ? m[2] : probReal(m)), n + 1));
                          })(0, 1, 1, 0);
                          out.push([c[0], c[1], por, r.legs.length, O, P, best, bad]);
                        });
                      });
                      return out; }""")
                    for alvo, mx, por, n, O, P, best, bad in mc:
                        if n and (O < alvo - 1e-6 or n > mx or bad):
                            erro(f'{nome}: múltipla odd {alvo} até {mx}: odd {O:.2f} com {n} jogos')
                        if best and P < best * 0.999:
                            erro(f'{nome}: múltipla odd {alvo} até {mx} ({por}): {P:.4f}, mas havia {best:.4f}')
                        if best and not n:
                            erro(f'{nome}: múltipla odd {alvo} até {mx} ({por}): não encontrou nada')
                    pg.locator('#tabs [data-v="apostas"]').click()
                    if pg.locator('#titulo').inner_text() != 'Apostas':
                        erro(f'{nome}: título do separador Apostas')
                    for v in ('0', '130', '200'):
                        pg.locator('#m-odd').fill(v)
                        pg.wait_for_timeout(350)
                        alvo = float(pg.locator('#m-odd-v').inner_text().replace(',', '.'))
                        tot = pg.locator('#m-res .m-tot .x').first.inner_text() if pg.locator('#m-res .m-tot').count() else None
                        if tot is None or float(tot.replace(',', '.')) < alvo - 0.01:
                            erro(f'{nome}: barra da múltipla: odd {alvo}, total {tot}')
                    # vários dias de uma vez: a múltipla só usa jogos desses dias
                    ds = pg.locator('#v-apostas [data-adia]:not([data-adia="todos"])')
                    if ds.count() >= 3:
                        k1, k2 = ds.nth(0).get_attribute('data-adia'), ds.nth(2).get_attribute('data-adia')
                        ds.nth(0).click(); pg.locator(f'#v-apostas [data-adia="{k2}"]').click(); pg.wait_for_timeout(300)
                        dd = pg.evaluate("() => [EST.aDias.slice().sort(), multJogos().every(j => EST.aDias.indexOf(chaveDia(dt(j.data))) >= 0), document.querySelectorAll('#v-apostas [data-adia].on').length]")
                        if dd[0] != sorted([k1, k2]) or not dd[1] or dd[2] != 2:
                            erro(f'{nome}: escolher vários dias nas Apostas: {dd}')
                        pg.locator(f'#v-apostas [data-adia="{k1}"]').click(); pg.wait_for_timeout(200)
                        if pg.evaluate('EST.aDias') != [k2]:
                            erro(f'{nome}: tirar um dia nas Apostas não funciona')
                        pg.locator('#v-apostas [data-adia="todos"]').click(); pg.wait_for_timeout(200)
                    if pg.locator('#v-apostas .m-opc[open]').count():
                        erro(f'{nome}: «Mais opções» da múltipla devia começar fechado')
                    pg.locator('#v-apostas .m-opc summary').click()
                    pg.locator('[data-mmax="20"]').click()
                    pg.locator('[data-momax="1.5"]').click()
                    if 'até 1,50' not in pg.locator('#m-opc-r').inner_text():
                        erro(f'{nome}: o resumo de «Mais opções» não muda')
                    pg.wait_for_timeout(300)
                    os_ = [float(x.replace('≈', '').replace(',', '.')) for x in pg.locator('#m-res .m-leg .o').all_inner_texts()]
                    if any(o > 1.5 for o in os_) or len(os_) > 20:
                        erro(f'{nome}: «odd de cada jogo até 1,50» não respeitado: {os_}')
                    pg.locator('[data-momax="0"]').click()
                    pg.locator('[data-mmax="8"]').click()
                    pg.locator('#m-odd').fill('80')
                    pg.wait_for_timeout(300)
                    pg.locator('#m-res [data-mx]').first.click()
                    if 'Repor' not in pg.locator('#m-res').inner_text():
                        erro(f'{nome}: tirar um jogo da múltipla não funciona')
                    pg.locator('#m-res [data-mrep]').click()
                    pg.locator('[data-mpor="app"]').click()
                    pg.locator('[data-mpor="real"]').click()
                    pg.locator('.m-mais summary').click()
                    if pg.locator('.m-mais .m-bar').count() < 2:
                        erro(f'{nome}: «muitos jogos de odd baixa?» sem barras')
                    if nome == 'tel':
                        pg.locator('.mult').screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-multipla.png'))
                    pg.locator('[data-asec="raspa"]').click(); pg.wait_for_timeout(200)
                    if pg.locator('#v-apostas .mult').count() or not pg.locator('#v-apostas .raspa').count():
                        erro(f'{nome}: o botão «Raspadinha» não mostra só a raspadinha')
                    for odd in (100, 200, 500, 1000):
                        pg.locator(f'[data-rodd="{odd}"]').click()
                        pg.wait_for_timeout(400)
                        if not pg.locator('#r-box .r-capa').count():
                            erro(f'{nome}: raspadinha {odd} sem camada para raspar'); continue
                        o = float(pg.locator('#r-box .r-topo b').inner_text().replace('.', '').replace(',', '.'))
                        if pg.locator('#r-box .r-leg').count():
                            erro(f'{nome}: raspadinha {odd}: as apostas aparecem antes de raspar')
                        pg.locator('#r-box [data-rrev]').click(); pg.wait_for_timeout(600)
                        nl = pg.locator('#r-box .r-leg').count()
                        om = max(float(x.replace('≈', '').replace(',', '.')) for x in pg.locator('#r-box .r-leg em').all_inner_texts()) if nl else 99
                        if o < odd or nl < 3 or nl > 20 or om > 2:
                            erro(f'{nome}: raspadinha {odd}: odd {o} com {nl} jogos (odd máxima de cada {om})')
                    pg.locator('[data-rnova]').click(); pg.wait_for_timeout(400)
                    pg.locator('.raspa').scroll_into_view_if_needed()
                    bx = pg.locator('#r-box .r-capa').bounding_box()
                    pg.mouse.move(bx['x'] + 10, bx['y'] + 10); pg.mouse.down()
                    for yy in range(10, int(bx['height']), 30):
                        pg.mouse.move(bx['x'] + 10, bx['y'] + yy, steps=2)
                        pg.mouse.move(bx['x'] + bx['width'] - 10, bx['y'] + yy, steps=4)
                    pg.mouse.up(); pg.wait_for_timeout(600)
                    if pg.locator('#r-box .r-capa').count() or not pg.locator('#r-box .r-leg').count():
                        erro(f'{nome}: raspar a raspadinha não a revela')
                    if nome == 'tel':
                        pg.locator('.raspa').screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-raspadinha.png'))
                    pg.locator('[data-rnova]').click(); pg.wait_for_timeout(300)
                    pg.locator('#r-box [data-rrev]').click(); pg.wait_for_timeout(600)
                    if pg.locator('#r-box .r-capa').count():
                        erro(f'{nome}: «Revelar» não revela a raspadinha')
                    # as minhas apostas: guardar a múltipla e a raspadinha, resultados (ganhou / ao vivo / perdeu), valor, guardar depois de recarregar
                    pg.evaluate("() => { GUARD = []; guardGrava(); renderApostas(); }")
                    pg.locator('[data-asec="guard"]').click(); pg.wait_for_timeout(200)
                    if pg.locator('#v-apostas .filtros').count():
                        erro(f'{nome}: «Guardadas» não precisa dos filtros')
                    if 'Ainda não guardaste' not in pg.locator('#g-box').inner_text():
                        erro(f'{nome}: «As minhas apostas» sem a explicação quando está vazia')
                    pg.locator('[data-asec="raspa"]').click(); pg.wait_for_timeout(200)
                    pg.locator('[data-rnova]').click(); pg.wait_for_timeout(300)
                    pg.locator('#r-box [data-rrev]').click(); pg.wait_for_timeout(600)
                    pg.locator('[data-gsave="raspa"]').click(); pg.wait_for_timeout(300)
                    pg.locator('[data-asec="mult"]').click(); pg.wait_for_timeout(300)
                    pg.locator('[data-gsave="mult"]').click(); pg.wait_for_timeout(300)
                    pg.locator('[data-gsave="mult"]').click(); pg.wait_for_timeout(300)
                    if pg.evaluate('GUARD.length') != 2:
                        erro(f'{nome}: guardar apostas: {pg.evaluate("GUARD.length")} guardadas (esperava 2, sem repetir)')
                    ge = pg.evaluate('''() => {
                      function sc(m, w) { for (var a = 0; a < 6; a++) for (var c = 0; c < 6; c++) if (apostaGanha(m, a, c) === w) return [a, c]; }
                      var mu = GUARD[0], ra = GUARD[1], out = [];
                      mu.legs.forEach(l => { var s = sc(l.m, true); D.recentes.push({id: l.id, st: 'FT', gc: s[0], gf: s[1]}); });
                      var s1 = sc(ra.legs[0].m, true); D.recentes.push({id: ra.legs[0].id, st: 'FT', gc: s1[0], gf: s1[1]});
                      VIVO[ra.legs[1].id] = {st: 'LIVE', gc: 1, gf: 0, min: "60'"};
                      out.push(guardEstado(ra).est);
                      var s3 = sc(ra.legs[2].m, false); D.recentes.push({id: ra.legs[2].id, st: 'FT', gc: s3[0], gf: s3[1]});
                      EST.aSec = 'guard'; renderApostas();
                      return out.concat(GUARD.map(a => guardEstado(a).est)); }''')
                    if pg.locator('[data-asec="guard"] .n').inner_text() != '2':
                        erro(f'{nome}: o botão «Guardadas» não mostra quantas há')
                    if ge != ['decorre', 'ganhou', 'perdeu']:
                        erro(f'{nome}: estado das apostas guardadas: {ge}')
                    if pg.locator('#g-box .g-ganhou').count() != 1 or pg.locator('#g-box .g-perdeu').count() != 1:
                        erro(f'{nome}: «As minhas apostas» não mostra ganhou/perdeu')
                    pg.locator('#g-box .g-ganhou summary').click()
                    pg.locator('#g-box .g-ganhou [data-gstake]').fill('10'); pg.wait_for_timeout(900)
                    if 'Recebeste' not in pg.locator('#g-box .g-ganhou').inner_text():
                        erro(f'{nome}: o valor apostado não conta')
                    if nome == 'tel':
                        pg.locator('#g-box').screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-guardadas.png'))
                    # o que fica no aparelho (resultados incluídos, mesmo quando saírem dos resultados recentes)
                    gg = pg.evaluate('''() => { var n = D.recentes.length; D.recentes = D.recentes.filter(r => r.gc != null && r.prev);
                      GUARD = JSON.parse(localStorage.getItem('prev-apostas')); var r = GUARD.map(a => [guardEstado(a).est, a.stake]); renderApostas(); return r; }''')
                    if gg != [['ganhou', 10], ['perdeu', None]]:
                        erro(f'{nome}: as apostas guardadas não ficam no aparelho: {gg}')
                    pg.evaluate("document.querySelector('#g-box .g-ap').open = true"); pg.wait_for_timeout(200)
                    # V10: apagar é «manter premido»: um toque curto não apaga
                    pg.locator('#g-box .g-ap[open] [data-gdel]').first.click(); pg.wait_for_timeout(500)
                    if pg.evaluate('GUARD.length') != 2:
                        erro(f'{nome}: um toque curto em «Apagar» apagou a aposta')
                    bd = pg.locator('#g-box .g-ap[open] [data-gdel]').first.bounding_box()
                    pg.mouse.move(bd['x'] + bd['width'] / 2, bd['y'] + bd['height'] / 2); pg.mouse.down()
                    pg.wait_for_timeout(450)
                    hp = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#g-box [data-gdel].hold-on')||document.body).getPropertyValue('--hp'))||0")
                    if not (0.1 < hp < 0.9):
                        erro(f'{nome}: «manter premido» sem barra a encher ({hp})')
                    pg.wait_for_timeout(700); pg.mouse.up(); pg.wait_for_timeout(500)
                    if pg.evaluate('GUARD.length') != 1:
                        erro(f'{nome}: apagar uma aposta guardada não funciona')
                    pg.evaluate("() => { GUARD = []; guardGrava(); }")
                    pg.locator('#tabs [data-v="jogos"]').click()
                # «ganhou?» igual no Python e na app
                sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
                import previsoes as PV
                casos = [(c, gc, gf) for c in ('1', 'X', '2', '1X', 'X2', '12', 'O2.5', 'U2.5', 'O3.5', 'H+0.5', 'H-1.5', 'A+0.5', 'A-0.5', 'A+1.5', 'H-2.5')
                         for gc in range(4) for gf in range(4)]
                js = pg.evaluate('cs => cs.map(c => apostaGanha(c[0], c[1], c[2]))', casos)
                if js != [bool(PV.aposta_ganha(*c)) for c in casos]:
                    erro(f'{nome}: apostaGanha (app) ≠ aposta_ganha (previsoes.py)')
                somas = pg.evaluate('''() => D.jogos.map(j => { var M = mercados(j);
                    return [M.tot.reduce((a, b) => a + b, 0), M.hd.reduce((a, b) => a + b, 0), M.ht[0] + M.ht[1] + M.ht[2],
                            M.htft.flat().reduce((a, b) => a + b, 0), M.parte[0] + M.parte[1] + M.parte[2],
                            M.primC + M.primF + M.nada, Math.abs(M.over(2.5) - j.o25)]; })''')
                for i, sm in enumerate(somas):
                    if any(abs(x - 1) > 0.01 for x in sm[:6]) or sm[6] > 0.01:
                        erro(f'{nome}: jogo {D["jogos"][i]["id"]}: contas dos mercados não batem {sm}')
                        break
                # palpite: «Ganha X» com 50% ou mais; senão «X ou empate» (igual ao palpite() do previsoes.py)
                pals = pg.evaluate('D.jogos.map(j => palpiteTxt(j))')
                for j, t in zip(D['jogos'], pals):
                    f = 0 if j['p'][0] >= j['p'][2] else 2
                    nm = D['equipas'][j['casa' if f == 0 else 'fora']]
                    nm = (nm.get('c') or nm.get('n')).strip()
                    esp = ('Ganha o ' + nm) if j['p'][f] >= D['modelo'].get('limiar', 0.5) else (nm + ' ou empate')
                    if t != esp:
                        erro(f'{nome}: palpite do jogo {j["id"]}: «{t}», esperava «{esp}»')
                        break
                # o modelo no browser (frente a frente) dá o mesmo que o Python para um jogo da mesma liga
                j0 = next((j for j in D['jogos'] if j['comp'] != 'uefa.champions' and D['params']['liga'].get(j['casa']) == j['comp']
                           and D['params']['liga'].get(j['fora']) == j['comp']), None)
                if j0:
                    p = pg.evaluate(f'preverPar("{j0["casa"]}", "{j0["fora"]}", false).p')
                    if max(abs(a - b) for a, b in zip(p, j0['p'])) > 0.01:
                        erro(f'{nome}: frente a frente ≠ previsão do jogo {j0["id"]}: {p} vs {j0["p"]}')
                # partilhar (sem navigator.share no teste: copia)
                pg.evaluate('navigator.share = undefined')
                pg.locator(f'{cart} [data-partilha]').click()
                pg.locator(f'{cart} .meta').first.click()
                # destaques e jogo em destaque abrem o jogo
                if pg.locator('#v-jogos details.dest').count():
                    pg.locator('#v-jogos details.dest summary').click()
                    alvo = pg.locator('#v-jogos details.dest [data-ir]').first.get_attribute('data-ir')
                    pg.locator('#v-jogos details.dest [data-ir]').first.click()
                    if not pg.locator(f'#v-jogos .jogo.aberto[data-j="{alvo}"]').count():
                        erro(f'{nome}: o destaque não abre o jogo')
                alvo = pg.locator('#v-jogos .hero').get_attribute('data-ir')
                pg.locator('#v-jogos .hero').click()
                if not pg.locator(f'#v-jogos .jogo.aberto[data-j="{alvo}"]').count():
                    erro(f'{nome}: o jogo em destaque não abre o jogo')
            # filtros de competição e de dia
            for c in ['todas'] + mostra:
                pg.locator(f'#v-jogos [data-comp="{c}"]').click()
                esp = len([j for j in D['jogos'] if c == 'todas' or j['comp'] == c])
                got = pg.locator('#v-jogos .jogo').count()
                if got != esp:
                    erro(f'{nome}: filtro {c}: {got} jogos, esperava {esp}')
            pg.locator('#v-jogos [data-comp="todas"]').click()
            dias = pg.locator('#v-jogos .dias [data-dia]')
            if dias.count() > 2:
                k = dias.nth(2).get_attribute('data-dia')
                dias.nth(2).click()
                esp = pg.evaluate(f'D.jogos.filter(j => chaveDia(dt(j.data)) === "{k}").length')
                if pg.locator('#v-jogos .jogo').count() != esp:
                    erro(f'{nome}: filtro do dia {k}: {pg.locator("#v-jogos .jogo").count()} jogos, esperava {esp}')
                pg.locator('#v-jogos [data-dia="todos"]').click()
            # resultados
            pg.locator('#tabs [data-v="resultados"]').click()
            nr = pg.locator('#v-resultados .res').count()
            print(f'  resultados: {nr}')
            if nr != len(D['recentes']):
                erro(f'{nome}: {nr} resultados, esperava {len(D["recentes"])}')
            if any(r.get('prev') and r['prev'].get('o25') is not None for r in D['recentes']) and not pg.locator('#v-resultados .res .extra').count():
                erro(f'{nome}: resultados sem a linha dos golos')
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-resultados.png'))
            if pg.locator('#titulo').inner_text() != 'Resultados':
                erro(f'{nome}: o título do topo não muda com o separador')
            # tabelas
            pg.locator('#tabs [data-v="tabelas"]').click()
            for c, t in D['tabelas'].items():
                pg.locator(f'#v-tabelas [data-tab="{c}"]').click()
                linhas = pg.locator('#v-tabelas tbody tr').count()
                if linhas != len(t['linhas']):
                    erro(f'{nome}: tabela {c}: {linhas} linhas, esperava {len(t["linhas"])}')
                # zonas (Champions, descida…): um número colorido em cada lugar com zona e a legenda
                if t.get('regioes'):
                    nz = sum(min(b, len(t['linhas'])) - a + 1 for a, b, _, _ in t['regioes'] if a <= len(t['linhas']))
                    if pg.locator('#v-tabelas tbody .zb').count() != nz:
                        erro(f'{nome}: tabela {c}: {pg.locator("#v-tabelas tbody .zb").count()} lugares com zona, esperava {nz}')
                    if pg.locator('#v-tabelas .zleg span').count() != len({(z[2], z[3]) for z in t['regioes']}):
                        erro(f'{nome}: tabela {c}: legenda das zonas incompleta')
                if E and c in E and len(E[c]['datas']) >= 2 and not pg.locator('#v-tabelas .graf svg polyline').count():
                    erro(f'{nome}: tabela {c} sem a corrida')
                if c == 'por.1':
                    pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-tabela.png'), full_page=nome == 'tel')
                    if pg.locator('#v-tabelas [data-corr="desce"]').count():
                        pg.locator('#v-tabelas [data-corr="desce"]').click()
                        pg.locator('#v-tabelas [data-corr="z"]').click()
            largura('tabelas')
            # tocar numa linha da tabela abre a página da equipa
            pg.locator(f'#v-tabelas [data-tab="{next(iter(D["tabelas"]))}"]').click()
            pg.locator('#v-tabelas tbody tr').first.click()
            pg.wait_for_selector('#folha.on', timeout=5000)
            txt = pg.locator('#folha').text_content()
            for palavra in ('Próximos jogos', 'Força segundo o modelo'):
                if palavra not in txt:
                    erro(f'{nome}: página da equipa sem «{palavra}»')
            pg.wait_for_timeout(350)
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-equipa.png'))
            pg.locator('#folha [data-fechar]').click()
            pg.wait_for_timeout(300)
            if pg.locator('#folha.on').count():
                erro(f'{nome}: a página da equipa não fecha')
            # equipas: procurar, seguir, frente a frente
            pg.locator('#tabs [data-v="equipas"]').click()
            pg.locator('#busca').fill('benf')
            if not pg.locator('#busca-res .le').count():
                erro(f'{nome}: a procura de «benf» não encontra nada')
            else:
                pg.locator('#busca-res .le').first.click()
                pg.wait_for_selector('#folha.on', timeout=5000)
                pg.locator('#folha [data-fav]').click()
                pg.locator('#folha [data-fechar]').click()
                pg.wait_for_timeout(300)
                if not pg.locator('#v-equipas .favc').count():
                    erro(f'{nome}: a equipa seguida não aparece em «As minhas equipas»')
            if not pg.locator('#ff .res-ff').count():
                erro(f'{nome}: frente a frente sem resultado')
            else:
                opts = pg.locator('#ff-f option')
                if opts.count() > 5:
                    v = opts.nth(5).get_attribute('value')
                    pg.select_option('#ff-f', v)
                    sm = pg.evaluate('SIM.p[0] + SIM.p[1] + SIM.p[2]')
                    if abs(sm - 1) > 0.002 or pg.evaluate('SIM.fora') != v:
                        erro(f'{nome}: frente a frente não muda/soma {sm}')
                pg.locator('#ff [data-campo="neutro"]').click()
                pg.locator('#ff [data-sec="golos"]').click()
                if 'Mais ou menos golos' not in pg.locator('#ff').text_content():
                    erro(f'{nome}: frente a frente: a parte dos golos não abre')
                pg.locator('#ff-t').click()
            if pg.locator('#v-equipas table.cl tbody tr').count() < 20:
                erro(f'{nome}: força das equipas com poucas linhas')
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-equipas.png'), full_page=True)
            largura('equipas')
            # o filtro «Minhas» nos jogos
            pg.locator('#tabs [data-v="jogos"]').click()
            if not pg.locator('#v-jogos [data-comp="fav"]').count():
                erro(f'{nome}: falta o filtro «⭐ Minhas»')
            else:
                pg.locator('#v-jogos [data-comp="fav"]').click()
                esp = pg.evaluate('D.jogos.filter(j => eFav(j.casa) || eFav(j.fora)).length')
                if pg.locator('#v-jogos .jogo').count() != esp:
                    erro(f'{nome}: filtro «Minhas»: {pg.locator("#v-jogos .jogo").count()} jogos, esperava {esp}')
                pg.locator('#v-jogos [data-comp="todas"]').click()
            # acerto: já não está na barra de baixo (5 botões); abre-se pelos Resultados ou pelo selo do topo
            if pg.locator('#tabs button').count() != 5:
                erro(f'{nome}: a barra de baixo devia ter 5 botões')
            pg.locator('#tabs [data-v="resultados"]').click()
            if pg.locator('#v-resultados [data-vista="acerto"]').count():
                pg.locator('#v-resultados [data-vista="acerto"]').click()
            else:
                pg.locator('#pill').click()
            if pg.locator('#titulo').inner_text() != 'Acerto' or pg.locator('#tabs button.on').get_attribute('data-v') != 'resultados':
                erro(f'{nome}: não chega ao Acerto pelos Resultados')
            pg.locator('#v-acerto [data-vista="resultados"]').click()
            if pg.locator('#titulo').inner_text() != 'Resultados':
                erro(f'{nome}: «‹ Resultados» no Acerto não volta')
            pg.locator('#pill').click()
            txt = pg.locator('#v-acerto').inner_text()
            if D['acerto'].get('todos'):
                if 'Acerta no vencedor' not in txt:
                    erro(f'{nome}: acerto sem números')
                if D['acerto']['todos'].get('calib') and pg.locator('#v-acerto .graf svg').count() < 1:
                    erro(f'{nome}: acerto sem gráficos')
            pg.screenshot(path=os.path.join(SHOTS, f'previsoes-{nome}-acerto.png'), full_page=True)
            largura('acerto')
            # volta a abrir: lembra-se do separador
            pg.reload()
            pg.wait_for_selector('#v-acerto:not([hidden])', timeout=10000)
            ctx.close()

        # ao vivo: a app pede o marcador à ESPN (aqui uma resposta de imitação)
        if D['jogos']:
            print('== ao vivo')
            j0, j1 = D['jogos'][0], (D['jogos'][1] if len(D['jogos']) > 1 else None)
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
            ctx.add_init_script(f'window.__PREV_AGORA = {t0 + 30 * 60000}; localStorage.clear();')
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: erro(f'vivo: erro na página: {e}'))
            pg.goto(url)
            pg.wait_for_selector(f'.jogo[data-j="{j0["id"]}"] .live', timeout=10000)
            txt = pg.locator(f'.jogo[data-j="{j0["id"]}"]').inner_text()
            if "55'" not in txt or '1' not in txt.split('\n'):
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

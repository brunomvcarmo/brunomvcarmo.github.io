#!/usr/bin/env python3
"""Testa as microinterações da app de previsões (V10) com o Playwright.

Computador (rato), telemóvel (toque) e «menos movimento»:
  1. carregar encolhe o botão  2. manter premido para apagar (rato e teclado)  3. botões magnéticos (só rato)
  4. pílula que desliza nos filtros  5. esqueleto enquanto os dados chegam  6. botão → progresso → ✓ / erro e tentar de novo
  7. menu ⋯ dentro do ecrã, vira para cima perto do fundo, teclado  8. pesquisa que se expande  9. inclinação dos cartões (só rato)
e nada mais largo do que o ecrã, sem erros na consola. Uso: python3 _build/scripts/test_previsoes_micro.py
"""
import functools
import http.server
import os
import threading
import time

from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(RAIZ, '_build', 'shots')
os.makedirs(SHOTS, exist_ok=True)
ERROS = []


def erro(msg):
    ERROS.append(msg)
    print('  ERRO:', msg)


ATRASO = {'dados.json': 0, 'evolucao.json': 0}   # segundos, para ver o esqueleto e o progresso


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        for k, v in ATRASO.items():
            if k in self.path and v:
                time.sleep(v)
        super().do_GET()


def escala(pg, sel):
    return pg.evaluate('''s => { var e = document.querySelector(s); if (!e) return null;
      var m = new DOMMatrix(getComputedStyle(e).transform); return Math.hypot(m.a, m.b); }''', sel)


def var(pg, sel, v):
    return pg.evaluate('([s, v]) => { var e = document.querySelector(s); return e ? (parseFloat(getComputedStyle(e).getPropertyValue(v)) || 0) : null; }', [sel, v])


def novo(br, url, nome, **kw):
    ctx = br.new_context(device_scale_factor=1, **kw)
    ctx.route(lambda u: not u.startswith('http://127.0.0.1'), lambda r: r.abort())
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: erro(f'{nome}: erro na página: {e}'))
    pg.on('console', lambda m: erro(f'{nome}: consola: {m.text}') if m.type == 'error' and 'net::' not in m.text and 'Failed to load resource' not in m.text else None)
    return ctx, pg


def largura(pg, nome, onde):
    w = pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
    if w > 1:
        erro(f'{nome}: {onde}: a página é {w}px mais larga do que o ecrã')


def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencioso, directory=RAIZ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}/previsoes/index.html'
    with sync_playwright() as pw:
        try:
            br = pw.chromium.launch()
        except Exception:  # noqa: BLE001
            br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')

        # ---- 5. esqueleto com a forma dos cartões enquanto o dados.json não chega
        for nome, kw in (('pc', {'viewport': {'width': 1280, 'height': 900}}),
                         ('tel', {'viewport': {'width': 390, 'height': 844}, 'has_touch': True, 'is_mobile': True})):
            print(f'== esqueleto ({nome})')
            ctx, pg = novo(br, url, nome, **kw)
            ATRASO.update({'dados.json': 1.2, 'evolucao.json': 2.5})
            pg.goto(url, wait_until='commit')
            pg.wait_for_timeout(300)
            n = pg.locator('#v-jogos .sk-jogo').count()
            if n < 3 or pg.locator('#v-jogos[aria-busy="true"]').count() != 1:
                erro(f'{nome}: sem esqueleto enquanto os dados chegam ({n} cartões)')
            if nome == 'tel':
                pg.screenshot(path=os.path.join(SHOTS, 'previsoes-tel-esqueleto.png'))
            sk = pg.locator('#v-jogos .sk-jogo').first.bounding_box()
            pg.wait_for_selector('#v-jogos .jogo', timeout=8000)
            jb = pg.locator('#v-jogos .jogo').first.bounding_box()
            if pg.locator('#v-jogos .sk-jogo').count() or pg.locator('#v-jogos[aria-busy]').count():
                erro(f'{nome}: o esqueleto fica depois de os dados chegarem')
            if sk and jb and abs(sk['width'] - jb['width']) > 2:
                erro(f'{nome}: o esqueleto não tem a largura do cartão ({sk["width"]} vs {jb["width"]})')
            pg.locator('#tabs [data-v="tabelas"]').click(); pg.wait_for_timeout(300)
            if not pg.locator('#v-tabelas .sk-graf').count():
                erro(f'{nome}: sem esqueleto no gráfico da corrida enquanto a evolução chega')
            pg.wait_for_timeout(2800)
            if pg.locator('#v-tabelas .sk-graf').count():
                erro(f'{nome}: o esqueleto do gráfico não sai')
            ATRASO.update({'dados.json': 0, 'evolucao.json': 0})
            ctx.close()

        for nome, kw in (('pc', {'viewport': {'width': 1280, 'height': 900}}),
                         ('tel', {'viewport': {'width': 390, 'height': 844}, 'has_touch': True, 'is_mobile': True})):
            print(f'== {nome}')
            rato = nome == 'pc'
            ctx, pg = novo(br, url, nome, **kw)
            pg.goto(url)
            pg.wait_for_selector('#v-jogos .jogo', timeout=10000)
            pg.wait_for_timeout(400)

            # ---- 4. pílula que desliza (filtros de competição e de dias, barra de baixo)
            for sel in ('#v-jogos .chips', '#tabs'):
                if not pg.locator(f'{sel} > .glide').count():
                    erro(f'{nome}: {sel} sem a pílula que desliza')
            bs = pg.locator('#v-jogos .chips > button')
            alvo = bs.nth(2)
            alvo.scroll_into_view_if_needed()
            if rato:
                # ---- 1. carregar encolhe (o cartão ainda não mudou)
                bb = alvo.bounding_box()
                pg.mouse.move(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.mouse.down(); pg.wait_for_timeout(220)
                s = escala(pg, '#v-jogos .chips > button:nth-of-type(3)')
                if not s or s > 0.97:
                    erro(f'{nome}: carregar num filtro não o encolhe (escala {s})')
                pg.mouse.up()
            else:
                alvo.tap()
            if rato:
                pass
            pg.wait_for_timeout(700)
            g = pg.locator('#v-jogos .chips > .glide').bounding_box()
            on = pg.locator('#v-jogos .chips > button.on').bounding_box()
            if not g or not on or abs(g['x'] - on['x']) > 2 or abs(g['width'] - on['width']) > 2:
                erro(f'{nome}: a pílula não acaba por baixo do filtro escolhido ({g} vs {on})')
            pg.locator('#v-jogos .chips > button').first.click(); pg.wait_for_timeout(600)
            pg.locator('#tabs [data-v="resultados"]').click(); pg.wait_for_timeout(150)
            g1 = pg.locator('#tabs > .glide').bounding_box()
            pg.wait_for_timeout(600)
            g2 = pg.locator('#tabs > .glide').bounding_box()
            ic = pg.locator('#tabs [data-v="resultados"] .ic').bounding_box()
            if not g2 or abs(g2['x'] - ic['x']) > 2:
                erro(f'{nome}: a pílula da barra de baixo não vai para «Resultados»')
            if g1 and g2 and abs(g1['x'] - g2['x']) < 1:
                erro(f'{nome}: a pílula da barra de baixo salta em vez de deslizar')
            pg.locator('#tabs [data-v="jogos"]').click(); pg.wait_for_timeout(400)

            # ---- 9. inclinação dos cartões (só rato) e 3. botões magnéticos
            hero = pg.locator('#v-jogos .hero')
            if hero.count():
                hero.scroll_into_view_if_needed()
                hb = hero.bounding_box()
                if rato:
                    pg.mouse.move(hb['x'] + 20, hb['y'] + 20)
                    pg.mouse.move(hb['x'] + hb['width'] - 30, hb['y'] + hb['height'] - 20, steps=8); pg.wait_for_timeout(250)
                    rx, ry = var(pg, '#v-jogos .hero', '--rx'), var(pg, '#v-jogos .hero', '--ry')
                    if not (rx or ry) or max(abs(rx), abs(ry)) > 3.2:
                        erro(f'{nome}: o jogo em destaque não se inclina com o rato (--rx {rx}, --ry {ry})')
                    pg.mouse.move(5, 5, steps=4); pg.wait_for_timeout(900)
                    rx, ry = var(pg, '#v-jogos .hero', '--rx'), var(pg, '#v-jogos .hero', '--ry')
                    if abs(rx) > 0.05 or abs(ry) > 0.05:
                        erro(f'{nome}: o destaque não volta ao lugar quando o rato sai ({rx}, {ry})')
                else:
                    hero.tap(); pg.wait_for_timeout(500)
                    if var(pg, '#v-jogos .hero', '--rx') or var(pg, '#v-jogos .hero', '--ry'):
                        erro(f'{nome}: o destaque inclina-se com o toque')
                    pg.evaluate('window.scrollTo(0,0)')
            pb = pg.locator('#pill').bounding_box()
            if rato:
                pg.mouse.move(pb['x'] - 14, pb['y'] + pb['height'] / 2, steps=4); pg.wait_for_timeout(300)
                mx = var(pg, '#pill', '--mx')
                if not mx or mx >= 0 or mx < -6.5:
                    erro(f'{nome}: o selo do acerto não é atraído pelo rato (--mx {mx})')
                pg.mouse.move(pb['x'] - 200, pb['y'] + 300, steps=4); pg.wait_for_timeout(500)
                if abs(var(pg, '#pill', '--mx') or 0) > 0.1:
                    erro(f'{nome}: o selo não volta ao lugar')

            # ---- 8. pesquisa que se expande
            pg.locator('#srch-b').click(); pg.wait_for_timeout(350)
            if not pg.locator('.top.srch-on').count() or pg.evaluate('document.activeElement.id') != 'srch-i':
                erro(f'{nome}: a lupa não abre a pesquisa com o cursor lá')
            if pg.locator('#srch-b').get_attribute('aria-expanded') != 'true':
                erro(f'{nome}: a lupa sem aria-expanded')
            sb = pg.locator('#srch-i').bounding_box()
            if not sb or sb['width'] < 120:
                erro(f'{nome}: a caixa de pesquisa não cresce ({sb})')
            pg.keyboard.type('benf'); pg.wait_for_timeout(250)
            rt = pg.locator('#srch-r').inner_text() if pg.locator('#srch-r.on').count() else ''
            if 'Benfica' not in rt:
                erro(f'{nome}: procurar «benf» não mostra o Benfica')
            rb = pg.locator('#srch-r').bounding_box()
            vw = pg.evaluate('document.documentElement.clientWidth')
            if rb and (rb['x'] < 0 or rb['x'] + rb['width'] > vw + 1):
                erro(f'{nome}: os resultados da pesquisa saem do ecrã')
            if nome == 'tel':
                pg.screenshot(path=os.path.join(SHOTS, 'previsoes-tel-pesquisa.png'))
            pg.keyboard.press('Enter')
            try:
                pg.wait_for_selector('#folha.on', timeout=3000)
                if 'Benfica' not in pg.locator('#folha h2').inner_text():
                    erro(f'{nome}: Enter na pesquisa não abre o Benfica')
                pg.locator('#folha [data-fechar]').click(); pg.wait_for_timeout(500)
            except Exception:  # noqa: BLE001
                erro(f'{nome}: Enter na pesquisa não abre a página da equipa')
            if pg.locator('.top.srch-on').count():
                erro(f'{nome}: a pesquisa não fecha depois de escolher')
            pg.locator('#srch-b').click(); pg.wait_for_timeout(300)
            pg.keyboard.type('xyzqq'); pg.wait_for_timeout(200)
            if 'Nenhuma equipa' not in pg.locator('#srch-r').inner_text():
                erro(f'{nome}: pesquisa sem resultados sem explicação')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
            if pg.locator('.top.srch-on').count() or pg.locator('#srch-r.on').count():
                erro(f'{nome}: Escape não fecha a pesquisa')
            if pg.evaluate('document.activeElement.id') != 'srch-b':
                erro(f'{nome}: depois do Escape o foco não volta à lupa')

            # ---- 7. menu ⋯ dos cartões
            pg.evaluate("() => { EST.abertos = {}; RENDER.jogos(); window.scrollTo(0,0); }")
            mb = pg.locator('#v-jogos .jogo .mais-b').first
            mb.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            mb.click(); pg.wait_for_timeout(350)
            m = pg.locator('.menu.on')
            if not m.count():
                erro(f'{nome}: o ⋯ não abre o menu')
            else:
                bx, tb = m.bounding_box(), mb.bounding_box()
                vh = pg.evaluate('innerHeight')
                if bx['x'] < 0 or bx['x'] + bx['width'] > vw + 1 or bx['y'] < 0 or bx['y'] + bx['height'] > vh:
                    erro(f'{nome}: o menu sai do ecrã ({bx})')
                if not (bx['y'] >= tb['y'] + tb['height'] - 1 or bx['y'] + bx['height'] <= tb['y'] + 1):
                    erro(f'{nome}: o menu tapa o botão que o abriu')
                if mb.get_attribute('aria-expanded') != 'true' or pg.evaluate("document.activeElement.getAttribute('role')") != 'menuitem':
                    erro(f'{nome}: menu sem aria-expanded ou sem foco no 1.º item')
                pg.keyboard.press('ArrowDown')
                if pg.evaluate("[...document.querySelectorAll('.menu button')].indexOf(document.activeElement)") != 1:
                    erro(f'{nome}: a seta não muda de item no menu')
                if nome == 'tel':
                    pg.screenshot(path=os.path.join(SHOTS, 'previsoes-tel-menu.png'))
                pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
                if pg.locator('.menu').count():
                    erro(f'{nome}: Escape não fecha o menu')
                if pg.evaluate("document.activeElement.classList.contains('mais-b')") is not True:
                    erro(f'{nome}: o foco não volta ao ⋯')
            # perto do fundo do ecrã abre para cima
            pg.evaluate('''() => { var bs = [...document.querySelectorAll('#v-jogos .jogo .mais-b')];
              var b = bs[Math.min(5, bs.length - 1)]; var r = b.getBoundingClientRect();
              window.scrollBy(0, r.top - innerHeight + (innerWidth < 900 ? 110 : 40)); }''')
            pg.wait_for_timeout(300)
            mb2 = pg.locator('#v-jogos .jogo .mais-b').nth(5)
            mb2.click(); pg.wait_for_timeout(350)
            if not pg.locator('.menu.on.cima').count():
                erro(f'{nome}: perto do fundo o menu não abre para cima')
            else:
                bx, tb = pg.locator('.menu.on').bounding_box(), mb2.bounding_box()
                if bx['y'] + bx['height'] > tb['y'] + 1:
                    erro(f'{nome}: o menu para cima não fica acima do botão')
            # escolher «Página do …» abre a equipa
            pg.locator('.menu.on [data-mi="0"]').click()
            try:
                pg.wait_for_selector('#folha.on', timeout=3000)
                pg.locator('#folha [data-fechar]').click(); pg.wait_for_timeout(500)
            except Exception:  # noqa: BLE001
                erro(f'{nome}: «Página do …» do menu não abre a equipa')
            # o ⋯ não abre o cartão
            pg.evaluate('window.scrollTo(0,0)')
            if pg.locator('#v-jogos .jogo.aberto').count():
                erro(f'{nome}: tocar no ⋯ abriu o cartão')
            # teclado: Tab chega a um cartão e Enter abre-o
            pg.locator('#v-jogos .jogo').first.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
            if not pg.locator('#v-jogos .jogo.aberto').count():
                erro(f'{nome}: Enter num cartão com foco não o abre')
            pg.locator('#v-jogos .jogo.aberto').first.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)

            # ---- 6. botão → progresso: atualizar (sucesso, erro e tentar de novo) e raspadinha
            pg.evaluate('window.scrollTo(0,0)')
            ATRASO['dados.json'] = 0.8
            pg.locator('#quando').click(); pg.wait_for_timeout(250)
            if not pg.locator('#quando.bp-load[disabled]').count():
                erro(f'{nome}: «atualizar» não mostra que está a trabalhar')
            pg.wait_for_timeout(1500)
            if 'Atualizado' not in pg.locator('#quando').inner_text():
                erro(f'{nome}: «atualizar» sem o ✓ no fim ({pg.locator("#quando").inner_text()})')
            pg.wait_for_timeout(1600)
            if 'há' not in pg.locator('#quando').inner_text() and 'em ' not in pg.locator('#quando').inner_text():
                erro(f'{nome}: o botão não volta a mostrar a hora')
            if not pg.locator('#v-jogos .jogo').count():
                erro(f'{nome}: depois de atualizar não há jogos')
            ATRASO['dados.json'] = 0
            pg.route('**/dados.json*', lambda r: r.abort())
            pg.locator('#quando').click(); pg.wait_for_timeout(600)
            if not pg.locator('#quando.bp-err').count() or 'tentar de novo' not in pg.locator('#quando').inner_text():
                erro(f'{nome}: «atualizar» sem rede não diz «tentar de novo»')
            pg.unroute('**/dados.json*')
            pg.locator('#quando').click(); pg.wait_for_timeout(1200)
            if pg.locator('#quando.bp-err').count():
                erro(f'{nome}: «tentar de novo» não volta a tentar')
            pg.wait_for_timeout(1600)

            pg.locator('#tabs [data-v="apostas"]').click(); pg.wait_for_timeout(300)
            pg.locator('[data-asec="raspa"]').click(); pg.wait_for_timeout(300)
            pg.evaluate("document.querySelector('[data-rnova]').click(); document.querySelector('[data-rnova]').click()")
            pg.wait_for_timeout(30)
            seen = pg.evaluate("document.querySelector('[data-rnova]').className")
            pg.wait_for_timeout(1500)
            t = pg.locator('[data-rnova]').inner_text()
            if 'bp-' not in seen and 'Pronta' not in t:
                erro(f'{nome}: «Nova raspadinha» não mostra progresso ({seen} / {t})')
            if not pg.locator('#r-box .r-capa').count():
                erro(f'{nome}: a raspadinha não aparece depois do progresso')

            # ---- 2. manter premido para apagar (rato/toque e teclado)
            pg.locator('[data-rrev]').click(); pg.wait_for_timeout(500)
            pg.evaluate("() => { GUARD = []; guardGrava(); }")
            pg.locator('[data-gsave="raspa"]').click(); pg.wait_for_timeout(300)
            pg.locator('[data-asec="mult"]').click(); pg.wait_for_timeout(300)
            pg.locator('[data-gsave="mult"]').click(); pg.wait_for_timeout(300)
            if 'Guardada' not in pg.locator('[data-gsave="mult"]').inner_text():
                erro(f'{nome}: o botão «Guardar» não diz que guardou')
            if pg.evaluate('GUARD.length') != 2:
                erro(f'{nome}: guardar: {pg.evaluate("GUARD.length")} apostas')
            pg.locator('[data-asec="guard"]').click(); pg.wait_for_timeout(300)
            pg.evaluate("document.querySelector('#g-box .g-ap').open = true")
            d = pg.locator('#g-box .g-ap[open] [data-gdel]').first
            d.focus()
            pg.keyboard.down('Space'); pg.wait_for_timeout(300); pg.keyboard.up('Space'); pg.wait_for_timeout(400)
            if pg.evaluate('GUARD.length') != 2:
                erro(f'{nome}: Espaço curto apagou a aposta')
            if 'Mantém premido' not in pg.locator('#toast').inner_text():
                erro(f'{nome}: largar cedo não explica que é para manter premido')
            d.focus()
            pg.keyboard.down('Space'); pg.wait_for_timeout(1150); pg.keyboard.up('Space'); pg.wait_for_timeout(600)
            if pg.evaluate('GUARD.length') != 1:
                erro(f'{nome}: manter o Espaço premido não apaga ({pg.evaluate("GUARD.length")})')
            pg.evaluate("document.querySelector('#g-box .g-ap').open = true")
            d = pg.locator('#g-box .g-ap[open] [data-gdel]').first
            d.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            bb = d.bounding_box()
            if not rato:
                # toque: carregar e sair do botão a meio cancela
                pg.mouse.move(bb['x'] + 10, bb['y'] + 10); pg.mouse.down(); pg.wait_for_timeout(400)
                pg.mouse.move(bb['x'] + 10, bb['y'] - 80); pg.wait_for_timeout(700); pg.mouse.up(); pg.wait_for_timeout(300)
                if pg.evaluate('GUARD.length') != 1:
                    erro(f'{nome}: sair do botão a meio não cancela o apagar')
            pg.mouse.move(bb['x'] + 10, bb['y'] + 10); pg.mouse.down(); pg.wait_for_timeout(1100); pg.mouse.up(); pg.wait_for_timeout(600)
            if pg.evaluate('GUARD.length') != 0:
                erro(f'{nome}: manter premido não apaga')
            largura(pg, nome, 'apostas')
            pg.locator('#tabs [data-v="jogos"]').click(); pg.wait_for_timeout(300)
            largura(pg, nome, 'jogos')
            # foco visível
            pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
            ow = pg.evaluate("getComputedStyle(document.activeElement).outlineStyle")
            if ow in ('none', ''):
                erro(f'{nome}: o foco com o teclado não se vê')
            ctx.close()

        # ---- menos movimento: nada se inclina, nada se move
        print('== menos movimento')
        ctx, pg = novo(br, url, 'calmo', viewport={'width': 1280, 'height': 900}, reduced_motion='reduce')
        pg.goto(url)
        pg.wait_for_selector('#v-jogos .jogo', timeout=10000)
        hb = pg.locator('#v-jogos .hero').bounding_box()
        pg.mouse.move(hb['x'] + 20, hb['y'] + 20)
        pg.mouse.move(hb['x'] + hb['width'] - 30, hb['y'] + hb['height'] - 20, steps=8); pg.wait_for_timeout(300)
        if var(pg, '#v-jogos .hero', '--rx') or var(pg, '#v-jogos .hero', '--ry'):
            erro('calmo: o destaque inclina-se com «menos movimento»')
        pb = pg.locator('#pill').bounding_box()
        pg.mouse.move(pb['x'] - 14, pb['y'] + pb['height'] / 2, steps=4); pg.wait_for_timeout(300)
        if var(pg, '#pill', '--mx'):
            erro('calmo: o selo é atraído com «menos movimento»')
        tr = pg.evaluate("getComputedStyle(document.querySelector('#v-jogos .chips > .glide') || document.body).transitionDuration")
        if tr not in ('0s', None):
            erro(f'calmo: a pílula anima com «menos movimento» ({tr})')
        ctx.close()
        br.close()
    srv.shutdown()
    print('ERRORS', len(ERROS))


if __name__ == '__main__':
    main()

"""V70: palpites na nuvem — servidor que imita a API REST do Firebase e dois aparelhos (o Bruno grava os palpites; o
aparelho do Marco vê «O Bruno já fez os dele ✓»). Sem códigos: cada aparelho já começa desbloqueado (fpl-nuvem-ok).
Uso (a partir da raiz): python3 _build/scripts/test_nuvem_palpites.py"""
import asyncio, json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.async_api import async_playwright
DB = {}

async def escolhe(pg, m):
    """V73: no telemóvel a equipa muda-se no topo (toca no nome → folha com as duas); no computador, no menu lateral."""
    if await pg.is_visible('#topa-btn'):
        await pg.click('#topa-btn'); await pg.wait_for_timeout(150); await pg.click(f'.tsheet [data-tsheet="{m}"]')
    else:
        await pg.click(f'.mswitch-btn[data-manager="{m}"]')

def setp(path, v):
    ks=[k for k in path.split('/') if k]; d=DB
    for k in ks[:-1]: d=d.setdefault(k,{})
    d[ks[-1]]=v
def getp(path):
    d=DB
    for k in [k for k in path.split('/') if k]:
        d=d.get(k) if isinstance(d,dict) else None
        if d is None: return None
    return d
class H(BaseHTTPRequestHandler):
    def _h(self):
        self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Methods','GET,PUT,OPTIONS'); self.send_header('Access-Control-Allow-Headers','*')
    def do_OPTIONS(self): self.send_response(204); self._h(); self.end_headers()
    def do_GET(self):
        p=self.path.split('?')[0][:-5]; b=json.dumps(getp(p)).encode(); self.send_response(200); self._h(); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b)
    def do_PUT(self):
        n=int(self.headers['Content-Length']); v=json.loads(self.rfile.read(n))
        if isinstance(v,dict) and v.get('t')=={'.sv':'timestamp'}: v['t']=int(time.time()*1000)
        setp(self.path.split('?')[0][:-5], v); b=json.dumps(v).encode(); self.send_response(200); self._h(); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
srv=ThreadingHTTPServer(('127.0.0.1',0),H); port=srv.server_port; threading.Thread(target=srv.serve_forever,daemon=True).start()
URL = (Path(__file__).resolve().parents[2] / 'index.html').as_uri()
INIT = lambda m: f"window.__NUVEM_DB='http://127.0.0.1:{port}';try{{localStorage.setItem('fpl-tour-done','\"off\"');localStorage.setItem('fpl-nuvem-ok','[\"{m}\"]')}}catch(e){{}}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        A = await (await b.new_context()).new_page(); B = await (await b.new_context()).new_page()
        errs=[]
        for pg, m in ((A, 'bruno'), (B, 'marco')): await pg.add_init_script(INIT(m)); pg.on('pageerror', lambda e: errs.append(str(e)))
        await A.goto(URL); await A.wait_for_timeout(1500); 
        await A.evaluate("showView('competicao','duelo')"); await A.wait_for_timeout(600)
        await A.click('.pg-form [data-pg="win"][data-v="bruno"]'); await A.wait_for_timeout(200)
        for k,v in (('cap','411'),('top','411')): await A.select_option(f'.pg-form [data-pg="{k}"]', v); await A.wait_for_timeout(200)
        await A.fill('.pg-form [data-pg="pts"]','55'); await A.press('.pg-form [data-pg="pts"]','Tab'); await A.wait_for_timeout(2000)
        print('A cloud txt:', (await A.inner_text('.pg-cloud'))[:120])
        print('DB palpites:', json.dumps(getp('ligas/fpl/m/bruno/fpl-palpites'))[:200])
        await B.goto(URL); await B.wait_for_timeout(2500)
        await B.goto(URL); await B.wait_for_timeout(1500)
        await B.wait_for_timeout(1500)
        await escolhe(B, 'marco'); await B.wait_for_timeout(300)
        await B.evaluate("showView('competicao','duelo')"); await B.wait_for_timeout(600)
        print('B vê:', (await B.inner_text('#pg-card .card-sub'))[:160])
        print('B localStorage:', await B.evaluate("localStorage.getItem('fpl-palpites')"))
        ok = 'já fez os dele' in (await B.inner_text('#pg-card .card-sub')) and not errs
        print('errs', errs); print('ERRORS 0' if ok else 'ERRORS 1')
        await b.close()
asyncio.run(main())

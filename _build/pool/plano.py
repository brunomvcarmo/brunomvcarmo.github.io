"""Planeador de trocas e chips (V93): abre a própria app sem janela, corre o motor dela (`pl93Search`, em index.html) para o
Bruno e para o Marco e escreve o resultado em _build/research/plano.json e na `const PLANO` do index.html.
É o último passo do `atualizar.py gerar` (o gen25.py volta a escrever a PLANO e a NOTAS_J, para não se perderem).
As frases de opinião da jornada estão em _build/research/notas_jornada.json (só valem se o «gw» for o da próxima jornada).
Uso (a partir da raiz):  python3 _build/pool/plano.py            (Windows: py -X utf8 …)
                         python3 _build/pool/plano.py notas      (só troca a NOTAS_J no index.html)"""
import json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H = ROOT / 'index.html'
PLANO = ROOT / '_build' / 'research' / 'plano.json'
NOTAS = ROOT / '_build' / 'research' / 'notas_jornada.json'
CAMPOS = {'quando', 'troca', 'chip', 'capitao', 'onze', 'passado', 'vigiar', 'alt'}


def _ler(p, d):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else d


def linha_plano():
    return 'const PLANO = ' + json.dumps(_ler(PLANO, {}), ensure_ascii=False, separators=(',', ':')) + ';'


def linha_notas():
    N = _ler(NOTAS, {'gw': None})
    for m in ('bruno', 'marco'):
        assert set(N.get(m, {})) <= CAMPOS, f'notas_jornada.json: campo desconhecido em {m}: {set(N[m]) - CAMPOS}'
    for r in N.get('risco', []):
        assert r.get('name') and r.get('profile') and r.get('note'), f'notas_jornada.json: risco incompleto ({r})'
    return 'const NOTAS_J = ' + json.dumps(N, ensure_ascii=False, separators=(',', ':')) + ';'


def escrever(s):
    """Põe as duas constantes no bloco de dados (antes da GW_META), trocando as que lá estiverem."""
    for nome, ln in (('PLANO', linha_plano()), ('NOTAS_J', linha_notas())):
        m = re.search(r'^const ' + nome + r' = .*;\n', s, re.M)
        if m: s = s[:m.start()] + ln + '\n' + s[m.end():]
        else:
            i = s.index('const GW_META = '); s = s[:i] + ln + '\n' + s[i:]
    return s


JS = """async prefer => { const m = curMgr(), g = GW_META.next, old = {};
  Object.entries((prefer || {})[m] || {}).forEach(([k, c]) => { if (+k >= g) old[k] = c; });
  if (!Object.keys(old).length) Object.entries(chipPlanFor(m)).forEach(([k, c]) => { if (+k >= g && c.chip && !c.used) old[k] = c.chip; });
  return pl93Search(m, {prefer: old, restarts: 120, beam: 30}); }"""


def main():
    if 'notas' in sys.argv[1:]:
        H.write_text(escrever(H.read_text(encoding='utf-8')), encoding='utf-8', newline='\n'); print('NOTAS_J escrita no index.html'); return
    prefer = {m: P.get('o', {}) for m, P in _ler(PLANO, {}).items()}
    t0 = time.time()

    def um(m):   # cada gestor no seu browser, ao mesmo tempo
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 900})
            pg.add_init_script("try{localStorage.setItem('fpl-tour-done', JSON.stringify('off')); localStorage.setItem('fpl-mgr', '%s');}catch(e){}" % m)
            pg.goto(H.resolve().as_uri()); pg.wait_for_timeout(1500)
            r = pg.evaluate(JS, prefer); b.close(); return r
    with ThreadPoolExecutor(2) as ex: out = dict(zip(('bruno', 'marco'), ex.map(um, ('bruno', 'marco'))))
    for m, P in out.items():
        assert P and P['o'] is not None and len(P['by']) == 5, f'plano: sem resultado para {m}'
    PLANO.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    H.write_text(escrever(H.read_text(encoding='utf-8')), encoding='utf-8', newline='\n')
    for m, P in out.items():
        r = P['ft'][P['rec']]
        print(f"plano {m} J{P['gw']}: chips {P['o'] or 'nenhuma'} · {r['n']} troca(s) nesta jornada {r['first']} · ≈{P['gain']:+.1f} nas 5 jornadas · {len(P['alts'])} ordens"
              + ''.join(f"\n    {a['o']}: {a['tot']:.1f}" for a in P['alts'][:4]))
    print(f'({time.time() - t0:.0f} s)')


if __name__ == '__main__':
    main()

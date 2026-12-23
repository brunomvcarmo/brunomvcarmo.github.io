"""Posse nos 300 melhores treinadores do mundo (V95): lê a classificação geral da FPL (liga 314), os plantéis dos 300 primeiros
na jornada atual e na anterior e escreve history/top300.json só com as contagens por jogador (nenhum nome nem equipa).

  {generated, event, prev, n, nPrev, pts: [1.º, 300.º], chips: {chip: nº}, el: {id: [têm, titular, capitão, tinham na jornada anterior]}}

capitão = braçadeira posta antes do deadline (Triple Captain incluído). O fpl_fetch.py chama-o no fim; para o correr sozinho:
  python3 scripts/fpl_top.py [--ja]     (sem --ja não repete se já houver a mesma jornada com menos de 12 h)"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
N, GERAL, OUT = 300, 314, os.path.join(os.environ.get('FPL_HIST', 'history'), 'top300.json')


def main(ja=False):
    from fpl_fetch import get
    stamp = int(time.time()); now = datetime.now(timezone.utc)
    ev = next((e['id'] for e in get(f'bootstrap-static/?t={stamp}')['events'] if e.get('is_current')), None)
    if not ev: print('top 300: ainda não há jornada'); return
    try:
        old = json.load(open(OUT, encoding='utf-8'))
        h = (now - datetime.strptime(old['generated'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)).total_seconds() / 3600
        if not ja and old['event'] == ev and h < 12: print(f'top 300: já há a J{ev} de há {h:.0f} h'); return
    except (OSError, ValueError, KeyError): pass
    top, p = [], 1
    while len(top) < N:
        s = get(f'leagues-classic/{GERAL}/standings/?page_standings={p}&phase=1&t={stamp}')['standings']
        top += s['results']; p += 1
        if not s['has_next']: break
        time.sleep(0.2)
    top = top[:N]
    if len({r['entry'] for r in top}) != N or [r['rank'] for r in top] != sorted(r['rank'] for r in top):
        raise RuntimeError('classificação mundial incompleta ou fora de ordem')

    def picks(a):
        time.sleep(0.05)
        try: return get(f'entry/{a[0]}/event/{a[1]}/picks/?t={stamp}')
        except RuntimeError: return None
    with ThreadPoolExecutor(5) as ex:
        cur = [x for x in ex.map(picks, [(r['entry'], ev) for r in top]) if x and x.get('picks')]
        prev = [x for x in ex.map(picks, [(r['entry'], ev - 1) for r in top]) if x and x.get('picks')] if ev > 1 else []
    if len(cur) < N * .95: raise RuntimeError(f'só vieram {len(cur)} de {N} plantéis')   # fica o ficheiro anterior
    el, chips = {}, {}
    for x in cur:
        if x.get('active_chip'): chips[x['active_chip']] = chips.get(x['active_chip'], 0) + 1
        for q in x['picks']:
            e = el.setdefault(q['element'], [0, 0, 0, 0]); e[0] += 1; e[1] += q['position'] <= 11; e[2] += bool(q['is_captain'])
    for x in prev:
        for q in x['picks']: el.setdefault(q['element'], [0, 0, 0, 0])[3] += 1
    assert sum(e[0] for e in el.values()) == 15 * len(cur) and sum(e[1] for e in el.values()) == 11 * len(cur) and sum(e[2] for e in el.values()) == len(cur)
    out = {'generated': now.strftime('%Y-%m-%dT%H:%M:%SZ'), 'event': ev, 'prev': ev - 1 if len(prev) >= N * .95 else None, 'n': len(cur), 'nPrev': len(prev),
           'pts': [top[0]['total'], top[-1]['total']], 'chips': chips, 'el': {str(k): el[k] for k in sorted(el)}}
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f: json.dump(out, f, separators=(',', ':'))
    print(f'top 300: J{ev}, {len(cur)} plantéis, {len(el)} jogadores, {out["pts"][0]}-{out["pts"][1]} pts, chips {chips}')


if __name__ == '__main__': main('--ja' in sys.argv)

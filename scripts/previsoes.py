#!/usr/bin/env python3
"""App de previsões de resultados (pasta previsoes/).

Vai buscar à ESPN os jogos e resultados das 6 grandes ligas + Liga dos Campeões
(e da Liga Europa e Conferência, só para o modelo comparar ligas), ajusta um
modelo de Poisson (Dixon-Coles, com os jogos recentes a pesar mais) e escreve:

  previsoes/dados.json    previsões dos próximos jogos, classificações simuladas, força das equipas
  previsoes/registo.json  a previsão de cada jogo feita ANTES de ele começar (para medir o acerto)

Só biblioteca padrão. Uso:
  python3 scripts/previsoes.py                 # normal (o que a GitHub Action corre)
  python3 scripts/previsoes.py --cache DIR     # guarda/relê as respostas da ESPN em DIR (testes)
  python3 scripts/previsoes.py --teste-historico   # refaz o teste com a época até agora (jogos já jogados)
"""
import json
import math
import os
import random
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, 'previsoes')
URL = 'https://site.api.espn.com/apis/site/v2/sports/soccer/{c}/scoreboard?dates={y}&limit=1000'

# mostra: aparece na app · tipo: liga (classificação) ou europa
COMPS = {
    'por.1': {'nome': 'Liga Portugal', 'curto': 'Liga PT', 'pais': 'pt', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 2', 2), ('Top 3', 3)], 'desce': 2, 'playoff': 16},
    'eng.1': {'nome': 'Premier League', 'curto': 'Premier', 'pais': 'gb-eng', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 4', 4), ('Top 5', 5)], 'desce': 3},
    'esp.1': {'nome': 'La Liga', 'curto': 'La Liga', 'pais': 'es', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 4', 4), ('Top 6', 6)], 'desce': 3},
    'ita.1': {'nome': 'Serie A', 'curto': 'Serie A', 'pais': 'it', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 4', 4), ('Top 6', 6)], 'desce': 3},
    'ger.1': {'nome': 'Bundesliga', 'curto': 'Bundesliga', 'pais': 'de', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 4', 4), ('Top 6', 6)], 'desce': 2, 'playoff': 16},
    'fra.1': {'nome': 'Ligue 1', 'curto': 'Ligue 1', 'pais': 'fr', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 3', 3), ('Top 4', 4)], 'desce': 2, 'playoff': 16},
    'uefa.champions': {'nome': 'Liga dos Campeões', 'curto': 'Champions', 'pais': 'eu', 'mostra': True,
                       'europa': True, 'zonas': [('Top 8', 8), ('Top 24', 24)]},
    'uefa.europa': {'nome': 'Liga Europa', 'curto': 'L. Europa', 'pais': 'eu', 'mostra': True,
                    'europa': True, 'zonas': [('Top 8', 8), ('Top 24', 24)]},
    'uefa.europa.conf': {'nome': 'Liga Conferência', 'curto': 'Conferência', 'pais': 'eu', 'mostra': True,
                         'europa': True, 'zonas': [('Top 8', 8), ('Top 24', 24)]},
    # V9 (pedido do Bruno: mais ligas; a Liga Portugal 2 não existe na ESPN). z1 = o 1.º objetivo da «corrida» (campeão, por defeito; sobe; 1.º da fase regular)
    'eng.2': {'nome': 'Championship', 'curto': 'Championship', 'pais': 'gb-eng', 'mostra': True, 'z1': 'sobe',
              'zonas': [('Sobe', 2), ('Top 6', 6)], 'desce': 3},
    'ned.1': {'nome': 'Eredivisie', 'curto': 'Eredivisie', 'pais': 'nl', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 2', 2), ('Top 3', 3)], 'desce': 2, 'playoff': 16},
    'tur.1': {'nome': 'Süper Lig', 'curto': 'Turquia', 'pais': 'tr', 'mostra': True,
              'zonas': [('Campeão', 1), ('Top 2', 2), ('Top 4', 4)], 'desce': 3},
    'bel.1': {'nome': 'Liga belga', 'curto': 'Bélgica', 'pais': 'be', 'mostra': True, 'z1': 'primeiro',
              'zonas': [('1.º', 1), ('Top 6', 6)],
              'nota': 'Conta só a fase regular: depois os 6 primeiros jogam um play-off com metade dos pontos, que decide o campeão.'},
    'sco.1': {'nome': 'Liga escocesa', 'curto': 'Escócia', 'pais': 'gb-sct', 'mostra': True, 'z1': 'primeiro',
              'zonas': [('1.º', 1), ('Top 6', 6)], 'desce': 1, 'playoff': 11,
              'nota': 'Conta só os jogos já marcados: depois a liga divide-se em dois grupos de 6 (mais 5 jogos), que ainda podem mudar a classificação.'},
}
LIGAS = [c for c in COMPS if not COMPS[c].get('europa')]
LOGOS = {}           # logotipo de cada competição (da ESPN)

# Parâmetros do modelo (afinados com o teste de set. 2025 a dez. 2026, 3016 jogos:
# log-loss 0,979, RPS 0,200, vencedor certo 53%)
XI = 0.0015          # peso de um jogo = exp(-XI * dias); meia-vida ≈ 460 dias
JANELA = 800         # dias de histórico usados
XI_MU = 0.0015       # o mesmo para os golos médios e a vantagem de casa (testado 0,004-0,015: pior, dez. 2026)
K_EQUIPA = 3.0       # quanto cada equipa é puxada para a média da sua liga
K_LIGA = 0.5         # quanto a média de cada liga é puxada para zero
NOVA = -0.15         # equipas que não estavam na liga na época anterior (promovidas) começam abaixo da média
MAXG = 10            # golos máximos na grelha de resultados
DIAS_CAL = 42        # calendário (página de cada equipa): jogos das próximas 6 semanas
SIMS_EVOL = 1000     # simulações por semana na «corrida» refeita para trás
DIAS_PROX = 9        # previsões dos jogos dos próximos N dias (a Champions: até à próxima jornada)
SIMS = 3000          # simulações das classificações
SIGMA_SIM = 0.10     # incerteza na força de cada equipa nas simulações
LIMIAR_PALPITE = 0.5  # palpite «Ganha X» só com 50% ou mais; abaixo, «X ou empate» (teste ago. 2025–dez. 2026, 3178 jogos:
                      # 68% de palpites certos; o 1X2 simples acerta 53% e dar mais empates só piora: 52-50%)


def agora():
    return datetime.now(timezone.utc)


def pdata(s):
    s = s.replace('Z', '+00:00')
    if len(s) == 22:  # 2026-12-13T20:30+00:00
        s = s[:16] + ':00' + s[16:]
    return datetime.fromisoformat(s)


# ---------------------------------------------------------------- dados
def buscar(comp, ano, cache=None):
    if cache:
        f = os.path.join(cache, f'{comp}-{ano}.json')
        if os.path.exists(f) and (ano < agora().year - 1 or time.time() - os.path.getmtime(f) < 6 * 3600):
            with open(f, encoding='utf-8') as fh:
                return json.load(fh)
    url = URL.format(c=comp, y=ano)
    for tentativa in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'previsoes-app/1.0', 'Accept-Encoding': 'identity'})
            with urllib.request.urlopen(req, timeout=40) as r:
                d = json.loads(r.read().decode('utf-8'))
            break
        except Exception as e:  # noqa: BLE001
            if tentativa == 3:
                raise
            print(f'  falhou {comp} {ano} ({e}); nova tentativa', file=sys.stderr)
            time.sleep(3 * (tentativa + 1))
    if cache:
        os.makedirs(cache, exist_ok=True)
        with open(os.path.join(cache, f'{comp}-{ano}.json'), 'w', encoding='utf-8') as fh:
            json.dump(d, fh)
    return d


URL_CLASS = 'https://site.api.espn.com/apis/v2/sports/soccer/{c}/standings'
# zonas da classificação (Champions, Liga Europa, descida…): a ESPN marca-as em cada lugar («note»); aqui em português,
# com um tipo que dá a cor na app. A ordem conta: a primeira que aparecer na descrição ganha.
ZONA_PT = [
    ('round of 16', 'ucl', 'Oitavos de final'),
    ('playoffs - seeded', 'uclq', 'Play-off (cabeça de série)'),
    ('playoffs - unseeded', 'po2', 'Play-off'),
    ('eliminated', 'desce', 'Eliminado'),
    ('champions league qualifying', 'uclq', 'Pré-eliminatória da Champions'),
    ('champions league', 'ucl', 'Liga dos Campeões'),
    ('europa league qualifying', 'uelq', 'Pré-eliminatória da Liga Europa'),
    ('europa league', 'uel', 'Liga Europa'),
    ('conference league qualifying', 'ueclq', 'Pré-eliminatória da Conferência'),
    ('conference league', 'uecl', 'Liga Conferência'),
    ('relegation playoff', 'po', 'Play-off de descida'),
    ('relegat', 'desce', 'Descida'),
]


def zonas_classificacao(comp, cache=None):
    """Zonas de cada lugar da classificação, da ESPN: [[de, até, tipo, nome], …] (lugares seguidos com a mesma zona juntos).
    None se a ESPN falhar (a app usa então as zonas de antes)."""
    f = os.path.join(cache, f'{comp}-class.json') if cache else None
    try:
        if f and os.path.exists(f) and time.time() - os.path.getmtime(f) < 6 * 3600:
            with open(f, encoding='utf-8') as fh:
                d = json.load(fh)
        else:
            req = urllib.request.Request(URL_CLASS.format(c=comp), headers={'User-Agent': 'previsoes-app/1.0', 'Accept-Encoding': 'identity'})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode('utf-8'))
            if f:
                os.makedirs(cache, exist_ok=True)
                with open(f, 'w', encoding='utf-8') as fh:
                    json.dump(d, fh)
    except Exception as e:  # noqa: BLE001
        print(f'  zonas {comp}: falhou ({e})', file=sys.stderr)
        return None
    lugares, total = {}, 0
    for g in d.get('children') or [d]:
        for e in (g.get('standings') or {}).get('entries') or []:
            total += 1
            n = e.get('note') or {}
            desc, rank = str(n.get('description') or '').lower(), n.get('rank')
            if not desc or not rank:
                continue
            for chave, tipo, nome in ZONA_PT:
                if chave in desc:
                    lugares[int(rank)] = (tipo, nome)
                    break
    # só as zonas seguidas a partir do 1.º e do último lugar (uma marca solta a meio, como uma vaga europeia de quem
    # ganhou a taça, é de uma equipa e não do lugar)
    ok = set()
    r = 1
    while r in lugares:
        ok.add(r); r += 1
    r = total
    while r in lugares:
        ok.add(r); r -= 1
    lugares = {r: v for r, v in lugares.items() if r in ok}
    out = []
    for r in sorted(lugares):
        tipo, nome = lugares[r]
        if out and out[-1][1] == r - 1 and out[-1][2] == tipo and out[-1][3] == nome:
            out[-1][1] = r
        else:
            out.append([r, r, tipo, nome])
    return out or None


def estado(st):
    t = st.get('type', {})
    nome = t.get('name', '')
    if t.get('completed'):
        if 'PEN' in nome:
            return 'PEN'
        if 'AET' in nome:
            return 'AET'
        return 'FT'
    if t.get('state') == 'in':
        return 'LIVE'
    if any(x in nome for x in ('POSTPONED', 'CANCELED', 'CANCELLED', 'ABANDONED', 'SUSPENDED', 'DELAYED')):
        return 'ADIADO'
    return 'MARCADO'


# ---------------------------------------------------------------- odds e apostas
# A ESPN mostra as odds da DraftKings (só dos jogos dos próximos dias). A Betclic não tem odds públicas para ler.
# Teste (ago. 2025–dez. 2026, 2298 jogos com odds de antes do jogo, tiradas da página de cada jogo na ESPN):
# as odds preveem melhor do que o modelo (log-loss 0,964 contra 0,981; margem da casa ≈ 6%) e seguir as apostas
# com «boa relação» (probabilidade do modelo × odd > 1) perdeu dinheiro em todas as categorias.
APOSTAS_TESTE = {'jogos': 2298, 'de': '2025-08', 'ate': '2026-12',
                 'segura': [675, 0.61, -0.018], 'media': [1319, 0.47, -0.011], 'arriscada': [1120, 0.19, -0.156],
                 'favorito': -0.043,   # [apostas, % ganhas, lucro por euro]; «favorito» = apostar sempre no favorito das odds
                 # múltiplas (V6): as 14564 apostas possíveis desses jogos (1X2, golos, handicap; odd 1,01-10).
                 # «curva»: hipótese real de uma aposta com odd o = 1/(1+exp(-(a + b·logit(1/o)))) (regressão logística);
                 # «faixas»: [de, até, apostas, euros devolvidos por euro] — as odds baixas perdem menos por jogo,
                 # mas cada jogo a mais de uma múltipla junta a sua margem (por isso mais jogos = menos hipóteses).
                 'curva': [-0.1271, 0.9834],
                 'faixas': [[1.01, 1.35, 295, 0.993], [1.35, 2, 6013, 0.933], [2, 4, 6497, 0.944], [4, 10, 1759, 0.885]],
                 # por tipo de aposta (com a dupla hipótese, odd estimada 1/(1/a+1/b)): acertou de facto ÷ a % da casa sem margem.
                 # O favorito ganha (54,0% contra 53,0% da casa; a app dava 51,5%) e o «favorito ou empate» (77,6% · 76,7% · app 74,1%)
                 # acertam um pouco mais do que a casa diz; o azarão menos (22,8% · 23,7% · app 26,3%). Quando o favorito não ganha
                 # empata 53% das vezes (57-75% com favoritos de 55% ou mais). A app usa metade destas correções.
                 'familias': {'favorito ganha': 1.017, 'favorito ou empate': 1.012, 'mais golos': 1.011, 'empate': 1.002,
                              'não há empate': 1.0, 'handicap': 1.0, 'menos golos': 0.989, 'azarão ou empate': 0.981,
                              'azarão ganha': 0.963}}
ESCALOES = [('segura', 0.60, 1.01), ('media', 0.38, 0.60), ('arriscada', 0.0, 0.38)]  # pela nossa probabilidade
ODD_MAX = 10.0       # odds maiores não entram (a «arriscada» fica nas que ainda são razoáveis)
DISCORDA_MAX = 0.10  # se a app dá mais 10 pontos do que a casa, não aposta: é quase sempre algo que a casa sabe
                     # (lesões, castigos) ou uma odd mal registada


def odd_dec(x):
    """Odd americana (+150, -200) → decimal (2,50 · 1,50)."""
    try:
        x = float(str(x).replace('+', ''))
    except (TypeError, ValueError):
        return None
    if x == 0:
        return None
    return round(1 + x / 100, 3) if x > 0 else round(1 + 100 / abs(x), 3)


def ler_odds(od):
    """As odds de um jogo (o bloco «odds» da ESPN) → {h, d, a, tl, to, tu, sl, sh, sa, casa} (decimais)."""
    if not isinstance(od, dict):
        return None
    def pega(d, *ks):  # noqa: E306
        for k in ks:
            if not isinstance(d, dict):
                return None
            d = d.get(k)
        return d
    def ult(bloco, lado, campo='odds'):  # noqa: E306
        return pega(bloco, lado, 'close', campo) or pega(bloco, lado, 'open', campo)
    ml = od.get('moneyline') or {}
    o = {'h': odd_dec(ult(ml, 'home')) or odd_dec(pega(od, 'homeTeamOdds', 'moneyLine')),
         'd': odd_dec(ult(ml, 'draw')) or odd_dec(pega(od, 'drawOdds', 'moneyLine')),
         'a': odd_dec(ult(ml, 'away')) or odd_dec(pega(od, 'awayTeamOdds', 'moneyLine'))}
    if not (o['h'] and o['d'] and o['a']):
        return None
    tt = od.get('total') or {}
    ln = str(ult(tt, 'over', 'line') or '')
    try:
        tl = float(ln[1:])
        to, tu = odd_dec(ult(tt, 'over')), odd_dec(ult(tt, 'under'))
        if to and tu and (tl * 2) % 2 == 1:   # só linhas x,5 (sem empate de aposta)
            o.update(tl=tl, to=to, tu=tu)
    except ValueError:
        pass
    sp = od.get('pointSpread') or {}
    try:
        sl = float(ult(sp, 'home', 'line'))
        sh, sa = odd_dec(ult(sp, 'home')), odd_dec(ult(sp, 'away'))
        if sh and sa and (abs(sl) * 2) % 2 == 1:
            o.update(sl=sl, sh=sh, sa=sa)
    except (TypeError, ValueError):
        pass
    o['casa'] = pega(od, 'provider', 'displayName') or pega(od, 'provider', 'name') or 'casa de apostas'
    return o


def aposta_ganha(cod, gc, gf):
    """Ganhou? Códigos: 1 · X · 2 · 1X / X2 / 12 (dupla hipótese) · O2.5 / U2.5 (mais/menos golos) · H-1.5 / A+0.5 (handicap)."""
    if cod in ('1X', 'X2', '12'):
        return any(aposta_ganha(c, gc, gf) for c in cod)
    if cod == '1':
        return gc > gf
    if cod == 'X':
        return gc == gf
    if cod == '2':
        return gf > gc
    lin = float(cod[1:])
    if cod[0] == 'O':
        return gc + gf > lin
    if cod[0] == 'U':
        return gc + gf < lin
    if cod[0] == 'H':
        return gc + lin > gf
    return gf + lin > gc   # 'A'


def mercados_odds(g, p, o):
    """[(código, odd, a nossa prob., prob. da casa sem margem)] para cada aposta com odds."""
    def par(a, b):  # noqa: E306
        s2 = 1 / a + 1 / b
        return (1 / a) / s2, (1 / b) / s2
    inv = [1 / o['h'], 1 / o['d'], 1 / o['a']]
    s = sum(inv)
    out = [('1', o['h'], p[0], inv[0] / s), ('X', o['d'], p[1], inv[1] / s), ('2', o['a'], p[2], inv[2] / s)]
    n = len(g)
    if o.get('tl'):
        L = o['tl']
        pm = sum(g[i][j] for i in range(n) for j in range(n) if i + j > L)
        qo, qu = par(o['to'], o['tu'])
        out += [('O%g' % L, o['to'], pm, qo), ('U%g' % L, o['tu'], 1 - pm, qu)]
    if o.get('sl') is not None:
        L = o['sl']
        pm = sum(g[i][j] for i in range(n) for j in range(n) if i + L > j)
        qh, qa = par(o['sh'], o['sa'])
        out += [('H%+g' % L, o['sh'], pm, qh), ('A%+g' % -L, o['sa'], 1 - pm, qa)]
    return out


def escolher_apostas(g, p, o):
    """Uma aposta por escalão (segura ≥60% · média 38-60% · arriscada <38%, pela nossa probabilidade): a de melhor
    relação odd/probabilidade. «v» = boa relação (prob. × odd > 1). None no escalão sem nenhuma aposta possível."""
    if not o:
        return None
    ms = [m for m in mercados_odds(g, p, o) if m[1] <= ODD_MAX and m[2] - m[3] <= DISCORDA_MAX]
    out = []
    for nome, lo, hi in ESCALOES:
        c = [m for m in ms if lo <= m[2] < hi]
        if not c:
            out.append(None)
            continue
        m = max(c, key=lambda m: m[2] * m[1])
        out.append({'m': m[0], 'o': round(m[1], 2), 'p': round(m[2], 4), 'q': round(m[3], 4), 'v': int(m[2] * m[1] > 1)})
    return out


def ler_tudo(cache=None):
    ano = agora().year
    anos = [ano - 2, ano - 1, ano, ano + 1]
    jogos, equipas = {}, {}
    for comp in COMPS:
        for y in anos:
            try:
                d = buscar(comp, y, cache)
            except Exception as e:  # noqa: BLE001
                print(f'AVISO: sem dados de {comp} {y}: {e}', file=sys.stderr)
                continue
            for lg in d.get('leagues') or []:
                for lo in lg.get('logos') or []:
                    if lo.get('href') and 'dark' not in (lo.get('rel') or []):
                        LOGOS.setdefault(comp, lo['href'])
            for e in d.get('events') or []:
                c = (e.get('competitions') or [{}])[0]
                cs = c.get('competitors') or []
                if len(cs) != 2:
                    continue
                casa = next((x for x in cs if x.get('homeAway') == 'home'), cs[0])
                fora = next((x for x in cs if x.get('homeAway') == 'away'), cs[1])
                for t in (casa, fora):
                    tm = t.get('team', {})
                    tid = str(tm.get('id'))
                    equipas[tid] = {
                        'n': (tm.get('displayName') or tm.get('name') or tid).strip(),
                        'c': (tm.get('shortDisplayName') or tm.get('displayName') or tid).strip(),
                        'a': tm.get('abbreviation') or '',
                        'cor': tm.get('color') or '',
                    }
                st = estado(e.get('status', {}))
                m = {
                    'id': str(e['id']), 'comp': comp, 'data': e['date'],
                    'casa': str(casa['team']['id']), 'fora': str(fora['team']['id']),
                    'st': st, 'epoca': (e.get('season') or {}).get('year'),
                    'fase': (e.get('season') or {}).get('slug', ''),
                    'neutro': bool(c.get('neutralSite')),
                }
                if st in ('FT', 'AET', 'PEN', 'LIVE'):
                    try:
                        m['gc'], m['gf'] = int(casa.get('score')), int(fora.get('score'))
                    except (TypeError, ValueError):
                        if st != 'LIVE':
                            continue
                if st == 'LIVE':
                    m['min'] = (e.get('status') or {}).get('displayClock', '')
                od = ler_odds((c.get('odds') or [None])[0])
                if od:
                    m['odds'] = od
                jogos[m['id']] = m
    return sorted(jogos.values(), key=lambda m: m['data']), equipas


def epoca_atual(jogos, comp):
    eps = [m['epoca'] for m in jogos if m['comp'] == comp and m['epoca'] is not None]
    if not eps:
        return None
    hoje = agora()
    # a época dos jogos mais perto de hoje
    perto = min((m for m in jogos if m['comp'] == comp and m['epoca'] is not None),
                key=lambda m: abs((pdata(m['data']) - hoje).total_seconds()))
    return perto['epoca']


# ---------------------------------------------------------------- modelo
def liga_de_equipas(jogos, ate):
    """Liga nacional de cada equipa (a última em que jogou antes de `ate`) e se é nova nessa liga."""
    ult = {}
    epocas_liga = {}
    for m in jogos:
        if m['comp'] in LIGAS and pdata(m['data']) <= ate + timedelta(days=60):
            for t in (m['casa'], m['fora']):
                ult[t] = m['comp']
                epocas_liga.setdefault((t, m['comp']), set()).add(m['epoca'])
    nova = {}
    for t, comp in ult.items():
        eps = sorted(epocas_liga.get((t, comp), set()) - {None})
        atual = eps[-1] if eps else None
        nova[t] = atual is not None and (atual - 1) not in eps
    return ult, nova


def ajustar(jogos, ate, xi=XI, k_eq=K_EQUIPA, k_liga=K_LIGA, nova_pen=NOVA, iters=120, xi_mu=None):
    """Ajusta o modelo com os jogos terminados antes de `ate`."""
    dados = []
    for m in jogos:
        if m['st'] not in ('FT', 'AET', 'PEN'):
            continue
        d = pdata(m['data'])
        if d >= ate:
            continue
        idade = (ate - d).total_seconds() / 86400
        if idade > JANELA:
            continue
        w = math.exp(-xi * idade)
        wm = math.exp(-(XI_MU if xi_mu is None else xi_mu) * idade)
        dados.append((m['casa'], m['fora'], m['comp'], m['gc'], m['gf'], w, 0 if m['neutro'] else 1, wm))
    liga, nova = liga_de_equipas(jogos, ate)
    equipas = sorted({x[0] for x in dados} | {x[1] for x in dados})
    grupo = {t: liga.get(t, 'outros') for t in equipas}
    ga = {g: 0.0 for g in set(grupo.values())}
    gd = {g: 0.0 for g in set(grupo.values())}
    delta = {t: (nova_pen if nova.get(t) else 0.0) for t in equipas}
    att = {t: 0.0 for t in equipas}
    dfn = {t: 0.0 for t in equipas}
    comps = sorted({x[2] for x in dados})
    mu = {c: math.log(1.25) for c in comps}
    home = {c: 0.25 for c in comps}

    for it in range(iters):
        # ataque
        g1 = {t: 0.0 for t in equipas}
        h1 = {t: 0.0 for t in equipas}
        for (c, f, comp, gc, gf, w, hm, wm) in dados:
            lc = math.exp(mu[comp] + hm * home[comp] + att[c] - dfn[f])
            lf = math.exp(mu[comp] + att[f] - dfn[c])
            g1[c] += w * (gc - lc); h1[c] += w * lc
            g1[f] += w * (gf - lf); h1[f] += w * lf
        maxpasso = 0.0
        for t in equipas:
            prior = ga[grupo[t]] + delta[t]
            g = g1[t] - 2 * k_eq * (att[t] - prior)
            h = h1[t] + 2 * k_eq
            p = max(-0.5, min(0.5, g / h))
            att[t] += p
            maxpasso = max(maxpasso, abs(p))
        # defesa
        g1 = {t: 0.0 for t in equipas}
        h1 = {t: 0.0 for t in equipas}
        for (c, f, comp, gc, gf, w, hm, wm) in dados:
            lc = math.exp(mu[comp] + hm * home[comp] + att[c] - dfn[f])
            lf = math.exp(mu[comp] + att[f] - dfn[c])
            # d/d dfn[f] de (gc*log lc - lc) = -(gc - lc)
            g1[f] += -w * (gc - lc); h1[f] += w * lc
            g1[c] += -w * (gf - lf); h1[c] += w * lf
        for t in equipas:
            prior = gd[grupo[t]] + delta[t]
            g = g1[t] - 2 * k_eq * (dfn[t] - prior)
            h = h1[t] + 2 * k_eq
            p = max(-0.5, min(0.5, g / h))
            dfn[t] += p
            maxpasso = max(maxpasso, abs(p))
        # médias das ligas (forma fechada)
        for g in ga:
            mem = [t for t in equipas if grupo[t] == g]
            ga[g] = k_eq * sum(att[t] - delta[t] for t in mem) / (k_eq * len(mem) + k_liga)
            gd[g] = k_eq * sum(dfn[t] - delta[t] for t in mem) / (k_eq * len(mem) + k_liga)
        # golos médios e vantagem de jogar em casa de cada competição
        for comp in comps:
            sg = sl = sgh = slh = 0.0
            for (c, f, cp, gc, gf, w, hm, wm) in dados:
                if cp != comp:
                    continue
                # golos médios e vantagem de casa com peso que esquece mais depressa (XI_MU): há épocas com mais golos
                lc = math.exp(mu[comp] + hm * home[comp] + att[c] - dfn[f])
                lf = math.exp(mu[comp] + att[f] - dfn[c])
                sg += wm * (gc + gf); sl += wm * (lc + lf)
                if hm:
                    sgh += wm * gc; slh += wm * lc
            if sl > 0:
                mu[comp] += math.log(sg / sl) * 0.9
            if slh > 0:
                home[comp] += math.log(sgh / slh) * 0.9 if sgh > 0 else 0
        if maxpasso < 1e-5 and it > 10:
            break

    # rho de Dixon-Coles (mais/menos empates com poucos golos)
    melhor = (None, 0.0)
    for rho in [x / 100 for x in range(-20, 6)]:
        ll = 0.0
        for (c, f, comp, gc, gf, w, hm, wm) in dados:
            if gc > 1 or gf > 1:
                continue
            lc = math.exp(mu[comp] + hm * home[comp] + att[c] - dfn[f])
            lf = math.exp(mu[comp] + att[f] - dfn[c])
            tau = tau_dc(gc, gf, lc, lf, rho)
            if tau <= 0:
                ll = -1e18
                break
            ll += w * math.log(tau)
        # o termo de normalização é 1 (a correção soma zero), por isso basta o log(tau)
        if melhor[0] is None or ll > melhor[0]:
            melhor = (ll, rho)
    return {'att': att, 'def': dfn, 'mu': mu, 'home': home, 'rho': melhor[1],
            'grupo': grupo, 'ga': ga, 'gd': gd, 'delta': delta, 'n': len(dados)}


def tau_dc(x, y, l1, l2, rho):
    if x == 0 and y == 0:
        return 1 - l1 * l2 * rho
    if x == 0 and y == 1:
        return 1 + l1 * rho
    if x == 1 and y == 0:
        return 1 + l2 * rho
    if x == 1 and y == 1:
        return 1 - rho
    return 1.0


def forca(mod, t, campo):
    """(ataque, defesa) de uma equipa; desconhecida = média do grupo `outros` (ou fraca)."""
    if t in mod['att']:
        return mod['att'][t], mod['def'][t]
    g = mod['ga'].get('outros', -0.3)
    return g - 0.1, mod['gd'].get('outros', -0.3) - 0.1


def lambdas(mod, m):
    comp = m['comp'] if m['comp'] in mod['mu'] else 'uefa.champions'
    mu = mod['mu'].get(comp, math.log(1.3))
    hm = 0 if m.get('neutro') else mod['home'].get(comp, 0.25)
    ac, dc = forca(mod, m['casa'], 'casa')
    af, df = forca(mod, m['fora'], 'fora')
    return math.exp(mu + hm + ac - df), math.exp(mu + af - dc)


def pois(l, k):
    return math.exp(-l) * l ** k / math.factorial(k)


def grelha(lc, lf, rho):
    pc = [pois(lc, k) for k in range(MAXG + 1)]
    pf = [pois(lf, k) for k in range(MAXG + 1)]
    g = [[pc[i] * pf[j] * tau_dc(i, j, lc, lf, rho) for j in range(MAXG + 1)] for i in range(MAXG + 1)]
    s = sum(map(sum, g))
    return [[v / s for v in linha] for linha in g]


def prever(mod, m):
    lc, lf = lambdas(mod, m)
    g = grelha(lc, lf, mod['rho'])
    n = MAXG + 1
    p1 = sum(g[i][j] for i in range(n) for j in range(n) if i > j)
    px = sum(g[i][i] for i in range(n))
    p2 = 1 - p1 - px
    res = sorted(((g[i][j], i, j) for i in range(7) for j in range(7)), reverse=True)
    o25 = sum(g[i][j] for i in range(n) for j in range(n) if i + j >= 3)
    btts = sum(g[i][j] for i in range(1, n) for j in range(1, n))
    r = lambda x: round(x, 4)  # noqa: E731
    return {
        'p': [r(p1), r(px), r(p2)],
        'xg': [round(lc, 2), round(lf, 2)],
        'top': [[i, j, r(p)] for p, i, j in res[:6]],
        'o25': r(o25), 'btts': r(btts),
        'cs': [r(sum(g[i][0] for i in range(n))), r(sum(g[0][j] for j in range(n)))],
        # grelha completa 0-7 × 0-7 (linhas = golos da casa): a app calcula daqui os outros mercados
        # (golos totais, golos de cada equipa, margem, dupla hipótese…); a última linha/coluna junta 7 ou mais
        'l': [round(lc, 3), round(lf, 3)],
        'g': grelha_curta(g),
    }


def grelha_curta(g, k=7):
    n = len(g)
    out = []
    for i in range(k + 1):
        linha = []
        for j in range(k + 1):
            ii = range(i, n) if i == k else [i]
            jj = range(j, n) if j == k else [j]
            linha.append(round(sum(g[a][b] for a in ii for b in jj), 4))
        out.append(linha)
    return out


def para_registo(pv, quando, teste=False, ap=None):
    r = {'p': pv['p'], 'top': pv['top'][0], 'xg': pv['xg'], 'o25': pv['o25'], 'btts': pv['btts'], 'quando': quando}
    if ap:
        r['ap'] = ap
    if teste:
        r['teste'] = 1
    return r


# ---------------------------------------------------------------- classificações
def tabela(jogos_ep):
    t = {}
    for m in jogos_ep:
        for x in (m['casa'], m['fora']):
            t.setdefault(x, {'j': 0, 'v': 0, 'e': 0, 'd': 0, 'gm': 0, 'gs': 0, 'pts': 0, 'forma': []})
        if m['st'] not in ('FT', 'AET', 'PEN'):
            continue
        c, f, gc, gf = m['casa'], m['fora'], m['gc'], m['gf']
        for x, a, b in ((c, gc, gf), (f, gf, gc)):
            r = t[x]
            r['j'] += 1; r['gm'] += a; r['gs'] += b
            if a > b:
                r['v'] += 1; r['pts'] += 3; r['forma'].append('V')
            elif a == b:
                r['e'] += 1; r['pts'] += 1; r['forma'].append('E')
            else:
                r['d'] += 1; r['forma'].append('D')
    return t


def ordenar(t):
    return sorted(t, key=lambda x: (-t[x]['pts'], -(t[x]['gm'] - t[x]['gs']), -t[x]['gm']))


def poisson_amostra(l, rnd):
    L = math.exp(-l)
    k, p = 0, 1.0
    while True:
        p *= rnd()
        if p <= L:
            return k
        k += 1


def simular(mod, comp, jogos_ep, sims=SIMS, semente=2027):
    t0 = tabela(jogos_ep)
    falta = [m for m in jogos_ep if m['st'] not in ('FT', 'AET', 'PEN')]
    eq = list(t0)
    n = len(eq)
    idx = {x: i for i, x in enumerate(eq)}
    base_pts = [t0[x]['pts'] for x in eq]
    base_gd = [t0[x]['gm'] - t0[x]['gs'] for x in eq]
    base_gm = [t0[x]['gm'] for x in eq]
    lam = [(idx[m['casa']], idx[m['fora']]) + lambdas(mod, m) for m in falta]
    pos_cont = [[0] * n for _ in range(n)]
    pts_soma = [0.0] * n
    rng = random.Random(semente)
    rnd = rng.random
    for _ in range(sims):
        eps = [rng.gauss(0, SIGMA_SIM) for _ in range(n)]
        pts = base_pts[:]; gd = base_gd[:]; gm = base_gm[:]
        for (ic, iff, lc, lf) in lam:
            s = eps[ic] - eps[iff]
            a = poisson_amostra(lc * math.exp(s), rnd)
            b = poisson_amostra(lf * math.exp(-s), rnd)
            gd[ic] += a - b; gd[iff] += b - a; gm[ic] += a; gm[iff] += b
            if a > b:
                pts[ic] += 3
            elif a == b:
                pts[ic] += 1; pts[iff] += 1
            else:
                pts[iff] += 3
        ordem = sorted(range(n), key=lambda i: (-pts[i], -gd[i], -gm[i], rnd()))
        for p, i in enumerate(ordem):
            pos_cont[i][p] += 1
            pts_soma[i] += pts[i]
    cfg = COMPS[comp]
    linhas = []
    for x in ordenar(t0):
        i = idx[x]
        r = t0[x]
        pr = [c / sims for c in pos_cont[i]]
        lin = {'t': x, 'j': r['j'], 'v': r['v'], 'e': r['e'], 'd': r['d'], 'gm': r['gm'], 'gs': r['gs'],
               'pts': r['pts'], 'forma': ''.join(r['forma'][-5:]),
               'ptsp': round(pts_soma[i] / sims, 1),
               'posp': round(sum((p + 1) * pr[p] for p in range(n)), 1),
               'z': [round(sum(pr[:k]), 4) for _, k in cfg.get('zonas', [])]}
        if cfg.get('desce'):
            lin['desce'] = round(sum(pr[n - cfg['desce']:]), 4)
        if cfg.get('europa'):
            lin['fora'] = round(sum(pr[24:]), 4)
        linhas.append(lin)
    return {'linhas': linhas, 'falta': len(falta), 'zonas': [z for z, _ in cfg.get('zonas', [])],
            'desce': cfg.get('desce', 0), 'playoff': cfg.get('playoff')}


# ---------------------------------------------------------------- acerto
def pontuar(p, gc, gf):
    """Acertou no 1X2? log-loss e Brier (para o ecrã de acerto)."""
    real = 0 if gc > gf else (1 if gc == gf else 2)
    esc = max(range(3), key=lambda i: p[i])
    brier = sum((p[i] - (1 if i == real else 0)) ** 2 for i in range(3))
    return esc == real, real, brier


def palpite(p):
    """O palpite da app: os resultados (0 casa, 1 empate, 2 fora) que cobre. Igual a palpite() no index.html."""
    f = 0 if p[0] >= p[2] else 2
    return (f,) if p[f] >= LIMIAR_PALPITE else (f, 1)


def teste_historico(jogos, desde, ep=None, evol=None):
    """Para cada semana desde `desde`, ajusta só com o que havia antes e prevê os jogos dessa semana.
    Com `evol`, também simula as classificações como estavam nessa semana (para a «corrida»)."""
    out = {}
    d = desde
    fim = agora()
    while d < fim:
        prox = d + timedelta(days=7)
        alvo = [m for m in jogos if COMPS[m['comp']]['mostra'] and m['st'] in ('FT', 'AET', 'PEN')
                and d <= pdata(m['data']) < prox]
        if alvo or evol is not None:
            mod = ajustar(jogos, d)
            for m in alvo:
                pv = prever(mod, m)
                out[m['id']] = para_registo(pv, d.strftime('%Y-%m-%d'), teste=True)
            if evol is not None and ep:
                for comp, je in jogos_tabela(jogos, ep, ate=d).items():
                    if any(m['st'] in ('FT', 'AET', 'PEN') for m in je):
                        evol_ponto(evol, comp, d, simular(mod, comp, je, sims=SIMS_EVOL))
            print(f'  teste {d:%Y-%m-%d}: {len(alvo)} jogos', file=sys.stderr)
        d = prox
    return out


def fase_extra(fase):
    """Jogos que não contam para a classificação: play-offs (subida, Europa, campeão na Bélgica), meias-finais, finais."""
    f = (fase or '').lower()
    return any(x in f for x in ('playoff', 'play-off', 'promotion', 'final', 'relegation'))


def jogos_tabela(jogos, ep, ate=None):
    """Jogos da época atual de cada competição com classificação (a Champions: só a fase de liga).
    Com `ate`, os jogos depois dessa data contam como por jogar (classificação como estava nesse dia)."""
    out = {}
    for comp in COMPS:
        if not COMPS[comp]['mostra']:
            continue
        je = [m for m in jogos if m['comp'] == comp and m['epoca'] == ep[comp]
              and m['st'] not in ('ADIADO',)
              and (m['fase'] == 'league-phase' if COMPS[comp].get('europa') else not fase_extra(m['fase']))]
        if ate is not None:
            je = [m if (m['st'] in ('FT', 'AET', 'PEN') and pdata(m['data']) < ate) else {**m, 'st': 'MARCADO'} for m in je]
        if je:
            out[comp] = je
    return out


def segunda(d):
    """A segunda-feira da semana de `d` (chave de cada ponto da «corrida»)."""
    return (d - timedelta(days=d.weekday())).strftime('%Y-%m-%d')


def evol_ponto(evol, comp, d, tab):
    """Guarda (ou substitui, se for da mesma semana) a % do 1.º objetivo (campeão / top 8) e da descida de cada equipa."""
    e = evol.setdefault(comp, {'datas': [], 'z': {}, 'desce': {}})
    k = segunda(d)
    if k in e['datas']:
        i = e['datas'].index(k)
    else:
        e['datas'].append(k)
        e['datas'].sort()
        i = e['datas'].index(k)
        for serie in (e['z'], e['desce']):
            for t in serie:
                serie[t].insert(i, None)
    n = len(e['datas'])
    for lin in tab['linhas']:
        for chave, val in (('z', lin['z'][0] if lin.get('z') else None), ('desce', lin.get('desce', lin.get('fora')))):
            if val is None:
                continue
            serie = e[chave].setdefault(lin['t'], [None] * n)
            while len(serie) < n:
                serie.append(None)
            serie[i] = round(val, 3)


def resumo_acerto(registo, jogos_id):
    por = {}
    for mid, r in registo.items():
        m = jogos_id.get(mid)
        if not m or m['st'] not in ('FT', 'AET', 'PEN'):
            continue
        ok, real, brier = pontuar(r['p'], m['gc'], m['gf'])
        exato = r['top'][0] == m['gc'] and r['top'][1] == m['gf']
        for chave in ('todos', m['comp']):
            okp = real in palpite(r['p'])
            a = por.setdefault(chave, {'n': 0, 'ok': 0, 'okp': 0, 'okpt': 0, 'exato': 0, 'brier': 0.0, 'casa': 0, 'nt': 0, 'okt': 0,
                                       'gn': 0, 'o25': 0, 'btts': 0, 'o25r': 0, 'bttsr': 0, 'gp': 0.0, 'gr': 0})
            a['n'] += 1; a['ok'] += ok; a['okp'] += okp; a['exato'] += exato; a['brier'] += brier
            a['casa'] += (real == 0)
            if not r.get('teste'):
                a['nt'] += 1; a['okt'] += ok; a['okpt'] += okp
            if 'o25' in r and 'btts' in r:
                tot = m['gc'] + m['gf']
                mais, ambas = tot >= 3, m['gc'] > 0 and m['gf'] > 0
                a['gn'] += 1
                a['o25'] += (r['o25'] >= 0.5) == mais          # acertou no «mais/menos de 2,5»
                a['btts'] += (r['btts'] >= 0.5) == ambas       # acertou no «ambas marcam: sim/não»
                a['o25r'] += mais; a['bttsr'] += ambas         # quantos jogos tiveram mesmo +2,5 / ambas marcaram
                a['gp'] += r['xg'][0] + r['xg'][1]; a['gr'] += tot
    # apostas com «boa relação» guardadas antes do jogo: [apostas, ganhas, lucro em euros a 1 € cada] por escalão
    ap = {e[0]: [0, 0, 0.0] for e in ESCALOES}
    for mid, r in registo.items():
        m = jogos_id.get(mid)
        if not m or m['st'] not in ('FT', 'AET', 'PEN') or r.get('teste') or not r.get('ap'):
            continue
        for (nome, _, _), b in zip(ESCALOES, r['ap']):
            if b and b.get('v'):
                g = aposta_ganha(b['m'], m['gc'], m['gf'])
                x = ap[nome]
                x[0] += 1; x[1] += g; x[2] = round(x[2] + (b['o'] - 1 if g else -1), 2)
    if por:
        por['todos']['apostas'] = ap
    for a in por.values():
        a['brier'] = round(a['brier'] / a['n'], 4)
        a['gp'] = round(a['gp'], 1)
    # «quando a app diz 60%, acontece?» (as 3 hipóteses de cada jogo, em grupos de 10%) e acerto por semana
    bins = [[0, 0.0, 0] for _ in range(10)]
    sem = {}
    for mid, r in registo.items():
        m = jogos_id.get(mid)
        if not m or m['st'] not in ('FT', 'AET', 'PEN'):
            continue
        ok, real, _ = pontuar(r['p'], m['gc'], m['gf'])
        for i in range(3):
            b = bins[min(9, int(r['p'][i] * 10))]
            b[0] += 1; b[1] += r['p'][i]; b[2] += (i == real)
        k = segunda(pdata(m['data']))
        w = sem.setdefault(k, [0, 0, 0])
        w[0] += 1; w[1] += ok; w[2] += real in palpite(r['p'])
    if por:
        por['todos']['calib'] = [[b[0], round(b[1] / b[0], 3), round(b[2] / b[0], 3)] for b in bins if b[0] >= 8]
        por['todos']['semanas'] = [[k, v[0], v[1], v[2]] for k, v in sorted(sem.items())]
    return por


# ---------------------------------------------------------------- principal
def main():
    args = sys.argv[1:]
    cache = None
    if '--cache' in args:
        cache = args[args.index('--cache') + 1]
    os.makedirs(PASTA, exist_ok=True)
    t_ini = time.time()
    jogos, equipas = ler_tudo(cache)
    print(f'{len(jogos)} jogos, {len(equipas)} equipas', file=sys.stderr)
    hoje = agora()
    mod = ajustar(jogos, hoje)
    print(f'modelo: {mod["n"]} jogos, rho {mod["rho"]}', file=sys.stderr)

    # épocas atuais
    ep = {c: epoca_atual(jogos, c) for c in COMPS}

    # próximos jogos: dos próximos DIAS_PROX dias + a próxima jornada de cada competição (mesmo que mais longe)
    prox = []
    limite = hoje + timedelta(days=DIAS_PROX)
    for comp in COMPS:
        if not COMPS[comp]['mostra']:
            continue
        futuros = [m for m in jogos if m['comp'] == comp and m['st'] in ('MARCADO', 'LIVE', 'ADIADO')
                   and pdata(m['data']) > hoje - timedelta(hours=3)]
        if not futuros:
            continue
        primeiro = pdata(futuros[0]['data'])
        lim = max(limite, primeiro + timedelta(days=4))
        prox += [m for m in futuros if pdata(m['data']) <= lim and m['st'] != 'ADIADO']
    prox.sort(key=lambda m: m['data'])

    # registo: previsão feita antes do jogo começar
    f_reg = os.path.join(PASTA, 'registo.json')
    registo = {}
    if os.path.exists(f_reg):
        with open(f_reg, encoding='utf-8') as fh:
            registo = json.load(fh).get('jogos', {})
    f_evol = os.path.join(PASTA, 'evolucao.json')
    evol = {}
    if os.path.exists(f_evol):
        with open(f_evol, encoding='utf-8') as fh:
            evol = json.load(fh).get('comps', {})
        # a «corrida» é só da época atual: quando muda a época, começa de novo
        evol = {c: e for c, e in evol.items() if e.get('epoca') == ep.get(c)}
    testadas = set()
    if os.path.exists(f_evol):
        with open(f_evol, encoding='utf-8') as fh:
            testadas = set(json.load(fh).get('testadas') or list(evol))
    novas = [c for c in COMPS if COMPS[c]['mostra'] and c not in testadas]
    if novas:
        print(f'competições novas, a refazer o teste para trás: {novas}', file=sys.stderr)
    if '--teste-historico' in args or not registo or not evol or novas:
        inicio = min(pdata(m['data']) for m in jogos
                     if m['comp'] in LIGAS and m['epoca'] == ep[m['comp']])
        inicio = (inicio + timedelta(days=21)).replace(hour=0, minute=0, second=0, microsecond=0)
        evol = {}
        bt = teste_historico(jogos, inicio, ep=ep, evol=evol)
        for k, v in bt.items():
            if k not in registo or registo[k].get('teste'):
                registo[k] = v

    saida_jogos = []
    for m in prox:
        pv = prever(mod, m)
        j = {'id': m['id'], 'comp': m['comp'], 'data': m['data'], 'casa': m['casa'], 'fora': m['fora'], 'st': m['st'],
             'fase': m['fase'], **pv}
        ap = escolher_apostas(pv['g'], pv['p'], m.get('odds'))
        if ap:
            j['ap'] = ap
            j['casa_ap'] = m['odds']['casa']
            j['od'] = {k: v for k, v in m['odds'].items() if k != 'casa'}   # todas as odds (para a aposta múltipla)
        elif m['st'] == 'LIVE' and registo.get(m['id'], {}).get('ap'):
            j['ap'] = registo[m['id']]['ap']   # já começou: ficam as apostas de antes do jogo
        if m['st'] == 'LIVE':
            j['gc'], j['gf'], j['min'] = m.get('gc'), m.get('gf'), m.get('min', '')
        saida_jogos.append(j)
        if m['st'] == 'MARCADO':
            registo[m['id']] = para_registo(pv, hoje.strftime('%Y-%m-%d %H:%M'), ap=ap)
        elif m['st'] == 'LIVE' and m['id'] not in registo:
            # já tinha começado na 1.ª vez que a app o viu: o modelo não usa o próprio jogo, mas fica marcado como teste
            registo[m['id']] = para_registo(pv, hoje.strftime('%Y-%m-%d %H:%M'), teste=True)

    jogos_id = {m['id']: m for m in jogos}
    # resultados recentes (com a previsão do registo)
    recentes = []
    for m in reversed(jogos):
        if not COMPS[m['comp']]['mostra'] or m['st'] not in ('FT', 'AET', 'PEN'):
            continue
        if pdata(m['data']) < hoje - timedelta(days=21):
            break
        r = registo.get(m['id'])
        recentes.append({'id': m['id'], 'comp': m['comp'], 'data': m['data'], 'casa': m['casa'], 'fora': m['fora'],
                         'gc': m['gc'], 'gf': m['gf'], 'st': m['st'],
                         'prev': ({'p': r['p'], 'top': r['top'], 'teste': r.get('teste', 0), 'xg': r.get('xg'),
                                   'o25': r.get('o25'), 'btts': r.get('btts'), **({'ap': r['ap']} if r.get('ap') else {})} if r else None)})

    # classificações simuladas
    tabelas = {}
    for comp, je in jogos_tabela(jogos, ep).items():
        if COMPS[comp].get('europa'):
            # só a fase de liga; se já acabou, não há classificação a simular
            if all(m['st'] in ('FT', 'AET', 'PEN') for m in je) and pdata(je[-1]['data']) < hoje - timedelta(days=30):
                continue
        print(f'  simular {comp}: {len(je)} jogos', file=sys.stderr)
        tabelas[comp] = simular(mod, comp, je)
        zn = zonas_classificacao(comp, cache)
        if zn is None:  # a ESPN falhou: ficam as zonas da última vez
            try:
                with open(os.path.join(PASTA, 'dados.json'), encoding='utf-8') as fh:
                    zn = json.load(fh)['tabelas'][comp].get('regioes')
            except Exception:  # noqa: BLE001
                zn = None
        if zn:
            tabelas[comp]['regioes'] = zn
        evol_ponto(evol, comp, hoje, tabelas[comp])
    for comp in evol:
        evol[comp]['epoca'] = ep.get(comp)

    # força das equipas (para o ecrã de equipas): só as que jogam nas ligas mostradas ou na Champions
    usadas = set()
    for m in jogos:
        if COMPS[m['comp']]['mostra'] and m['epoca'] == ep[m['comp']]:
            usadas.update((m['casa'], m['fora']))
    mu_ref = sum(mod['mu'][c] for c in LIGAS if c in mod['mu']) / max(1, sum(1 for c in LIGAS if c in mod['mu']))
    forcas = []
    for t in usadas:
        if t not in mod['att']:
            continue
        a, d = mod['att'][t], mod['def'][t]
        forcas.append({'t': t, 'liga': mod['grupo'].get(t, 'outros'),
                       'att': round(math.exp(mu_ref + a), 2), 'def': round(math.exp(mu_ref - d), 2),
                       'f': round(a + d, 3)})
    forcas.sort(key=lambda x: -x['f'])

    acerto = resumo_acerto(registo, jogos_id)

    # parâmetros do modelo (para o «Frente a frente»: qualquer equipa contra qualquer outra)
    params = {'rho': mod['rho'],
              'mu': {c: round(mod['mu'][c], 4) for c in mod['mu']},
              'home': {c: round(mod['home'][c], 4) for c in mod['home']},
              't': {t: [round(mod['att'][t], 4), round(mod['def'][t], 4)] for t in sorted(usadas) if t in mod['att']},
              'liga': {t: mod['grupo'].get(t, 'outros') for t in sorted(usadas) if t in mod['att']}}

    # forma: os últimos 10 jogos de cada equipa (todas as competições), com o que a app dava
    terminados = [m for m in jogos if m['st'] in ('FT', 'AET', 'PEN')]
    forma = {}
    for m in reversed(terminados):
        for t, casa in ((m['casa'], 1), (m['fora'], 0)):
            if t not in usadas or len(forma.get(t, [])) >= 10:
                continue
            r = registo.get(m['id'])
            prev = None
            if r:
                prev = 1 if pontuar(r['p'], m['gc'], m['gf'])[0] else 0
            gm, gs = (m['gc'], m['gf']) if casa else (m['gf'], m['gc'])
            forma.setdefault(t, []).append([m['data'][:10], m['comp'], m['fora'] if casa else m['casa'], casa, gm, gs, prev])

    # confrontos diretos dos próximos jogos (os últimos 5, todas as competições)
    for j in saida_jogos:
        par = {j['casa'], j['fora']}
        h2h = [[m['data'][:10], m['comp'], m['casa'], m['fora'], m['gc'], m['gf']]
               for m in reversed(terminados) if {m['casa'], m['fora']} == par][:5]
        j['h2h'] = h2h

    # calendário das próximas semanas (para a página de cada equipa), sem os jogos que já estão em «jogos»
    ja = {j['id'] for j in saida_jogos}
    cal = []
    for m in jogos:
        if (COMPS[m['comp']]['mostra'] and m['st'] == 'MARCADO' and m['id'] not in ja
                and hoje < pdata(m['data']) <= hoje + timedelta(days=DIAS_CAL)):
            pv = prever(mod, m)
            cal.append({'id': m['id'], 'comp': m['comp'], 'data': m['data'], 'casa': m['casa'], 'fora': m['fora'],
                        'p': pv['p'], 'top': pv['top'][0], 'xg': pv['xg']})

    eq_usadas = set(usadas)
    for j in saida_jogos + recentes + cal:
        eq_usadas.update((j['casa'], j['fora']))
    for fs in forma.values():
        eq_usadas.update(x[2] for x in fs)
    out = {
        'gerado': hoje.strftime('%Y-%m-%dT%H:%MZ'),
        'comps': {c: {**{k: v for k, v in COMPS[c].items() if k in ('nome', 'curto', 'pais', 'europa', 'mostra', 'z1', 'nota')},
                      'logo': LOGOS.get(c, '')} for c in COMPS},
        'apostas_teste': APOSTAS_TESTE,
        'modelo': {'jogos': mod['n'], 'rho': mod['rho'], 'limiar': LIMIAR_PALPITE,
                   'casa': {c: round(math.exp(mod['home'][c]), 3) for c in mod['home'] if COMPS[c]['mostra']},
                   'golos': {c: round(math.exp(mod['mu'][c]) * (1 + math.exp(mod['home'][c])), 2)
                             for c in mod['mu'] if COMPS[c]['mostra']}},
        'equipas': {t: equipas[t] for t in sorted(eq_usadas) if t in equipas},
        'jogos': saida_jogos,
        'recentes': recentes,
        'tabelas': tabelas,
        'forcas': forcas,
        'acerto': acerto,
        'params': params,
        'forma': forma,
        'calendario': cal,
    }
    with open(os.path.join(PASTA, 'dados.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
    # registo: guardar só jogos das épocas atuais/recentes (não cresce para sempre: 400 dias)
    corte = hoje - timedelta(days=400)
    registo = {k: v for k, v in registo.items() if k not in jogos_id or pdata(jogos_id[k]['data']) >= corte}
    with open(f_reg, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'atualizado': hoje.strftime('%Y-%m-%dT%H:%MZ'), 'jogos': dict(sorted(registo.items()))},
                  fh, ensure_ascii=False, separators=(',', ':'))
    with open(f_evol, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'atualizado': hoje.strftime('%Y-%m-%dT%H:%MZ'), 'testadas': [c for c in COMPS if COMPS[c]['mostra']], 'comps': evol}, fh, ensure_ascii=False, separators=(',', ':'))
    a = acerto.get('todos', {})
    print(f'OK: {len(saida_jogos)} próximos jogos, {len(tabelas)} classificações, '
          f'acerto 1X2 {a.get("ok", 0)}/{a.get("n", 0)} em {time.time() - t_ini:.0f}s', file=sys.stderr)


if __name__ == '__main__':
    main()

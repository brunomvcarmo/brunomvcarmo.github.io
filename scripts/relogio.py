"""App «Relógio» (relogio/): vai buscar os dados do Garmin (API pessoal oficial,
só leitura), resume-os e grava-os CIFRADOS num ficheiro.

Segredos (Settings > Secrets > Actions): GARMIN_PERSONAL_API_KEY e RELOGIO_FRASE.
O repositório e os registos das Actions são públicos: este programa nunca escreve
valores, datas nem mensagens de erro da Garmin, só o nome da consulta e o código.

Uso: python scripts/relogio.py <ficheiro.json>   (lê o anterior, se existir)
"""
import base64
import gzip
import io
import json
import math
import os
import sys
import zipfile
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

VERSAO = 1
DIAS = 92            # dias de saúde guardados
RECENTES = 7         # dias pedidos de cada vez, depois da primeira recolha
FRASE_MIN = 16       # letras da frase-passe
ITER = 600_000
AAD = b'relogio-v1'
CORTE_M = 300        # metros escondidos no início e no fim de cada percurso
MAX_CORRIDAS = 400
FICHEIRO = 'ficheiro da corrida'


# ---------- cifra (AES-256-GCM, chave tirada da frase-passe com PBKDF2)

def b64(b):
    return base64.b64encode(b).decode()


def derivar(frase, sal):
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    return PBKDF2HMAC(SHA256(), 32, sal, ITER).derive(frase.strip().encode('utf-8'))


def cifrar(dados, chave, sal):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    iv = os.urandom(12)
    claro = gzip.compress(json.dumps(dados, ensure_ascii=False, separators=(',', ':')).encode())
    return {'v': VERSAO, 'iter': ITER, 'sal': b64(sal), 'iv': b64(iv), 'dados': b64(AESGCM(chave).encrypt(iv, claro, AAD))}


def decifrar(env, chave):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    claro = AESGCM(chave).decrypt(base64.b64decode(env['iv']), base64.b64decode(env['dados']), AAD)
    return json.loads(gzip.decompress(claro))


# ---------- ajudas

def num(v, casas=None):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return v if casas is None else (round(v, casas) if casas else int(round(v)))


def ms(v):
    """Data da Garmin (milissegundos ou texto) -> milissegundos."""
    if isinstance(v, (int, float)):
        return int(v)
    if isinstance(v, str):
        try:
            d = datetime.fromisoformat(v.strip().replace('Z', '').replace(' ', 'T'))
            return int(d.replace(tzinfo=timezone.utc).timestamp() * 1000)
        except ValueError:
            return None
    return None


def hhmm(v):
    m = ms(v)
    return None if m is None else datetime.fromtimestamp(m / 1000, timezone.utc).strftime('%H:%M')


def ver(d, *caminho):
    for k in caminho:
        d = d.get(k) if isinstance(d, dict) else None
    return d


def achar(d, *nomes):
    """Primeiro valor com um destes nomes, na atividade ou nos resumos dentro dela."""
    for sitio in (d, ver(d, 'summaryDTO'), ver(d, 'summary')):
        for n in nomes:
            if isinstance(sitio, dict) and sitio.get(n) is not None:
                return sitio[n]
    return None


def lista(r, *nomes):
    if isinstance(r, list):
        return [x for x in r if isinstance(x, dict)]
    for n in nomes:
        if isinstance(ver(r, n), list):
            return [x for x in r[n] if isinstance(x, dict)]
    return []


# ---------- saúde, dia a dia

def dia_resumo(x):
    h, b, s, m, i = (x.get(k) or {} for k in ('heartRate', 'bodyBattery', 'stress', 'movement', 'intensityMinutes'))
    stress = num(s.get('avgLevel'), 0)
    return {
        'rep': num(h.get('restingValue'), 0),
        'bb': {'max': num(b.get('maxValue'), 0), 'min': num(b.get('minValue'), 0), 'ult': num(b.get('latestValue'), 0)},
        'stress': stress if stress is not None and stress >= 0 else None,   # a Garmin usa negativos para «sem dados»
        'passos': num(m.get('steps'), 0),
        'int': {'mod': num(i.get('moderate'), 0) or 0, 'vig': num(i.get('vigorous'), 0) or 0, 'meta': num(i.get('goal'), 0)},
    }


def dia_sono(x):
    total = num(x.get('sleepTimeSeconds'), 0)
    if not total:
        return None
    return {
        'nota': num(ver(x, 'sleepScores', 'overall', 'value'), 0),
        'total': total,
        'prof': num(x.get('deepSleepSeconds'), 0) or 0, 'leve': num(x.get('lightSleepSeconds'), 0) or 0,
        'rem': num(x.get('remSleepSeconds'), 0) or 0, 'acord': num(x.get('awakeSleepSeconds'), 0) or 0,
        'ini': hhmm(x.get('sleepStartTimestampLocal')), 'fim': hhmm(x.get('sleepEndTimestampLocal')),
        'precisava': num(ver(x, 'sleepNeed', 'actual'), 0),      # minutos
        'precisa': num(ver(x, 'nextSleepNeed', 'actual'), 0),    # minutos, para a noite seguinte
    }


def dia_vfc(x):
    base = x.get('baseline') or {}
    return {
        'noite': num(x.get('lastNightAvg'), 0), 'semana': num(x.get('weeklyAvg'), 0), 'estado': x.get('status'),
        'de': num(base.get('balancedLow'), 0), 'ate': num(base.get('balancedUpper'), 0),
    }


def curva_bb(x):
    """[[minuto do dia, nível], …] de um dia, na hora do sítio onde o relógio estava."""
    desc = {str(d.get('bodyBatteryValueDescriptorKey')): d.get('bodyBatteryValueDescriptorIndex')
            for d in x.get('bodyBatteryValueDescriptorDTOList') or [] if isinstance(d, dict)}
    it, iv = desc.get('timestamp', 0), desc.get('bodyBatteryLevel', 1)
    ini = ms(x.get('startTimestampGMT'))
    if ini is None:
        return []
    out = []
    for p in x.get('bodyBatteryValuesArray') or []:
        try:
            t, v = ms(p[it]), num(p[iv], 0)
        except (IndexError, TypeError):
            continue
        if t is not None and v is not None and 0 <= t - ini <= 25 * 3600e3:
            out.append([round((t - ini) / 60000), v])
    return out


def ler_zonas(r):
    todas = lista(r, 'heartRateZones')
    z = next((x for x in todas if x.get('sport') == 'RUNNING'), None) or next((x for x in todas if x.get('sport') == 'DEFAULT'), None)
    if not z:
        return None
    de = [num(z.get(f'zone{i}Floor'), 0) for i in range(1, 6)]
    return None if None in de else {'de': de, 'max': num(z.get('maxHeartRateUsed'), 0)}


# ---------- forma

def ler_vo2(r):
    """{dia: VO2 máx. de corrida}. A Garmin só dá valor nos dias em que o recalcula."""
    out = {}
    for x in lista(r, 'data', 'maxMetData'):
        g = next((x[k] for k in ('generic', 'running') if isinstance(x.get(k), dict)), x)
        v = num(g.get('vo2MaxPreciseValue')) or num(g.get('vo2MaxValue'))
        d = g.get('calendarDate') or x.get('calendarDate')
        if v and d:
            out[str(d)[:10]] = round(v, 1)
    return out


def ler_idade(x):
    if not isinstance(x, dict) or num(x.get('fitnessAge')) is None:
        return None
    c = x.get('components') or {}
    return {'fisica': num(x['fitnessAge'], 0), 'real': num(x.get('chronologicalAge'), 0), 'pode': num(x.get('achievableFitnessAge'), 0),
            'vig': num(ver(c, 'vigorousDaysAvg', 'value'), 1), 'vigmeta': num(ver(c, 'vigorousDaysAvg', 'targetValue'), 1)}


# ---------- corridas

def e_corrida(a):
    t = a.get('activityType') or a.get('activityTypeDTO') or {}
    k = t.get('typeKey') if isinstance(t, dict) else t
    return 'running' in str(k or '').lower() or str(k).lower() == 'run'


def resumo_corrida(a):
    return {
        'id': str(achar(a, 'activityId')),
        'ini': str(achar(a, 'startTimeLocal') or '')[:16].replace(' ', 'T'),
        'dist': num(achar(a, 'distance'), 0),
        'tempo': num(achar(a, 'duration'), 0),
        'mov': num(achar(a, 'movingDuration'), 0),
        'fc': num(achar(a, 'averageHR', 'averageHeartRate'), 0), 'fcmax': num(achar(a, 'maxHR', 'maxHeartRate'), 0),
        'cad': num(achar(a, 'averageRunningCadenceInStepsPerMinute', 'averageRunCadence'), 0),
        'pot': num(achar(a, 'avgPower', 'averagePower'), 0),
        'sobe': num(achar(a, 'elevationGain'), 0),
        'kcal': num(achar(a, 'calories'), 0),
        'ea': num(achar(a, 'aerobicTrainingEffect', 'trainingEffect'), 1),
        'ean': num(achar(a, 'anaerobicTrainingEffect'), 1),
        'carga': num(achar(a, 'activityTrainingLoad'), 0),
        'vo2': num(achar(a, 'vO2MaxValue'), 1),
    }


def ler_fit(zip_bytes):
    from garmin_fit_sdk import Decoder, Stream
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        nome = next(n for n in z.namelist() if n.lower().endswith('.fit'))
        mens, _ = Decoder(Stream.from_byte_array(bytearray(z.read(nome)))).read()
    return mens


def pausas(eventos):
    out, ini = [], None
    for e in eventos:
        if e.get('event') != 'timer':
            continue
        if str(e.get('event_type', '')).startswith('stop') and ini is None:
            ini = e['timestamp']
        elif e.get('event_type') == 'start' and ini is not None:
            out.append((ini, e['timestamp']))
            ini = None
    return out


def pontos(mens):
    """Registos do ficheiro com o tempo a correr (sem as pausas) e a distância."""
    ps = pausas(mens.get('event_mesgs') or [])
    regs = [r for r in mens.get('record_mesgs') or [] if r.get('timestamp') and num(r.get('distance')) is not None]
    if not regs:
        return []
    t0, out, dmax = regs[0]['timestamp'], [], 0
    for r in regs:
        parado = sum(max(0, (min(b, r['timestamp']) - a).total_seconds()) for a, b in ps if a < r['timestamp'])
        dmax = max(dmax, r['distance'])
        out.append({'t': max(0, (r['timestamp'] - t0).total_seconds() - parado), 'd': dmax,
                    'fc': num(r.get('heart_rate')), 'alt': num(r.get('enhanced_altitude', r.get('altitude'))),
                    'lat': num(r.get('position_lat')), 'lon': num(r.get('position_long'))})
    return out


def tempo_em(ps, d):
    """Segundos a correr quando passou pelo metro d."""
    for a, b in zip(ps, ps[1:]):
        if a['d'] <= d <= b['d'] and b['d'] > a['d']:
            return a['t'] + (b['t'] - a['t']) * (d - a['d']) / (b['d'] - a['d'])
    return ps[0]['t'] if d <= ps[0]['d'] else ps[-1]['t']


def media(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def quilometros(ps):
    fim, out, k = ps[-1]['d'], [], 0
    while k * 1000 < fim:
        a, b = k * 1000, min((k + 1) * 1000, fim)
        if b - a >= 100:   # um resto de poucos metros dá ritmos sem sentido
            t = tempo_em(ps, b) - tempo_em(ps, a)
            fc = media([p['fc'] for p in ps if a <= p['d'] < b])
            out.append([round(b - a), round(t), None if fc is None else round(fc)])
        k += 1
    return out


def zonas_tempo(ps, zonas):
    if not zonas or not any(p['fc'] for p in ps):
        return None
    out = [0.0] * 5
    for a, b in zip(ps, ps[1:]):
        z = sum(1 for lim in zonas['de'] if a['fc'] is not None and a['fc'] >= lim)
        if z:
            out[z - 1] += b['t'] - a['t']
    return [round(x) for x in out] if sum(out) else None


def serie(ps, n=100):
    """Batimentos e altitude ao longo da distância: [[metros, bat, alt], …]."""
    fim, out = ps[-1]['d'], []
    for i in range(n):
        a, b = fim * i / n, fim * (i + 1) / n
        g = [p for p in ps if a <= p['d'] < b]
        if g:
            fc, alt = media([p['fc'] for p in g]), media([p['alt'] for p in g])
            out.append([round((a + b) / 2), None if fc is None else round(fc), None if alt is None else round(alt, 1)])
    return out


def desenho(ps, n=160):
    """Forma do percurso em metros a partir de um ponto do meio, sem coordenadas
    e sem os primeiros e os últimos CORTE_M metros."""
    fim = ps[-1]['d']
    g = [p for p in ps if p['lat'] is not None and p['lon'] is not None and CORTE_M <= p['d'] <= fim - CORTE_M]
    if len(g) < 20:
        return None
    graus = 180 / 2 ** 31
    lat0, lon0 = g[len(g) // 2]['lat'] * graus, g[len(g) // 2]['lon'] * graus
    passo = max(1, len(g) // n)
    return [[round((p['lon'] * graus - lon0) * 111320 * math.cos(math.radians(lat0))), round((p['lat'] * graus - lat0) * 110540)]
            for p in g[::passo]]


def detalhe(mens, zonas):
    ps = pontos(mens)
    if len(ps) < 10 or ps[-1]['d'] < 200:
        return {}
    return {'kms': quilometros(ps), 'zonas': zonas_tempo(ps, zonas), 'serie': serie(ps), 'mapa': desenho(ps)}


# ---------- recolha

def recolher(c, hoje, antes):
    falhas = []

    def pede(nome, f):
        try:
            r = f()
            if nome != FICHEIRO:      # o registo é público: não dizer que há uma corrida nova
                print('✓', nome)
            return r
        except Exception as e:  # noqa: BLE001 - o texto do erro pode trazer dados: só o tipo e o código
            cod = getattr(e, 'status_code', None)
            print('✗', 'atividades' if nome == FICHEIRO else nome, type(e).__name__, cod or '')
            falhas.append(nome)
            return None

    dias = {d['d']: {k: v for k, v in d.items() if k != 'd'} for d in antes.get('dias', [])}
    ini = hoje - timedelta(days=DIAS - 1)

    def junta(cal, chave, valor):
        if cal and valor is not None:
            dias.setdefault(str(cal)[:10], {})[chave] = valor

    # Só na primeira vez (ou depois de uma falha) se pede tudo; depois chegam os últimos dias.
    a = ini
    if dias and not antes.get('falhas'):
        a = max(ini, min(hoje - timedelta(days=RECENTES - 1), date.fromisoformat(antes['hoje']) - timedelta(days=1)))
    vo2 = dict(antes.get('vo2') or [])
    while a <= hoje:                       # a Garmin limita cada pedido a cerca de 28 dias
        b = min(a + timedelta(days=27), hoje)
        for x in lista(pede('resumo do dia', lambda a=a, b=b: c.get_daily_summaries(a, b)), 'data'):
            for k, v in dia_resumo(x).items():
                junta(x.get('calendarDate'), k, v)
        for x in lista(pede('sono', lambda a=a, b=b: c.get_daily_sleep_summaries(a, b))):
            junta(x.get('calendarDate'), 'sono', dia_sono(x))
            junta(x.get('calendarDate'), 'sesta', num(x.get('napTimeSeconds'), 0))
        for x in lista(pede('vfc', lambda a=a, b=b: c.get_daily_hrv_summaries(a, b)), 'hrvSummaries'):
            junta(x.get('calendarDate'), 'vfc', dia_vfc(x))
        for x in lista(pede('passos', lambda a=a, b=b: c.get_daily_steps(a, b)), 'values'):
            junta(x.get('calendarDate'), 'meta', num(x.get('stepGoal'), 0))
        vo2.update(ler_vo2(pede('vo2', lambda a=a, b=b: c.get_daily_vo2_max(a, b))))
        a = b + timedelta(days=1)

    curva = antes.get('curva') if ver(antes, 'curva', 'd') == str(hoje) else None
    for x in lista(pede('body battery', lambda: c.get_daily_body_battery(hoje, hoje))):
        if str(x.get('date'))[:10] == str(hoje) and curva_bb(x):
            curva = {'d': str(hoje), 'bb': curva_bb(x)}

    zonas = ler_zonas(pede('zonas', c.get_heart_rate_zones)) or antes.get('zonas')

    idade = ler_idade(pede('idade física', lambda: c.get_fitness_age(hoje))) or antes.get('idade')

    corridas = {r['id']: r for r in antes.get('corridas', [])}
    outras, ini_l, cargas = 0, 0, []
    vistas = set()
    while ini_l < 2000:
        r = pede('atividades', lambda: c.search_activities(start=ini_l, limit=100))
        if r is None:                       # falhou: fica o que já havia
            vistas = None
            break
        pag = lista(r, 'activities', 'activityList', 'data')
        for x in pag:
            q = resumo_corrida(x)            # a carga conta com todos os desportos
            if q['ini'][:10] >= str(ini) and q['tempo']:
                cargas.append([q['ini'][:10], q['carga'], round(q['tempo'] / 60)])
            if not e_corrida(x):
                outras += 1
                continue
            novo = resumo_corrida(x)
            vistas.add(novo['id'])
            velho = corridas.get(novo['id'], {})
            corridas[novo['id']] = {**{k: velho[k] for k in ('kms', 'zonas', 'serie', 'mapa') if k in velho}, **novo}
        if len(pag) < 100:
            break
        ini_l += 100
    if vistas is not None:                  # corridas apagadas no Garmin saem daqui também
        corridas = {k: v for k, v in corridas.items() if k in vistas}
    else:
        outras, cargas = antes.get('outras', 0), antes.get('cargas', [])
    ordem = sorted(corridas.values(), key=lambda r: r['ini'], reverse=True)[:MAX_CORRIDAS]
    for r in [r for r in ordem if 'kms' not in r][:40]:
        d = pede(FICHEIRO, lambda r=r: detalhe(ler_fit(c.download_activity(int(r['id']))), zonas))
        if d is not None:
            r.update(d or {'kms': []})

    return {
        'v': VERSAO, 'gerado': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'hoje': str(hoje),
        'dias': [{'d': d, **dias[d]} for d in sorted(dias) if str(ini) <= d <= str(hoje)],
        'vo2': sorted([d, v] for d, v in vo2.items()), 'idade': idade, 'cargas': sorted(cargas, key=lambda q: q[0]),
        'curva': curva, 'zonas': zonas, 'corridas': ordem, 'outras': outras, 'falhas': sorted(set(falhas)),
    }


def principal(ficheiro, cliente=None):
    frase = os.environ.get('RELOGIO_FRASE', '').strip()
    chave_api = os.environ.get('GARMIN_PERSONAL_API_KEY', '').strip()
    if not frase or not (chave_api or cliente):
        falta = [n for n, v in (('GARMIN_PERSONAL_API_KEY', chave_api or cliente), ('RELOGIO_FRASE', frase)) if not v]
        print('::warning::Falta o segredo ' + ' e '.join(falta) + '. Nada foi feito.')
        return 0
    if len(frase) < FRASE_MIN:
        print(f'::error::A RELOGIO_FRASE tem de ter pelo menos {FRASE_MIN} letras.')
        return 1

    antes, sal, chave = {}, os.urandom(16), None
    if os.path.exists(ficheiro):
        env = json.load(open(ficheiro, encoding='utf-8'))
        s = base64.b64decode(env['sal'])
        k = derivar(frase, s)
        try:
            antes, sal, chave = decifrar(env, k), s, k
        except Exception:  # noqa: BLE001
            print('A frase-passe mudou: recomeça do zero.')
    if chave is None:
        chave = derivar(frase, sal)

    if cliente is None:
        from garmin_personal_api import GarminPersonalApiClient, PersonalApiAuthenticator
        try:
            with PersonalApiAuthenticator() as a:
                cliente = GarminPersonalApiClient(a.obtain_token(chave_api).access_token)
        except Exception as e:  # noqa: BLE001
            print('::error::A Garmin não aceitou a chave:', type(e).__name__, getattr(e, 'status_code', ''))
            return 1

    dados = recolher(cliente, datetime.now(ZoneInfo('Europe/Lisbon')).date(), antes)
    if not dados['dias'] and not dados['corridas']:
        print('::error::Não veio nenhum dado.')
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(ficheiro)), exist_ok=True)
    with open(ficheiro, 'w', encoding='utf-8') as f:
        json.dump(cifrar(dados, chave, sal), f)
    print('Ficheiro cifrado gravado.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(principal(sys.argv[1]))
    except Exception as e:  # noqa: BLE001 - nada de «traceback» com dados nos registos públicos
        tb = e.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        print(f'::error::{type(e).__name__} na linha {tb.tb_lineno}')
        sys.exit(1)

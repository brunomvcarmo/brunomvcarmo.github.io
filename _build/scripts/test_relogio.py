"""Teste da app «Relógio»: a recolha (com um Garmin a fingir e uma corrida em FIT
feita aqui), a cifra e a app (telemóvel 390 e computador 1280, claro e escuro).
Precisa de: playwright, cryptography, garmin-fit-sdk, numpy, pillow.   No fim: ERRORS 0."""
import contextlib
import functools
import http.server
import io
import json
import math
import os
import pathlib
import re
import sys
import tempfile
import threading
import traceback
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

import numpy as np
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
sys.dont_write_bytecode = True
import relogio as R  # noqa: E402

FOTOS = RAIZ / '_build' / 'shots'
FRASE = 'barco limão nuvem tijolo sapato'
ERR = []


def ok(c, m):
    if not c:
        ERR.append(m)
        print('ERRO', m)


HOJE = datetime.now(R.ZoneInfo('Europe/Lisbon')).date()


def fit():
    """5,3 km a 5:00/km, com uma pausa de 2 minutos aos 2 km."""
    from garmin_fit_sdk import Encoder
    e = Encoder()
    t = datetime(2026, 12, 20, 18, 0, tzinfo=timezone.utc)
    e.on_mesg(0, {'type': 'activity', 'manufacturer': 'development', 'product': 1, 'time_created': t, 'serial_number': 1})
    e.on_mesg(21, {'timestamp': t, 'event': 'timer', 'event_type': 'start'})
    d, pausa = 0.0, 0
    for s in range(1591):
        if s == 600:
            e.on_mesg(21, {'timestamp': t + timedelta(seconds=s), 'event': 'timer', 'event_type': 'stop_all'})
            pausa = 120
            e.on_mesg(21, {'timestamp': t + timedelta(seconds=s + 120), 'event': 'timer', 'event_type': 'start'})
        e.on_mesg(20, {'timestamp': t + timedelta(seconds=s + pausa), 'distance': d, 'heart_rate': 130 if s < 800 else 160, 'enhanced_altitude': 20.0,
                       'position_lat': int((38.7 + 0.004 * math.sin(s / 250)) * 2 ** 31 / 180), 'position_long': int((-9.1 + 0.005 * math.cos(s / 250)) * 2 ** 31 / 180)})
        d += 1000 / 300
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        z.writestr('1.fit', bytes(e.close()))
    return b.getvalue()


class Erro(Exception):
    status_code = 500


class Garmin:
    """Responde com os campos que o teste da ligação mostrou."""
    def __init__(self, corridas=True, parte=(), dias=6):
        self.corridas, self.parte, self.dias, self.descargas, self.pedidos = corridas, parte, dias, 0, []

    def _ds(self, a, b):
        assert (b - a).days <= 27
        self.pedidos.append(a)
        return [a + timedelta(days=i) for i in range((b - a).days + 1) if a + timedelta(days=i) > HOJE - timedelta(days=self.dias)]

    def get_daily_summaries(self, a, b):
        if 'resumo' in self.parte:
            raise Erro('SEGREDO 77')
        return {'data': [{'calendarDate': str(d), 'heartRate': {'restingValue': 55}, 'bodyBattery': {'maxValue': 80, 'minValue': 20, 'latestValue': 60},
                          'stress': {'avgLevel': -1 if d == HOJE - timedelta(days=5) else 30}, 'movement': {'steps': 7654}, 'intensityMinutes': {'moderate': 10, 'vigorous': 5, 'goal': 150}} for d in self._ds(a, b)]}

    def get_daily_sleep_summaries(self, a, b):
        t = int(datetime(2026, 12, 24, 23, 40, tzinfo=timezone.utc).timestamp() * 1000)
        return [{'calendarDate': str(d), 'sleepTimeSeconds': 27000, 'deepSleepSeconds': 5400, 'lightSleepSeconds': 15000, 'remSleepSeconds': 6600, 'awakeSleepSeconds': 900,
                 'sleepScores': {'overall': {'value': 84}}, 'sleepStartTimestampLocal': t, 'sleepEndTimestampLocal': t + 27900000, 'napTimeSeconds': 0,
                 'sleepNeed': {'actual': 480}, 'nextSleepNeed': {'actual': 470}} for d in self._ds(a, b)]

    def get_daily_hrv_summaries(self, a, b):
        return {'hrvSummaries': [{'calendarDate': str(d), 'lastNightAvg': 60, 'weeklyAvg': None, 'baseline': None, 'status': 'NONE'} for d in self._ds(a, b)]}

    def get_daily_steps(self, a, b):
        return [{'calendarDate': str(d), 'stepGoal': 8000} for d in self._ds(a, b)]

    def get_daily_body_battery(self, a, b):
        t = int(datetime(HOJE.year, HOJE.month, HOJE.day, tzinfo=timezone.utc).timestamp() * 1000)
        return [{'date': str(HOJE), 'startTimestampGMT': f'{HOJE}T00:00:00.0', 'bodyBatteryValueDescriptorDTOList': [
            {'bodyBatteryValueDescriptorIndex': 0, 'bodyBatteryValueDescriptorKey': 'timestamp'}, {'bodyBatteryValueDescriptorIndex': 1, 'bodyBatteryValueDescriptorKey': 'bodyBatteryLevel'}],
            'bodyBatteryValuesArray': [[t + i * 1800000, 40 + min(i, 15) * 3 - max(0, i - 15)] for i in range(30)]}]

    def get_daily_vo2_max(self, a, b):
        return [{'userId': 1, 'generic': {'calendarDate': str(HOJE), 'vo2MaxPreciseValue': 46.34, 'vo2MaxValue': 46}, 'cycling': None}] if b == HOJE and self.corridas else []

    def get_fitness_age(self, _):
        return {'fitnessAge': 30.6, 'chronologicalAge': 34, 'achievableFitnessAge': 28.2, 'components': {'vigorousDaysAvg': {'value': 1.5, 'targetValue': 3}}}

    def get_heart_rate_zones(self):
        return [{'sport': 'DEFAULT', 'zone1Floor': 95, 'zone2Floor': 114, 'zone3Floor': 133, 'zone4Floor': 152, 'zone5Floor': 171, 'maxHeartRateUsed': 190}]

    def search_activities(self, start=0, limit=100):
        if 'atividades' in self.parte:
            raise Erro()
        if not self.corridas:
            return []
        return [{'activityId': 101, 'activityName': '<b>SEGREDO</b>', 'activityType': {'typeKey': 'running'}, 'startTimeLocal': f'{HOJE} 07:10:00', 'distance': 5300.0, 'duration': 1590.0,
                 'averageHR': 145, 'maxHR': 162, 'aerobicTrainingEffect': 3.2, 'activityTrainingLoad': 88.4, 'startLatitude': 38.7},
                {'activityId': 102, 'activityType': {'typeKey': 'cycling'}, 'startTimeLocal': f'{HOJE} 09:10:00', 'distance': 9000, 'duration': 1800, 'activityTrainingLoad': 40}]

    def download_activity(self, _):
        self.descargas += 1
        return fit()


def recolha():
    os.environ.update(RELOGIO_FRASE=FRASE, GARMIN_PERSONAL_API_KEY='x')
    f = pathlib.Path(tempfile.mkdtemp()) / 'dados.json'
    saida, g = io.StringIO(), Garmin()

    def ler():
        e = json.loads(f.read_text())
        return R.decifrar(e, R.derivar(FRASE, R.base64.b64decode(e['sal']))), e
    with contextlib.redirect_stdout(saida):
        ok(R.principal(f, g) == 0, 'recolha')
    d, e1 = ler()
    ok(not any(x in f.read_text() for x in ('running', 'corridas', '7654')), 'ficheiro por cifrar')
    ok('ficheiro' not in saida.getvalue().split('Ficheiro cifrado')[0] and '✓ atividades' in saida.getvalue(), 'o registo público diz que há corrida nova')
    ok(len(d['dias']) == 6 and d['dias'][-1]['passos'] == 7654 and d['dias'][-1]['meta'] == 8000, 'dias')
    ok(d['dias'][0].get('stress') is None and d['dias'][-1]['sono']['ini'] == '23:40', 'stress negativo / hora do sono')
    ok(len(d['corridas']) == 1 and d['outras'] == 1, 'só corridas')
    ok(d['vo2'] == [[str(HOJE), 46.3]] and d['idade'] == {'fisica': 31, 'real': 34, 'pode': 28, 'vig': 1.5, 'vigmeta': 3}, f"vo2/idade {d['vo2']} {d['idade']}")
    ok(d['cargas'] == [[str(HOJE), 88, 26], [str(HOJE), 40, 30]], f"cargas {d['cargas']}")
    ok(min(g.pedidos) == HOJE - timedelta(days=R.DIAS - 1), 'a 1.ª recolha não pediu tudo')
    c = d['corridas'][0]
    ok([k[0] for k in c['kms']] == [1000] * 5 + [300], f"quilómetros {c['kms']}")
    ok(all(abs(k[1] - 300) <= 1 for k in c['kms'][:5]) and abs(c['kms'][5][1] - 90) <= 1, f"a pausa contou no ritmo {c['kms']}")
    ok(abs(sum(c['zonas']) - 1590) < 5 and abs(c['zonas'][1] - 800) < 3 and abs(c['zonas'][3] - 790) < 3, f"zonas {c['zonas']}")
    ok(c['mapa'] and max(abs(v) for p in c['mapa'] for v in p) < 3000 and '38.7' not in json.dumps(d), 'percurso com coordenadas')
    ok('SEGREDO' not in json.dumps(d), 'nome da atividade guardado')
    with contextlib.redirect_stdout(saida):   # 2.ª vez, com falhas: não perde nada e não volta a descarregar
        ok(R.principal(f, Garmin(parte=('resumo', 'atividades'))) == 0, 'recolha com falhas')
    d2, e2 = ler()
    ok(d2['dias'] == d['dias'] and d2['corridas'] == d['corridas'] and d2['falhas'] == ['atividades', 'resumo do dia'], 'perdeu dados com falhas')
    ok(d2['cargas'] == d['cargas'] and d2['vo2'] == d['vo2'], 'perdeu a carga com falhas')
    ok(e1['sal'] == e2['sal'] and e1['iv'] != e2['iv'], 'sal/iv')
    with contextlib.redirect_stdout(saida):
        g.pedidos = []
        R.principal(f, g)                    # depois de uma falha volta a pedir tudo
        ok(min(g.pedidos) == HOJE - timedelta(days=R.DIAS - 1), 'não recuperou da falha')
        g.pedidos = []
        R.principal(f, g)
        ok(min(g.pedidos) == HOJE - timedelta(days=R.RECENTES - 1), 'pediu dias a mais')
        ok(g.descargas == 1, 'descarregou outra vez a mesma corrida')
        R.principal(f, Garmin(corridas=False))
    ok(ler()[0]['corridas'] == [], 'corrida apagada no Garmin ficou')
    with contextlib.redirect_stdout(saida):
        R.principal(f, g)
        os.environ['RELOGIO_FRASE'] = 'curta'
        ok(R.principal(f, g) == 1, 'aceitou frase curta')
    t = saida.getvalue()
    ok(not any(x in t for x in ('SEGREDO', '7654', '5300', str(HOJE), FRASE)), 'valores no registo público')
    return f


def contas(pg):
    """As frases da Forma e da Saúde com casos em que se sabe a resposta."""
    t = pg.evaluate('''() => {
      const guarda = D, o = {}, h = nd('2026-12-25'), i = n => iso(dn(h - n));
      const base = x => ({hoje: '2026-12-25', dias: [], corridas: [], vo2: [], cargas: [], falhas: [], ...x});
      const forma = c => { D = base({cargas: c}); const e = document.createElement('div'); e.innerHTML = vForma(); return tit(); };
      const tit = () => $('#titulo').firstChild.data.trim().slice(0, -1);
      const sem = f => [0, 1, 2, 3].flatMap(w => [1, 3, 5].map(d => [i(w * 7 + d), f(w), 40]));
      o.ponto = forma(sem(() => 100)); o.demais = forma(sem(w => w ? 60 : 200)); o.leve = forma(sem(w => w ? 100 : 40)); o.nada = forma([]);
      o.minutos = (D = base({cargas: sem(() => null)}), cargas().ag);
      const saude = f => { D = base({dias: Array.from({length: 35}, (_, n) => ({d: i(34 - n), ...f(34 - n)}))}); const e = document.createElement('div'); e.innerHTML = vSaude(); return tit(); };
      const s = (t, r) => ({sono: {total: t, ini: '23:30'}, rep: r, stress: 30});
      o.igual = saude(() => s(27000, 55)); o.pior = saude(n => n < 7 ? s(21000, 60) : s(27000, 55)); o.boa = saude(n => n < 7 ? s(29000, 51) : s(27000, 55));
      o.umdia = (D = base({dias: [{d: '2026-12-25', ...s(27000, 55), passos: 900, meta: 8000}]}), vSaude() + $('header').textContent);
      D = guarda; return o; }''')
    u = t.pop('umdia')
    ok('Já tenho 1 dia ' in u and not any(x in u for x in ('NaN', 'undefined', 'null', 'Infinity')), 'Saúde com um só dia')
    ok(t == {'ponto': 'O treino está no ponto', 'demais': 'Estás a subir depressa demais', 'leve': 'Uma semana mais leve', 'nada': 'Começa por uma corrida', 'minutos': 120,
             'igual': 'Está tudo no teu normal', 'pior': 'Uma semana mais pesada', 'boa': 'Uma boa semana'}, f'contas: {t}')


def contas_bom(pg):
    """Se é bom ou não: cada valor cai na faixa certa e a régua, a etiqueta e a frase dizem todas o mesmo."""
    # VO2 máx.: a tabela da Garmin (Instituto Cooper), limites incluídos
    r = pg.evaluate("""() => { const g = [D.idade, D.comp], o = {}, j = (v, s, a) => { D.idade = a ? {fisica: 30, real: a} : null; D.comp = {s}; return juizoVo2(v)[1]; };
      o.h = [41.6, 41.7, 45.4, 51.1, 55.4].map(v => j(v, 'h', 25)); o.m = [25.8, 25.9, 28.1, 30.9, 36.7].map(v => j(v, 'm', 75)); o.idades = [17, 20, 29, 30, 69, 70, 95].map(a => { j(40, 'h', a); return comQuem().nome; });
      o.crescente = ['h', 'm'].every(s => VO2T[s].length === 6 && VO2T[s].every((l, i) => l.every((x, k) => (!k || x > l[k - 1]) && (!i || x < VO2T[s][i - 1][k]))) && VO2T.h.every((l, i) => l.every((x, k) => x > VO2T.m[i][k])));
      o.falta = (j(44, 'h', 35), juizoVo2(44)[2].includes('Faltam 4,3 para «Excelente»')); o.um = (j(47.3, 'h', 35), juizoVo2(47.3)[2].includes('Falta 1,0 para')); o.fim = (j(60, 'h', 35), juizoVo2(60)[2].includes('para «'));
      o.sem = [j(45, null, 34), juizoVo2(45)[2].includes('data-comp'), juizoVo2(45)[2].includes('cq-i')]; o.nada = (j(45, 'h', null), juizoVo2(45)[2].includes('cq-i')); D.comp = {s: 'm', i: 2}; o.idade = comQuem().nome; [D.idade, D.comp] = g; return o; }""")
    nomes = ['Fraco', 'Razoável', 'Bom', 'Excelente', 'Superior']
    ok(r['h'] == nomes and r['m'] == nomes and r['crescente'], f"VO2 máx.: {r['h']} {r['m']}")
    ok(r['idades'] == [f'homens dos {a} aos {a + 9} anos' for a in (20, 20, 20, 30, 60, 70, 70)], f"idades {r['idades']}")
    ok(r['falta'] and r['um'] and not r['fim'] and r['sem'] == ['', True, False] and r['nada'] and r['idade'] == 'mulheres dos 40 aos 49 anos', f'VO2 máx., com quem comparar: {r}')
    # as faixas não têm buracos; a etiqueta, a régua e a frase vêm da mesma faixa, para qualquer valor
    r = pg.evaluate("""() => { const o = [], F = {...FX, sono: fxSono(), vfc: fxVfc()};
      for (const k in F) { F[k].forEach((f, i) => { if (i && f[0] !== F[k][i - 1][1]) o.push('buraco ' + k); if (!['bom', 'normal', 'fraco'].includes(f[4]) || !f[5]) o.push('faixa ' + k); });
        const a = F[k][0][0], b = F[k][F[k].length - 1][1]; let u = -1; for (let v = a - (b - a) / 3; v < b * 1.3; v += (b - a) / 50) { const x = document.createElement('div'); x.innerHTML = regua(F[k], v, y => y, k); const p = parseFloat(x.querySelector('.p svg').style.left), z = [...x.querySelectorAll('i')].findIndex(i => i.classList.contains('on')), n = F[k].length;
          if (z !== F[k].indexOf(faixaDe(F[k], v)) || Math.floor(p / 100 * n) !== z || p < u - .1 || x.querySelector('.r b').textContent !== F[k][z][2]) o.push(k + ' ' + v); u = p; } }
      return o; }""")
    ok(not r, f'réguas: {r[:5]}')
    # Hoje: o coração que subiu nunca aparece como bom, e o juízo não muda a resposta do dia
    r = pg.evaluate("""() => { const h = diaDe(D.hoje), g = h.rep, o = [50, 57, 70].map(v => { h.rep = v; vai('hoje'); return document.querySelector('[data-ab=i-rep] .est').className + '|' + document.querySelector('[data-ab=i-rep] .est').textContent; }); h.rep = g; vai('hoje'); return o; }""")
    ok(r == ['est bom|Muito bom', 'est normal|Subiu', 'est fraco|Subiu'], f'coração em repouso no Hoje: {r}')
    # os primeiros dias: ainda sem o teu normal, mas já se diz se é bom
    r = pg.evaluate("""() => { const g = D.dias; D.dias = g.slice(-2).map(d => ({...d, vfc: {noite: 60}})); vai('saude'); const t = $('header').innerText + $('main').innerText, e = $('#m-vfc .est').textContent, n = document.querySelectorAll('.regua').length; vai('hoje'); const p = document.querySelector('[data-ab=i-rep] .est').textContent; D.dias = g; vai('hoje'); return [t, e, n, p]; }""")
    ok('comparo-te com a maioria dos adultos. Está bom:' in r[0] and 'Não há um valor bom para toda a gente' in r[0] and r[1:] == ['A aprender', 5, 'Muito bom'], f'primeiros dias: {r[1:]}')
    # sono: até aos 17 anos são precisas 8 a 10 horas
    r = pg.evaluate("() => { const g = D.idade, o = [16, 18].map(a => { D.idade = {real: a}; return faixaDe(fxSono(), 7.5 * 3600)[2]; }); D.idade = g; return o; }")
    ok(r == ['Quase', 'Bom'], f'sono por idade: {r}')


def contas_prova(pg):
    """Contas da Prova contra a tabela publicada de Daniels (nível 50) e os veredictos."""
    t = pg.evaluate('''() => {
      const guarda = D, o = {}; o.n = [nivelDe(5000, 1197), nivelDe(10000, 2481)]; o.t = [21097.5, 42195].map(m => tempoDe(50, m));
      const v = (seg, dias, x) => { const q = {dist: 21097.5, obj: 5400, data: iso(dn(nd('2026-12-25') + dias)), ref: seg && {dist: 10000, tempo: seg, data: '2026-12-01'}};
        D = {hoje: '2026-12-25', dias: [], corridas: [], vo2: [], cargas: [], falhas: [], ...x}; return veredicto(q, nivel(q), dias)[0]; };
      o.v = [v(2400, 66), v(2520, 66), v(2640, 66), v(3000, 66), v(0, 66), v(0, 66, {vo2: [['2026-12-20', 53]]}), v(0, 66, {vo2: [['2026-08-01', 53]]}),
        v(0, 66, {corridas: [{ini: '2026-12-20T10:00', dist: 8000, tempo: 2800}]}), v(2520, 5)];
      o.troco = melhorTroco({dist: 6000, tempo: 2040, kms: [[1000, 400, 1], [1000, 300, 1], [1000, 290, 1], [1000, 290, 1], [1000, 380, 1], [1000, 380, 1]]}).slice(1);
      D = guarda; return o; }''')
    ok(all(abs(x - 50) < .15 for x in t['n']), f"nível {t['n']}")
    ok(abs(t['t'][0] - 5495) < 15 and abs(t['t'][1] - 11449) < 30, f"tempos {t['t']}")
    ok(t['v'] == ['Estás no caminho certo', 'Está ao teu alcance', 'É difícil, mas não impossível', 'É cedo para esse tempo', 'Falta saber o teu nível', 'Estás no caminho certo',
                  'Falta saber o teu nível', 'Falta saber o teu nível', 'É cedo para esse tempo'], f"veredictos {t['v']}")
    ok(t['troco'] == [3000, 880], f"troço {t['troco']}")



def contas_metodos(pg):
    """Os três métodos, com muitos dias, distâncias e pontos de partida: nada seguido, nada a mais, nada em cima da prova."""
    t = pg.evaluate("""() => {
      const guarda = D, o = {maus: [], n: 0, iguais: 0}, N = {base: 40}; D = {hoje: '2027-06-07', dias: [], vo2: [], cargas: [], falhas: [], corridas: []};
      const DS = [[1, 3, 6], [0, 3, 5], [1, 3, 5, 6], [0, 2, 3, 6], [1, 2, 4, 6, 5], [0, 1, 3, 4, 6], [0, 1, 2, 3, 5, 6]];
      for (const met of Object.keys(MET)) for (const dist of [5000, 10000, 21097.5, 42195]) for (const base of [3, 8, 20]) for (const dias of DS) for (const q of [2, 9, 20, 34, 48, 63, 75, 100]) {
        const P = {dist, data: iso(dn(nd('2027-06-07') + q)), obj: dist * .3}, W = semPlano(P, {ini: '2027-06-07', base, dias, met, feitos: {}, ed: {}}, N), R = ritmos(P, N), T = W.flatMap(w => w.ts), rc = nd(P.data); o.n++;
        const mal = T.some(s => !(s.km > 0) || s.b && !(s.b[0] >= 2 && s.b[1] > 0) || /NaN|undefined|null/.test(nomeT(s) + (s.k === 'meta' ? '' : passosT(s, R).join()))) || T.some((s, i) => i && s.n <= T[i - 1].n) || T.some(s => s.k !== 'meta' && rc - s.n < 2) || T.filter(s => s.k === 'meta').length !== 1
          || W.some(w => { const S = somaSem(w.ts, R), Q = w.ts.filter(s => DUROS.includes(s.k)); return !['teste', 'prova'].includes(w.t) && S.f > S.t * .3 && w.t !== 'corte' || Q.filter(s => s.k !== 'teste').length > nQ(met, dias.length) || dias.length < 6 && Q.some((s, i) => i && s.n - Q[i - 1].n === 1) || w.t === 'sobe' && !w.g && Q.length && w.w !== W.length - 2; })
          || met !== 'noruegues' && T.some(s => s.k === 'limiar') || W.some(w => w.ts.some(s => !dias.includes(s.n - w.seg) && s.k !== 'meta'));
        if (mal) o.maus.push([met, dist, base, dias.join(''), q]);
      }
      const P = {dist: 21097.5, data: '2027-08-15', obj: 6300}, f = (m, d) => semPlano(P, {ini: '2027-06-07', base: 6, dias: d, met: m, feitos: {}}, N)[4].ts.map(s => DSEM(s.n % 7 === nd('2027-06-07') % 7 ? 0 : s.n - nd('2027-07-05')).slice(0, 3) + ' ' + nomeT(s));
      o.nor = f('noruegues', [1, 3, 5, 6]); o.pol = f('polar', [1, 3, 6]); const L = ritmos(P, N).lim; o.lim = L[3] < L[6] && L[6] < L[10] && L[10] < ritmos(P, N).leve[0];
      const x = duracao({k: 'limiar', b: [5, 6], km: 8}, ritmos(P, N)); o.dur = [Math.round(x[1] / 60), Math.round(x[0] / 60)]; o.ds = [diasFortes([1, 3, 6], 1), diasFortes([0, 2, 6], 1), diasFortes([1, 3, 5, 6], 2), diasFortes([0, 1, 3, 4, 6], 2)].join('|');
      D = guarda; return o; }""")
    ok(not t['maus'] and t['n'] > 1900, f"métodos com semanas más: {len(t['maus'])} de {t['n']} {t['maus'][:4]}")
    ok(t['nor'] == ['ter 6 km, com 2 × 10 min controlados', 'qui 6 km, com 5 × 3 min controlados', 'sáb 6 km leves', 'dom 13 km, devagar'] or len(t['nor']) == 4 and sum('controlados' in x for x in t['nor']) == 2, f"semana norueguesa {t['nor']}")
    ok(sum('rápidos' in x for x in t['pol']) == 1 and t['lim'], f"80/20 e ritmos {t['pol']} {t['lim']}")
    ok(t['dur'][0] == 30 and 43 <= t['dur'][1] <= 46, f"duração {t['dur']}")
    ok(t['ds'] == '1|2|1,3|1,3' or t['ds'].startswith('1|2|1,3|'), f"dias fortes {t['ds']}")


def editar(pagina, larg, tema):
    """Escolher o método e mudar a semana: tipo, blocos, dia, só uma vez ou daqui para a frente, repor, dias passados."""
    pg, ctx = pagina(larg, tema, estado=404, hora='2026-12-29T09:00:00')
    pg.click('[data-demo]')
    pg.evaluate("D.corridas = D.corridas.slice(3); delete D.plano.met; vai('prova')")
    pl = lambda: pg.evaluate('D.plano')
    sem = lambda w=2: pg.evaluate('w => { const P = prova(), pl = plano(P); return semPlano(P, pl, nivel(P))[w].ts.map(s => [s.n - segN(s.n), s.k, s.km || s.min, (s.b || []).join("x")]); }', w)
    antes = sem(1)
    ok(larg > 1000 or pg.evaluate("$('#pmetodo').compareDocumentPosition($('#pplano')) & 4") == 4, 'o método vem primeiro enquanto não se escolhe')
    pg.locator('.sd label').nth(5).click()
    ok(pg.locator('[data-ac=noruegues]').is_visible() and not pg.locator('[data-ac=misto]').is_visible() and pg.locator('.exs li').count() == 4, 'quatro dias: aconselha o norueguês')
    pg.locator('.op label').first.click()
    ok('controlados' in pg.inner_text('#pl-ex'), 'exemplo da semana')
    largura(pg, 'escolher o método')
    pg.click('#fpl .cheio')
    ok(pl()['met'] == 'noruegues' and pl()['dias'] == [1, 3, 5, 6] and pg.inner_text('#pplano .tipo') == 'Norueguês', 'método guardado')
    ok(sem(1) == antes and all(x.get('fx') for x in pl()['ed'].values()) and not pg.locator('[data-repor]').count(), 'as semanas passadas mudaram')
    ok(sum(x[1] == 'limiar' for x in sem()) == 2, f'semana norueguesa {sem()}')
    ok(pg.locator('#pplano .treinos li').count() == 7 and pg.locator('#pplano .folga').count() == 3, 'sete dias')
    # abrir, mexer e fechar sem guardar não muda nada
    a = pl()
    pg.locator('#pplano .cal-t button').nth(1).click()
    ok('Semana 4 de' in pg.inner_text('#pplano') and pg.locator('[data-sv="0"]').count() == 1, 'semana seguinte')
    s4 = sem(3)
    pg.locator('#pplano .treinos .ed').nth(1).click()
    ok(pg.locator('#edt[open]').count() == 1 and pg.get_attribute('[data-edk=limiar]', 'aria-pressed') == 'true', 'editor')
    pg.click('[data-edp="b+"]')
    ok(pg.evaluate("document.activeElement.dataset.edp") == 'b+', 'o foco saiu do botão')
    pg.keyboard.press('Escape')
    pg.wait_for_function("!document.querySelector('#edt')")
    ok(pl() == a and sem(3) == s4 and pg.evaluate("document.activeElement.dataset.ed") is not None and pg.evaluate('SUJO') is False, 'fechar sem guardar mudou o plano')
    # trocar terça com quinta só nesta semana
    ed = lambda i: pg.locator('#pplano .treinos .ed').nth(i).click()
    ed(1)
    pg.click('[data-edd="3"]')
    ok('Terça passa a ter' in pg.inner_text('#edt'), 'explicar a troca')
    pg.screenshot(path=FOTOS / f'relogio-editor-{larg}-{tema}.png')
    ok(pg.evaluate("$('#edt').scrollWidth <= $('#edt').clientWidth") and pg.evaluate("[...document.querySelectorAll('#edt button')].every(b => b.offsetHeight >= 44)"), 'editor: largura e toque')
    pg.click('[data-edg]')
    n = sem(3)
    ok([x[1:] for x in n if x[0] == 1] == [x[1:] for x in s4 if x[0] == 3] and [x[1:] for x in n if x[0] == 3] == [x[1:] for x in s4 if x[0] == 1] and len(n) == len(s4), f'trocar dois dias {n}')
    pg.click('[data-repor]')
    ok(sem(3) == s4 and pg.locator('[data-repor]').count() == 0, 'repor a semana')
    # força à quarta, em todas as semanas menos as duas últimas; e os quilómetros não mudam
    km = pg.inner_text('#pplano .sm b')
    ed(2)
    pg.click('[data-edk=forca]')
    pg.click('[data-edp="min+"]')
    pg.click('[data-edt="1"]')
    pg.click('[data-edg]')
    W = pg.evaluate("(() => { const P = prova(); return semPlano(P, plano(P), nivel(P)).map(w => [w.t, w.ts.some(s => s.k === 'forca' && s.min === 35 && s.n === w.seg + 2)]); })()")
    ok(all(f == (i >= 3 and k not in ('corte', 'prova')) for i, (k, f) in enumerate(W)) and pg.inner_text('#pplano .sm b') == km, f'força todas as semanas {W}')
    pg.evaluate("$('[data-ab=q-plano]').open = true")
    largura(pg, 'plano com força')
    pg.evaluate("CM = D.prova.data.slice(0, 7); vai('corridas'); CM = '2027-01'; mostra(); vai('prova')")
    # um treino mais duro para todas as semanas não estraga as de descanso nem a do teste
    pg.locator('#pplano .cal-t button').nth(1).click()
    dn_ = pg.evaluate("(() => { const P = prova(); return semPlano(P, plano(P), nivel(P)).map(w => [w.t, JSON.stringify(w.ts.find(s => s.n === w.seg + 1) || 0)]); })()")
    ed(1)
    pg.click('[data-edk=rapido]')
    pg.click('[data-edt="1"]')
    pg.click('[data-edg]')
    d2 = pg.evaluate("(() => { const P = prova(); return semPlano(P, plano(P), nivel(P)).map(w => [w.t, JSON.stringify(w.ts.find(s => s.n === w.seg + 1) || 0)]); })()")
    ok(all(a == b for a, b in zip(dn_, d2) if a[0] != 'sobe') and sum('rapido' in b[1] for b in d2) >= 2, f'treino duro nas semanas de descanso {d2}')
    # avisos: dois fortes seguidos e uma longa grande demais
    ed(2)
    pg.click('[data-edk=forte]')
    ok('dois treinos fortes seguidos' in pg.inner_text('.edf'), 'aviso de dois fortes')
    pg.click('[data-edx]')
    ed(6)
    for _ in range(12):
        pg.click('[data-edp="km+"]')
    ok('salto grande' in pg.inner_text('.edf'), 'aviso da longa')
    pg.click('[data-edk=folga]')
    pg.click('[data-edg]')
    ok(pg.locator('#pplano .treinos li').nth(6).get_attribute('class').startswith('folga'), 'domingo de descanso')
    # refazer o plano: o que passou fica, o resto recomeça
    pg.click('[data-ab=q-acerta] > summary')
    ok('mudanças que fizeste' in pg.inner_text('#fpl'), 'avisar que apaga mudanças')
    pg.locator('.op label').nth(2).click()
    pg.click('#fpl .cheio')
    ok(pl()['met'] == 'polar' and sem(1) == antes and not any(not x.get('fx') for x in pl()['ed'].values()), 'refazer o plano')
    # um dia mau: o treino duro de hoje passa a leve com um toque, também a partir do Hoje
    pg.evaluate("D.plano.ed['2026-12-29'] = {k: 'forte', b: [3, 8], km: 8}; D.sinto['2026-12-29'] = 0; vai('hoje')")
    pg.click('[data-calmo]')
    ok('5 km leves' in pg.inner_text('#ptreinoh .gt') and pg.locator('[data-calmo]').count() == 0, 'trocar por leve')
    pg.click('#ptreinoh [data-ed]')
    pg.click('[data-edk=outro]')
    pg.click('[data-edg]')
    ok('Outro desporto, 45 min' in pg.inner_text('#lista') and pg.evaluate("treinosPlano().find(s => s.n === hojeN()).ok") is False, 'outro desporto no Hoje')
    # o dia da prova não se muda, e dados estragados não deitam a app abaixo
    ok(pg.evaluate("(() => { abreEd(D.prova.data); return !$('#edt'); })()"), 'mudar o dia da prova')
    ctx.close()


def contas_plano(pg):
    """O plano de treino com datas inventadas: semanas, progressão, corridas que se marcam sozinhas e avisos."""
    t = pg.evaluate('''() => {
      const guarda = D, o = {}, N = {base: 40}, demo = DEMO; DEMO = true;
      const faz = (dist, data, base, dias, ini = '2027-06-07') => semPlano({dist, data, obj: dist * .3}, {ini, base, dias: dias || [1, 3, 6], feitos: {}}, N);
      const txt = W => W.map(w => w.ts.map(s => s.k[0] + s.km + (s.b ? ':' + s.b.join('x') : '')).join(' '));
      o.meia = txt(faz(21097.5, '2027-08-15', 6));
      o.maus = [];
      for (const dist of [5000, 10000, 15000, 21097.5, 42195]) for (const base of [2, 6, 12, 40]) for (const dias of PDIAS) for (let q = 1; q < 150; q += 3) {
        const data = iso(dn(nd('2027-06-07') + q)), W = faz(dist, data, base, dias), T = W.flatMap(w => w.ts), alvo = DISTS.find(x => x[0] === dist)[2], L = T.filter(s => s.k === 'longa').map(s => s.km);
        if (T.some(s => !(s.km > 0) || !Number.isFinite(s.n)) || T.filter(s => s.k === 'meta').length !== 1 || T.some(s => s.k !== 'meta' && nd(data) - s.n < 2)
          || Math.max(0, ...L) > alvo || L.some((x, i) => x - Math.max(Math.min(base, alvo), ...L.slice(0, i)) > 4) || T.some((s, i) => i && s.n <= T[i - 1].n)) o.maus.push([dist, base, String(dias), q]);
      }
      const c = (d, km) => ({id: d + km, ini: d + 'T08:00', dist: km * 1000, tempo: km * 360, kms: [], zonas: null}), P = {dist: 21097.5, data: '2027-08-15', obj: 6300, ref: null}, pl = {ini: '2027-06-07', base: 6, dias: [1, 3, 6], feitos: {'2027-06-10': true}};
      D = {hoje: '2027-06-14', dias: [], vo2: [], cargas: [], falhas: [], corridas: [c('2027-06-08', 4), c('2027-06-08', 1.2), c('2027-06-12', 7.4), c('2027-06-15', 1)]};
      const W = cumpre(semPlano(P, pl, N), pl); o.feito = W[0].ts.map(s => s.mao ? 'mão' : s.feito ? +s.feito.km.toFixed(1) : 0).concat(W[1].ts.map(s => s.ok));
      const av = (corridas, cg, w) => { D = {...D, corridas, cargas: cg}; return avisoPlano(cumpre(semPlano(P, {...pl, feitos: {}}, N), {...pl, feitos: {}}), cumpre(semPlano(P, {...pl, feitos: {}}, N), {...pl, feitos: {}})[w], nd('2027-06-07') + w * 7).slice(0, 26); };
      o.av = [av([], [], 0), av([], [], 1), av([c('2027-07-02', 5), c('2027-07-04', 6), c('2027-07-05', 6), c('2027-07-08', 6), c('2027-07-11', 7)], [], 5), av(W[0].ts.map(s => c(iso(dn(s.n)), s.km)), [], 1), av([], [], 9)];
      // seguir o plano à letra desde o primeiro treino não pode dar aviso de carga
      const cg = semPlano(P, pl, N).flatMap(w => w.ts.filter(s => s.k !== 'meta').map(s => [iso(dn(s.n)), s.km * 10, s.km * 6]));
      o.ra = Math.max(...Array.from({length: 48}, (_, i) => { D = {...D, hoje: iso(dn(nd('2027-06-08') + 21 + i))}; D.cargas = cg.filter(x => x[0] <= D.hoje); return cargas().ra; }));
      D = guarda; DEMO = demo; return o; }''')
    ok(t['meia'] == ['l5 l5 l7', 'l5 l6 l9', 'f6:3x5 l6 l11', 'l5 l5 l8', 'f7:3x8 l6 l13', 'f7:2x12 l7 l16', 'l6 l6 t12', 'p8:3x2 l7 l18', 'p6:2x2 l5 l10', 'p5:2x1 l3 m21.0975'], f"plano da meia {t['meia']}")
    ok(not t['maus'], f"planos impossíveis: {len(t['maus'])} {t['maus'][:4]}")
    ok(t['feito'] == [5.2, 'mão', 7.4, False, False, False], f"treinos feitos {t['feito']}")
    ok([a[:14] for a in t['av']] == ['', 'A semana passa', 'A corrida long', '', ''], f"avisos {t['av']}")
    ok(t['ra'] <= 1.5, f"seguir o plano dá aviso de carga: {t['ra']}")
    print('  carga máxima a seguir o plano:', round(t['ra'], 2))


class Paginas:
    """Um Chromium e um servidor por parte do teste, para as partes correrem ao mesmo tempo."""

    def __init__(self):
        from playwright.sync_api import sync_playwright

        class H(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        self.srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(RAIZ)))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.pw = sync_playwright()

    def __enter__(self):
        pw = self.pw.__enter__()
        try:
            self.br = pw.chromium.launch()
        except Exception:  # noqa: BLE001
            self.br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
        return self.pagina

    def __exit__(self, *a):
        self.br.close()
        self.pw.__exit__(*a)
        self.srv.shutdown()

    def pagina(self, larg, tema='light', corpo=None, estado=200, ctx=None, movimento=False, hora=None, **k):
        ctx = ctx or self.br.new_context(viewport={'width': larg, 'height': 844}, color_scheme=tema, locale='pt-PT', timezone_id='Europe/Lisbon',
                                         reduced_motion='no-preference' if movimento else 'reduce', **k)
        pg = ctx.new_page()
        pg.set_default_timeout(8000)
        pg.on('pageerror', lambda e: ok(False, f'JS {larg}: {e}'))
        pg.route('**/fonts.g*/**', lambda r: r.abort())
        pg.route('**/raw.githubusercontent.com/**', lambda r: r.fulfill(status=estado, body=corpo or '', headers={'access-control-allow-origin': '*'}))
        if hora:
            pg.add_init_script(f"window.__REL_AGORA = '{hora}'")
        pg.goto(f'http://127.0.0.1:{self.srv.server_port}/relogio/index.html')
        return pg, ctx


def largura(pg, m):
    ok(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'passa da largura: {m}')
    mau = pg.evaluate("[...document.querySelectorAll('main *,#tira *')].filter(e => !e.closest('svg') && e.children.length === 0 && e.offsetParent && !e.classList.contains('so-leitor') && e.checkVisibility() && !(e.closest('details:not([open])') && !e.closest('summary')) && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline').map(e => e.className + ':' + e.textContent.slice(0, 30))")
    ok(not mau, f'texto cortado ({m}): {mau[:3]}')


def exemplo(pagina, larg, tema):
    """Todos os separadores com os dados inventados."""
    pg, ctx = pagina(larg, tema, estado=404)
    pg.get_by_text('Ainda não chegaram dados').wait_for()
    pg.screenshot(path=FOTOS / f'relogio-vazio-{larg}-{tema}.png')
    pg.click('[data-demo]')
    ok('inventados' in pg.inner_text('.faixa'), 'exemplo sem aviso')
    ok(pg.locator('.ind details').count() == 4, 'faltam os 4 números')
    largura(pg, f'Hoje {larg}')
    pg.screenshot(path=FOTOS / f'relogio-hoje-{larg}-{tema}.png', full_page=True)
    for s in pg.locator('main details > summary').all():
        s.click()
    largura(pg, f'Hoje aberto {larg}')
    pg.locator('.graf[data-g=bb]').hover()
    ok('·' in pg.inner_text('.graf[data-g=bb] .dica'), 'dica do gráfico')
    if larg == 390:
        pg.screenshot(path=FOTOS / f'relogio-hoje-aberto-{larg}-{tema}.png', full_page=True)
    pg.click('[data-sep=corridas]')
    ok(pg.locator('.cor').count() == 14, 'corridas do exemplo')
    largura(pg, f'Corridas {larg}')
    pg.locator('.cor > summary').first.click()
    largura(pg, f'Corrida aberta {larg}')
    pg.screenshot(path=FOTOS / f'relogio-corridas-{larg}-{tema}.png', full_page=True)
    for sep, cartoes in (('forma', 5), ('prova', 8), ('saude', 7)):
        pg.click(f'[data-sep={sep}]')
        ok(pg.locator('main .card').count() == cartoes, f'{sep}: cartões')
        largura(pg, f'{sep} {larg}')
        pg.screenshot(path=FOTOS / f'relogio-{sep}-{larg}-{tema}.png', full_page=True)
        for s in pg.locator('main details > summary').all():
            s.click()
        largura(pg, f'{sep} aberto {larg}')
        for g in pg.locator('.graf[data-g]').all():
            g.hover()
            ok('·' in g.locator('.dica').inner_text(), f'dica {sep}')
        ok(not pg.evaluate("/NaN|undefined|null|Infinity/.test(document.querySelector('main').innerHTML)"), f'NaN em {sep}')
    pg.click('[data-per="91"]')
    ok(pg.locator('#m-rep .dias tr').count() == 91, '3 meses')
    largura(pg, f'Saúde 3 meses {larg}')
    pg.click('[data-ir=m-stress]')
    pg.wait_for_timeout(700)
    ok(pg.evaluate("(b => b.top >= 0 && b.top < innerHeight)(document.querySelector('#m-stress').getBoundingClientRect())"), 'atalho para o Stress')
    # o corredor está no sítio certo do anel: começa em cima, a meio está em baixo e aos 100 fechou a volta
    q = pg.evaluate("[0, 25, 50, 75, 100].map(v => noAnel(v).map(Math.round))")
    ok(q == [[74, 12], [136, 74], [74, 136], [12, 74], [74, 12]], f'anel {q}')
    contas(pg)
    contas_bom(pg)
    contas_prova(pg)
    contas_plano(pg)
    contas_metodos(pg)
    pg.click('[data-sep=corridas]')
    ok(not pg.evaluate("/NaN|undefined|null|Infinity/.test(document.body.innerText + document.querySelector('main').innerHTML)"), 'NaN/undefined no ecrã')
    pg.click('[data-voltar]')
    pg.get_by_text('Ainda não chegaram dados').wait_for()
    ctx.close()


def real(pagina, ficheiro):
    """A app com o ficheiro cifrado: frase-passe, corrida, prova, plano, cópia sem rede."""
    # dados cifrados a sério
    corpo = ficheiro.read_text()
    pg, ctx = pagina(390, corpo=corpo)
    pg.fill('#fp', 'errada errada errada')
    pg.click('#abre')
    pg.get_by_text('Não abriu').wait_for()
    ok(pg.locator('.resp').count() == 0, 'abriu com a frase errada')
    pg.screenshot(path=FOTOS / 'relogio-frase-390.png')
    pg.fill('#fp', ' ' + FRASE + ' ')
    pg.click('#abre')
    pg.locator('#festa').wait_for()
    ok('A primeira corrida' in pg.inner_text('#festa') and '5,3 km' in pg.inner_text('#festa'), 'festa da primeira corrida')
    pg.click('[data-fecha]')
    pg.locator('.resp').wait_for()
    t = pg.inner_text('main')
    ok('Hoje podes puxar' in pg.inner_text('#titulo') and 'está nos 71' in pg.inner_text('#titulo') and 'acordaste, 85' in t and '84' in pg.inner_text('.ind') and 'Noite 6 de cerca de 21' in t, 'resposta com dados a sério: ' + pg.inner_text('#titulo') + pg.inner_text('.anel'))
    ok('das 23:40 às 07:25' in t and '7\u00a0654' in t, 'sono/passos')
    pg.wait_for_function("document.querySelector('#volta .nn').textContent === '71' && document.querySelector('#volta .feito').getAttribute('stroke-dasharray') === '71 200'", timeout=4000)   # o corredor acaba no valor de agora
    pg.screenshot(path=FOTOS / 'relogio-real-390.png', full_page=True)
    # a noite que ainda não chegou aparece sozinha, com a app aberta
    ok(pg.evaluate('faltaNoite()') is False, 'faltaNoite com a noite já cá')
    pg.evaluate("D.dias.forEach(d => { if (d.d === D.hoje) delete d.sono; }); mostra();")
    ok('ainda não chegou' in pg.inner_text('main') and pg.evaluate('faltaNoite()'), 'aviso de que falta a noite')
    pg.evaluate('reLe()')
    ok(pg.evaluate('faltaNoite()'), 'voltou a ler antes dos 5 minutos')
    pg.evaluate('LIDO = 0; reLe()')
    pg.wait_for_function("!faltaNoite() && !document.querySelector('main').innerText.includes('ainda não chegou')")
    ok('das 23:40 às 07:25' in pg.inner_text('main'), 'a noite não apareceu sozinha')
    pg.click('[data-sep=corridas]')
    pg.locator('.cor > summary').first.click()
    t = pg.inner_text('main')
    ok('5,30 km' in t and '5:00' in t and '88' in t, 'corrida')
    ok('1 atividade de outro desporto' in t, 'outras atividades')
    pg.screenshot(path=FOTOS / 'relogio-real-corrida-390.png', full_page=True)
    pg.click('[data-sep=forma]')
    t = pg.inner_text('header') + pg.inner_text('main')
    ok('Ainda estou a conhecer o teu treino' in t and '128 de carga' in t and '46,3' in t and '3 anos abaixo da tua idade, 34' in t, 'Forma com poucos dados')
    # se o VO2 máx. é bom: pergunta com quem comparar, e a escolha fica só neste aparelho
    ok('É bom ou não?' in t and pg.locator('#fvo2 .regua').count() == 0, 'perguntar com quem comparar')
    pg.locator('#fvo2').screenshot(path=FOTOS / 'relogio-vo2-pergunta.png')
    pg.click('[data-comp=h]')
    ok(pg.inner_text('#fvo2 .est') == 'Bom' and 'Faltam 2,0 para «Excelente»' in pg.inner_text('#fvo2') and pg.evaluate("localStorage.getItem('relogio-comp')") == '{"s":"h"}', 'VO2 máx. comparado: ' + pg.inner_text('#fvo2'))
    largura(pg, 'Forma com o VO2 máx. comparado')
    pg.locator('#fvo2').screenshot(path=FOTOS / 'relogio-vo2-390.png')
    pg.click('[data-sep=saude]')
    t = pg.inner_text('header') + pg.inner_text('main')
    ok('aprender o teu normal' in t and 'Já tenho 6 dias' in t and 'média de 6 dias' in t, 'Saúde com poucos dados')
    pg.screenshot(path=FOTOS / 'relogio-real-saude-390.png', full_page=True)
    # prova: escrever o objetivo, com erros pelo meio
    pg.click('[data-sep=prova]')
    largura(pg, 'formulário da prova')
    pg.screenshot(path=FOTOS / 'relogio-prova-form-390.png', full_page=True)
    pg.click('#fpr .cheio')
    ok('Escolhe um dia' in pg.inner_text('#perro'), 'aceitou sem data')
    pg.fill('#p-data', str(HOJE + timedelta(days=66)))
    pg.fill('#p-o1', '30')
    pg.click('#fpr .cheio')
    ok('não bate certo' in pg.inner_text('#perro'), 'aceitou meia maratona em 30 min')
    pg.fill('#p-o0', '1')
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    ok(pg.input_value('#p-o0') == '1', 'perdeu o que se estava a escrever')
    pg.click('#fpr .cheio')
    t = pg.inner_text('main')
    ok('4:15' in t and '1:30:00' in t and '21:19' in t, 'ritmo da prova')
    ok('Faltam 9 semanas e 3 dias' in pg.inner_text('#titulo'), 'contagem: ' + pg.inner_text('#titulo'))
    ok('46,3' in t and 'O teu melhor treino' in t, 'de onde vem')
    largura(pg, 'prova real')
    pg.screenshot(path=FOTOS / 'relogio-prova-real-390.png', full_page=True)
    # o plano: começo guardado, acertar os dias, marcar à mão e no separador Hoje
    guardado = 'JSON.parse(localStorage.getItem("relogio-plano"))'
    ini = pg.evaluate(guardado)['ini']
    ok(date.fromisoformat(ini).weekday() == 0 and abs((date.fromisoformat(ini) - HOJE).days) < 7, f'começo do plano {ini}')
    ok('supõe que corres à terça, quinta e domingo' in t and pg.locator('#pplano .treinos li').count() == 7, 'primeiro plano')
    ok(pg.is_checked('[value=misto]') and pg.locator('[data-ac]:visible').count() == 1 and pg.locator('.exs li').count() == 3, 'escolha do método')
    pg.fill('#pl-base', '99')
    pg.click('#fpl .cheio')
    ok('de 2 a 40' in pg.inner_text('#plerro'), 'aceitou 99 km')
    pg.fill('#pl-base', '9')
    for d in ('segunda', 'quarta', 'sábado'):
        pg.locator('.sd label', has=pg.locator(f'[aria-label={d}]')).click()
    ok('salto grande' in pg.inner_text('#pl-nd'), 'seis dias de repente')
    for d in ('terça', 'quinta', 'domingo'):
        pg.locator('.sd label', has=pg.locator(f'[aria-label={d}]')).click()
    pg.click('#fpl .cheio')
    ok('tem de ser um dos dias' in pg.inner_text('#plerro'), 'longa fora dos dias')
    pg.select_option('#pl-lg', '5')
    pg.click('#fpl .cheio')
    t = pg.inner_text('#pplano')
    ok('10 km, devagar' in t and pg.evaluate(guardado)['dias'] == [0, 2, 5] and pg.evaluate(guardado)['met'] == 'misto' and 'O teu método' in pg.inner_text('#pmetodo'), 'plano acertado')
    largura(pg, 'plano')
    pg.evaluate(f'(x => {{ x.ini = iso(soma(segunda(agora()), -14)); localStorage.setItem("relogio-plano", JSON.stringify(x)); mostra(); }})({guardado})')
    ok('Semana 3 de' in pg.inner_text('#pplano'), 'semana do plano')
    k = pg.evaluate("(() => { const P = prova(), a = plano(P), s = semPlano(P, a, nivel(P))[2].ts[0]; a.ini = iso(dn(nd(a.ini) - 7)); gravaPlano(a); mostra(); return s.n; })()")
    ok(k and pg.evaluate("plano(prova()).ini") < ini, 'começo mudado')
    pg.evaluate("(() => { const a = plano(prova()); a.dias = [0, 2, 5]; D.corridas = []; gravaPlano(a); mostra(); })()")   # sem corridas, a segunda já passou ou é hoje
    b = pg.locator('[data-feito]').first
    b.click()
    ok(pg.locator('[data-feito]').first.get_attribute('aria-pressed') == 'true' and len(pg.evaluate(guardado)['feitos']) == 1, 'marcar à mão')
    pg.locator('[data-feito]').first.click()
    ok(pg.locator('[data-feito]').first.get_attribute('aria-pressed') == 'false', 'desmarcar')
    pg.click('[data-sep=hoje]')
    ok(pg.locator('#ptreinoh').count() == 1, 'treino no Hoje')
    largura(pg, 'treino no Hoje')
    pg.click('#ptreinoh [data-sep=prova]')
    pg.click('[data-pedita]')
    ok(pg.input_value('#p-o1') == '30', 'formulário sem o objetivo')
    pg.select_option('#p-rd', '10000')
    pg.fill('#p-r1', '42')
    pg.fill('#p-rq', str(HOJE - timedelta(days=200)))
    pg.click('#fpr .cheio')
    t = pg.inner_text('main')
    ok('Está ao teu alcance' in t and 'já tem 7 meses' in t, 'com um tempo antigo')
    ok(not pg.evaluate("/NaN|undefined|null|Infinity/.test(document.querySelector('main').innerHTML)"), 'NaN na prova')
    pg.close()
    pg, _ = pagina(390, corpo=corpo, ctx=ctx)       # volta a abrir sozinha
    pg.locator('.resp').wait_for()
    ok(pg.evaluate("indexedDB.databases().then(async () => { const k = await cofre('get'); return k.extractable === false && !JSON.stringify(localStorage).includes('barco'); })"), 'chave copiável ou frase guardada')
    pg.close()
    pg, _ = pagina(390, estado=500, ctx=ctx)        # sem rede: a última cópia cifrada
    pg.locator('.resp').wait_for()
    pg.click('#def')
    pg.click('#sair')
    pg.get_by_text('Abre com a tua frase-passe').wait_for()
    ok(pg.evaluate("cofre('get').then(k => k === undefined && !localStorage.getItem('relogio-cifrado'))"), 'bloquear não apagou')


ECRA_MAU = "/NaN|undefined|null|Infinity/.test(document.body.innerText + document.querySelector('main').innerHTML + document.querySelector('#tira').innerHTML)"


def vivo_contas(pagina):
    """Céu, dias anteriores, como te sentes, rever, calendário, recordes, «e se» e festa: contas e cliques."""
    pg, ctx = pagina(360, estado=404, hora='2027-06-09T10:00:00')
    pg.click('[data-demo]')
    # sol: horas de Lisboa publicadas, com 15 minutos de folga
    s = pg.evaluate("['2026-12-25', '2026-06-21', '2027-03-20'].map(d => sol(new Date(d + 'T12:00')))")
    for (n, p), (n0, p0) in zip(s, ((472, 1040), (372, 1265), (399, 1125))):
        ok(abs(n - n0) < 15 and abs(p - p0) < 15, f'sol {n:.0f} {p:.0f} em vez de {n0} {p0}')
    ok(pg.evaluate("['03:00', '07:50', '12:00', '17:10', '21:00'].map(h => fase(new Date('2026-12-25T' + h))[0])") == ['noite', 'nascer', 'dia', 'por', 'noite'], 'fases do dia')
    # os 92 dias, um a um
    m = pg.evaluate("""() => { const h = D.hoje, o = []; for (const d of D.dias.map(x => x.d).slice(0, -1)) { DV = d; mostra();
        if (D.hoje !== h || !$('#sub').textContent.startsWith(SEM[dia(d).getDay()] + ', ' + curta(dia(d))) || document.querySelectorAll('#tira [aria-pressed=true]').length !== 1 || /Hoje|\\bhoje podes/.test($('#titulo').textContent + $('#txt').textContent) || /NaN|undefined|null|Infinity/.test($('#v').innerHTML)) o.push(d); } DV = null; mostra(); return o; }""")
    ok(not m, f'dias anteriores: {m[:4]}')
    ok(pg.inner_text('#onde') == 'Bom dia' and pg.locator('#tira button').count() == 92, 'topo de hoje')
    a_vista = "(b => b.left >= 0 && b.right <= innerWidth)(document.querySelector('#tira [aria-pressed=true]').getBoundingClientRect())"
    for dia in ('', '2027-05-01'):      # rodar o telemóvel não pode esconder o dia escolhido
        pg.evaluate(f"DV = '{dia}' || null; mostra(); $('#tira').dataset.k = ''; mostra()")
        for w in (844, 360):
            pg.set_viewport_size({'width': w, 'height': 700})
            pg.wait_for_function('LG === larg()')
            ok(pg.evaluate(a_vista), f'dia escolhido fora da vista ao rodar: {dia or "hoje"} {w}')
    pg.evaluate("DV = null; mostra()")
    pg.locator('#tira button').nth(88).click()
    ok('Estás a ver domingo, 6 jun' in pg.inner_text('main') and pg.inner_text('#onde') == 'Domingo', 'dia anterior')
    largura(pg, 'dia anterior 360')
    pg.get_by_text('Voltar a hoje').click()
    ok(pg.inner_text('#onde') == 'Bom dia', 'voltar a hoje')
    # a lista do dia: o relógio marca o que vê, o resto marca-se à mão e fica
    ok(pg.locator('#lista li').count() == 4 + pg.evaluate('+treinosPlano().some(x => x.n === hojeN())') and '8\u00a0500 passos' in pg.inner_text('#lista li > div'), 'lista do dia')
    antes = pg.inner_text('#lista .est')
    pg.click('[data-lista=agua]')
    ok(pg.get_attribute('[data-lista=agua]', 'aria-pressed') == 'true' and int(pg.inner_text('#lista .est')[0]) == int(antes[0]) + 1 and pg.evaluate("document.activeElement.dataset.lista") == 'agua', 'marcar na lista')
    pg.click('[data-lista=agua]')
    ok(pg.inner_text('#lista .est') == antes, 'desmarcar na lista')
    t = pg.evaluate("(() => { const g = D; D = {dias: ['07:00', '07:10', '06:50'].map(fim => ({sono: {fim}}))}; const o = [horaDeitar({precisa: 480}), horaDeitar({precisa: 400}), horaDeitar({}), horaDeitar(null)]; D = g; return o; })()")
    ok(t == ['22:45', '00:05', None, None], f'hora de deitar {t}')
    t = pg.evaluate("[...document.querySelectorAll('#hsem .mini i')].map(i => i.style.height)")
    ok(len(t) == 8 and '100%' in t and pg.inner_text('#hprova .gd').startswith(str(pg.evaluate("nd(prova().data) - hojeN()"))), f'esta semana e até à prova {t}')
    pg.locator('.ult .cobre').click()
    ok(pg.evaluate('SEP') == 'corridas' and pg.locator('.cor[open]').count() == 1, 'abrir a última corrida')
    pg.evaluate("ABERTOS.clear(); vai('hoje')")
    # as fases até à prova: somam as semanas do plano e o «hoje» está na fase certa
    t = pg.evaluate('''() => { const P = prova(), W = semPlano(P, plano(P), nivel(P)), e = document.createElement('div'); e.innerHTML = linhaTempo(W, P); const b = [...e.querySelectorAll('.lt i')];
      return [b.reduce((a, i) => a + +i.style.flexGrow, 0) === W.length, b.filter(i => i.className === 'agora').length, b[b.length - 1].className, parseFloat(e.querySelector('em').style.left) < 100]; }''')
    ok(t == [True, 1, 'meta-p', True], f'fases {t}')
    # como te sentes
    pg.click('[data-sinto="0"]')
    ok(pg.locator('[data-sinto="0"]').get_attribute('aria-pressed') == 'true' and 'vale mais o que sentes' in pg.inner_text('#sinto') and 'das últimas 8 respostas' in pg.inner_text('#sinto'), 'como te sentes')
    largura(pg, 'sentes 360')
    pg.click('[data-sinto="0"]')
    ok(pg.locator('#sinto [aria-pressed=true]').count() == 0, 'tirar a resposta')
    t = pg.evaluate("""() => { const P = prova(), N = nivel(P), W = [{ts: [{k: 'forte', b: [3, 5], km: 6, n: nd(D.hoje)}]}], R = ritmos(P, N), a = cartaoTreino(P, W, R).includes('aviso'); D.sinto[D.hoje] = 0; const b = cartaoTreino(P, W, R); delete D.sinto[D.hoje]; return [a, b.includes('Disseste que estás cansado')]; }""")
    ok(t == [False, True], f'treino duro e cansado {t}')
    # rever: o quilómetro 1 bate certo com a tabela, e nada rebenta em nenhuma corrida
    m = pg.evaluate("""() => { const o = []; SEP = 'corridas'; D.corridas.push({...D.corridas[0], id: 'semmapa', mapa: null}, {...D.corridas[0], id: 'semcoracao', serie: [], zonas: null, fc: null}, {...D.corridas[0], id: 'curta', dist: 700, tempo: 250, kms: [[700, 250, 140]]}, {...D.corridas[0], id: 'semnada', mapa: null, serie: [], kms: []});
      D.corridas.forEach(r => ABERTOS.add('r-' + r.id)); mostra(); document.querySelectorAll('.rv').forEach(rvFaz);
      document.querySelectorAll('.rv').forEach(e => { const r = D.corridas.find(x => x.id === e.dataset.rv), q = rvDados(r), n = k => (e.querySelector(`[data-n=${k}]`) || {}).textContent;
        if (n('t') !== mmss(r.tempo) || n('k') !== n1(r.dist / 1000, 2)) o.push(r.id + ' repouso');
        if (r.kms.length > 1) { rvPoe(e, 1000); if (n('t') !== mmss(r.kms[0][1]) || Math.abs(entre(q.C, 1, 0, entre(q.C, 0, 1, 2345)) - 2345) > .01) o.push(r.id + ' km 1 ' + n('t')); }
        for (const d of [0, 1, r.dist / 3, r.dist - 1, r.dist]) { rvPoe(e, d); if (/NaN|undefined|null|Infinity/.test(e.innerHTML)) o.push(r.id + ' ' + d); }
        if (q.M) { rvPoe(e, r.dist / 2); const v = [...e.querySelector('.rv-s').children].filter(p => p.style.visibility !== 'hidden').length / (q.M.length - 1); if (v < .35 || v > .65) o.push(r.id + ' meio ' + v); } });
      ok2 = document.querySelectorAll('.rv').length; D.corridas.splice(-4); ABERTOS.clear(); mostra(); return [o, ok2]; }""")
    ok(m == [[], 17], f'rever: {m}')
    # calendário
    vai = pg.evaluate("(() => { CM = null; mostra(); return [document.querySelectorAll('.cal i:not(.falta)').length, D.corridas.filter(r => r.ini.slice(0, 7) === '2027-06').length]; })()")
    ok(vai[0] == vai[1] > 0, f'corridas no calendário {vai}')
    pg.locator('.cal .falta').first.click()
    ok('Ver o plano' in pg.inner_text('#cal-d'), 'treino no calendário')
    largura(pg, 'calendário 360')
    n = 0
    while pg.locator('[data-mes]').nth(1).is_enabled() and n < 9:
        pg.locator('[data-mes]').nth(1).click()
        n += 1
    ok(n == 2 and 'Agosto' in pg.inner_text('.cal-t') and pg.locator('.cal [aria-label*="O dia da prova"]').count() == 1, f'mês da prova {n}')
    pg.evaluate("CM = null; mostra()")
    pg.locator('.cal [data-corrida]').last.click()
    ok(pg.locator('.cor[open]').count() == 1 and pg.locator('.cor[open] .rv-g').count() == 1, 'abrir a corrida pelo calendário')
    largura(pg, 'rever 360')
    pg.evaluate("ABERTOS.clear(); abreCorrida('ex2')")      # mais de uma hora: os quatro números têm de caber
    pg.locator('.cor[open] .rv-g').wait_for()
    largura(pg, 'rever uma corrida longa 360')
    pg.click('[data-vc=sem]')
    ok(pg.locator('#cresumo .barra').count() == 8, 'por semana')
    # sem corridas, só com o plano: o calendário começa na semana de hoje
    t = pg.evaluate("(() => { const c = D.corridas; D.corridas = []; VC = 'cal'; mostra(); const r = [document.querySelector('.cal .d span').textContent, document.querySelectorAll('.cal .falta').length > 1, document.querySelectorAll('.cal .hj').length]; D.corridas = c; mostra(); return r; })()")
    ok(t == ['7', True, 1], f'calendário sem corridas {t}')
    # recordes e novidades com casos conhecidos
    t = pg.evaluate("""() => { const g = D, K = (...a) => a.map(x => [1000, x, 150]), c = (d, k, id) => ({id: id || d, ini: d + 'T08:00', dist: k.reduce((a, x) => a + x[0], 0), tempo: k.reduce((a, x) => a + x[1], 0), kms: k, zonas: null});
      const o = {}, P = {dist: 21097.5, data: '2027-08-15', obj: 6300, ref: null}, pl = {dist: 21097.5, data: '2027-08-15', ini: '2027-05-31', base: 6, dias: [0, 1, 6], certo: true, feitos: {}};
      D = {hoje: '2027-06-09', dias: [], vo2: [], cargas: [], falhas: [], prova: P, plano: pl, corridas: [c('2027-06-08', K(400, 300, 310, 320, 330, 340).concat([[400, 90, 150]])), c('2027-06-05', K(360, 350, 340, 335, 345)), c('2027-06-01', K(350, 350)), c('2027-05-30', K(500, 400))]};
      o.rec = recordes().map(x => [x[1], x[2].t, x[2].antes]); o.meia = melhorEm(c('x', K(...Array(21).fill(300)).concat([[97.5, 30, 1]])), 21.0975); o.semmeia = melhorEm(c('x', K(...Array(21).fill(300))), 21.0975);
      o.nov = novidades().map(x => x.t); semPlano(P, pl, nivel(P))[0].ts.forEach(s => { pl.feitos[iso(dn(s.n))] = true; }); o.nov2 = novidades().map(x => x.id)[0]; D.corridas = D.corridas.slice(-1); D.corridas[0].ini = '2027-06-08T08:00'; o.pri = novidades()[0].id; D = g; return o; }""")
    ok(t['rec'] == [['1 km', 300, 335], ['5 km', 1600, 1730]], f"recordes {t['rec']}")
    ok(abs(t['meia'] - 6330) < .01 and t['semmeia'] is None, f"meia {t['meia']} {t['semmeia']}")
    ok(t['nov'] == ['Recorde: 1 km', 'Recorde: 5 km'] and t['nov2'] == 's-2027-05-31' and t['pri'] == 'primeira', f"novidades {t['nov']} {t['nov2']} {t['pri']}")
    # e se: em todas as distâncias o objetivo está na régua e o veredicto é o da Prova
    m = pg.evaluate("""() => { const g = D.prova, o = []; vai('prova'); for (const [d, , ] of DISTS) for (const q of [220, 298, 400]) for (const ref of [g.ref, null]) { D.prova = {...g, dist: d, obj: Math.round(d / 1000 * q) + 7, ref}; D.plano = null; mostra(); const e = $('#ese'), P = prova();
        if (+e.value !== P.obj || !$('[data-ese]').hidden) o.push([d, q, e.value]);
        for (const v of [e.min, e.max]) { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); if ($('#ese-v').textContent !== veredicto({...P, obj: +v}, nivel(P), nd(P.data) - nd(D.hoje))[0] || /NaN|Infinity|undefined/.test($('#pese').innerHTML)) o.push([d, q, v]); } }
      D.prova = g; D.plano = null; mostra(); return o; }""")
    ok(not m, f'e se: {m[:4]}')
    z = pg.evaluate("[...document.querySelectorAll('.ese-z i')].map(i => i.dataset.z)")
    ok(z == ['É cedo para esse tempo', 'É difícil, mas não impossível', 'Está ao teu alcance', 'Estás no caminho certo'], f'zonas {z}')
    pg.evaluate("(e => { e.value = 6600; e.dispatchEvent(new Event('input', {bubbles: true})); })($('#ese'))")
    ok('1\u00a0h\u00a050' in pg.inner_text('#ese-t') and '1\u00a0h\u00a045' in pg.inner_text('#presp'), 'a régua não pode mudar o objetivo sozinha')
    largura(pg, 'e se 360')
    pg.click('[data-ese]')
    ok('1\u00a0h\u00a050' in pg.inner_text('#presp') and pg.locator('[data-ese]').is_hidden(), 'passar a ser o objetivo')
    ok(not pg.evaluate(ECRA_MAU), 'NaN no fim')
    ctx.close()


def aspeto(pagina):
    """Claro, escuro e automático: a escolha manda no aparelho, fica guardada e é igual ao tema do sistema."""
    fundo = "[document.documentElement.dataset.cena, document.querySelector('meta[name=theme-color]').content, getComputedStyle(document.documentElement).colorScheme]"
    claro, escuro = ['dia', '#235CA9', 'light'], ['por', '#1B2546', 'dark']
    cores = {}
    for sistema, escolha, espera in (('light', None, claro), ('dark', None, escuro), ('light', 'escuro', escuro), ('dark', 'claro', claro)):
        pg, ctx = pagina(390, sistema, estado=404, hora='2026-12-26T12:30:00')
        ok(pg.locator('#def').is_visible() and pg.locator('#ajustes').is_hidden(), 'botão das definições no ecrã de entrada')
        if escolha:
            pg.click('#def')
            pg.click(f'[data-tema={escolha}]')
            ok(pg.locator('#sair').is_hidden(), 'bloquear sem dados abertos')
            pg.keyboard.press('Escape')
            ok(pg.locator('#ajustes').is_hidden() and pg.evaluate("document.activeElement.id") == 'def', 'Escape fecha as definições')
        ok(pg.evaluate(fundo) == espera, f'{sistema} {escolha}: {pg.evaluate(fundo)}')
        pg, _ = pagina(390, ctx=ctx, estado=404, hora='2026-12-26T12:30:00')
        ok(pg.evaluate(fundo) == espera, f'não ficou guardado: {sistema} {escolha}')
        pg.click('[data-demo]')
        pg.evaluate("document.activeElement.blur()")
        cores[sistema, escolha] = pg.evaluate('''() => ORD.concat('hoje').map(s => { vai(s); return [...document.querySelectorAll('body, body *')].filter(e => !e.closest('#ajustes')).map(e => { const c = getComputedStyle(e);
            return [e.tagName, c.color, c.backgroundColor, c.backgroundImage, c.fill, c.stroke, c.borderColor, c.boxShadow].join('|'); }); })''')
        ceu = pg.evaluate("document.querySelector('meta[name=theme-color]').content")
        ok(ceu == espera[1], f'cor do céu {sistema} {escolha} {ceu}')
        # a paisagem de cada hora: no claro é sempre de dia, no escuro nunca
        m = pg.evaluate("(() => { const a = window.__REL_AGORA, o = ['03:00', '07:50', '12:00', '17:10'].map(h => { window.__REL_AGORA = '2026-12-26T' + h; ceu(); return document.documentElement.dataset.cena; }); window.__REL_AGORA = a; ceu(); return o; })()")
        ok(m == (['dia', 'nascer', 'dia', 'por'] if espera is claro else ['noite', 'nascer', 'por', 'por']), f'paisagens {sistema} {escolha} {m}')
        ok(pg.evaluate("fetch(document.querySelector('#ceu b:last-child').style.getPropertyValue('--fx').slice(4, -1)).then(r => r.ok)"), 'a imagem da paisagem não existe')
        if escolha == 'escuro':       # mudar com a app aberta: o céu e o separador seguem
            pg.click('#def')
            ok(pg.locator('[data-tema=escuro]').get_attribute('aria-pressed') == 'true', 'escolha marcada')
            largura(pg, 'definições')
            pg.screenshot(path=FOTOS / 'relogio-definicoes-escuro.png')
            for s in ('hoje', 'forma'):       # o painel fica sempre por cima do que está por baixo
                pg.evaluate(f"vai('{s}')")
                pg.evaluate("ajustes(true)")
                ok(pg.evaluate("[...document.querySelectorAll('#ajustes button, #ajustes .nota')].filter(e => e.offsetParent).every(e => { const b = e.getBoundingClientRect(), x = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); return x && x.closest('#ajustes'); })"), f'definições tapadas: {s}')
                pg.screenshot(path=FOTOS / f'relogio-definicoes-{s}.png')
            pg.evaluate("vai('hoje')")
            pg.evaluate("ajustes(true)")
            pg.click('[data-tema=auto]')
            ok(pg.evaluate(fundo)[0] == claro[0] and pg.evaluate("document.querySelector('meta[name=theme-color]').content") == '#235CA9', 'voltar ao automático')
            pg.emulate_media(color_scheme='dark')
            pg.wait_for_function("document.documentElement.hasAttribute('data-escuro')")
            pg.click('#onde')
            ok(pg.locator('#ajustes').is_hidden() and pg.evaluate("localStorage.getItem('relogio-tema')") is None, 'fechar ao tocar fora')
        ctx.close()
    ok(sum(map(len, cores['light', None])) > 2000 and cores['light', None] != cores['dark', None], 'a comparação das cores não está a ver nada')
    ok(cores['light', None] == cores['dark', 'claro'], 'o claro escolhido não é igual ao claro do aparelho')
    ok(cores['dark', None] == cores['light', 'escuro'], 'o escuro escolhido não é igual ao escuro do aparelho')


def leitura(pagina, tema, hora):
    """Lê-se tudo sobre o vidro: contraste de cada letra contra o que está mesmo por trás (fotografia sem as letras)."""
    pg, ctx = pagina(390, tema, estado=404, hora=f'2026-12-26T{hora}:00')
    pg.click('[data-demo]')
    lum = lambda a: (lambda c: np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4))(np.asarray(a, float) / 255) @ [.2126, .7152, .0722]
    n, mau = 0, {}
    for sep in ('hoje', 'corridas', 'forma', 'saude', 'prova'):
        pg.evaluate(f"vai('{sep}')")
        for y in range(0, min(pg.evaluate('document.documentElement.scrollHeight'), 3700), 610):
            pg.evaluate(f'scrollTo(0, {y})')
            ts = pg.evaluate("""() => { const o = [], w = document.createTreeWalker(document.body, 4), f = document.querySelector('#nav').getBoundingClientRect().top; let t; while (t = w.nextNode()) { const e = t.parentElement; if (!t.data.trim() || e.closest('#nav,script,.so-leitor,[disabled],#ajustes,.fora') || !e.checkVisibility()) continue;
              const r = document.createRange(), g = getComputedStyle(e); r.selectNodeContents(t); if (e.closest('#sub i,.fx i')) continue; for (const b of r.getClientRects()) if (b.width > 3 && b.top > 2 && b.bottom < f - 4 && b.left >= 0 && b.right <= innerWidth) o.push([b.left, b.top, b.width, b.height, e.closest('svg') ? g.fill : g.color, parseFloat(g.fontSize), +g.fontWeight, t.data.trim().slice(0, 28)]); } return o; }""")
            pg.evaluate("document.head.insertAdjacentHTML('beforeend', '<style id=sl>*{color:transparent!important;text-shadow:none!important}text{fill:transparent!important}</style>')")
            im = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
            pg.evaluate("document.querySelector('#sl').remove()")
            for x, yy, w, h, cor, fs, fw, tx in ts:
                c, f = lum([float(v) for v in re.findall(r'[\d.]+', cor)[:3]]), np.percentile(lum(im[int(yy):int(yy + h) + 1, int(x):int(x + w) + 1].reshape(-1, 3)), [8, 92])
                r, n = min((max(c, v) + .05) / (min(c, v) + .05) for v in f), n + 1
                if r < (3 if fs >= 24 or fs >= 18.6 and fw >= 600 else 4.5):
                    mau[sep, tx] = round(float(r), 2)
    ok(n > 600, f'leitura: só {n} textos')
    ok(not mau, f'difícil de ler ({tema}, {hora}): {list(mau.items())[:4]}')
    ctx.close()


def vivo_movimento(pagina):
    """Com movimento e toque: rever a tocar, arrastar, deslizar entre separadores, festa."""
    pg, ctx = pagina(390, estado=404, movimento=True, has_touch=True, is_mobile=True)
    pg.click('[data-demo]')
    ok(pg.evaluate("document.querySelector('#v').classList.contains('entra')"), 'sem entrada')
    pg.wait_for_function("!document.querySelector('#v').classList.contains('entra')")
    ok(pg.text_content('#volta .nn') == str(pg.evaluate("$('#volta').dataset.v")) and pg.inner_text('.ind .val').startswith(str(pg.evaluate('diaDe(D.hoje).sono.nota'))), 'os números não chegaram ao fim')
    toque = ctx.new_cdp_session(pg)

    def desliza(x0, y0, x1, y1, passos=6):
        toque.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y0}]})
        for i in range(1, passos + 1):
            toque.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / passos, 'y': y0 + (y1 - y0) * i / passos}]})
        toque.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        pg.wait_for_timeout(60)
        return pg.evaluate('SEP')
    ok(desliza(100, 400, 320, 400) == 'hoje', 'deslizou para fora')
    ok(desliza(300, 400, 280, 150) == 'hoje', 'subir a página mudou de separador')
    pg.evaluate('scrollTo(0, 0)')
    ok(desliza(320, 440, 120, 450) == 'corridas', 'deslizar para a esquerda')
    ok(desliza(100, 300, 320, 300) == 'hoje', 'deslizar para a direita')
    pg.evaluate("document.querySelector('.graf').scrollIntoView({block: 'center', behavior: 'instant'})")
    y = pg.evaluate("(b => b.top + b.height / 2)(document.querySelector('.graf').getBoundingClientRect())")
    ok(desliza(320, y, 100, y) == 'hoje', 'o dedo no gráfico mudou de separador')
    ok(pg.evaluate("$('#v').style.transform") == '', 'ecrã torto depois de deslizar')
    # rever
    pg.evaluate("abreCorrida('ex2')")
    pg.locator('.rv-g').wait_for()
    pg.wait_for_timeout(700)
    pg.click('.rv-p')
    pg.wait_for_function("+document.querySelector('.cor[open] .rv').dataset.d > 200")
    a = pg.evaluate("+document.querySelector('.cor[open] .rv').dataset.d")
    pg.click('.rv-p')
    b = pg.evaluate("document.querySelector('.cor[open] .rv').dataset.d")
    pg.wait_for_timeout(120)
    ok(a <= float(b) < 9000 and pg.evaluate("document.querySelector('.cor[open] .rv').dataset.d") == b, f'parar a corrida {a} {b}')
    q = pg.locator('.rv-g').bounding_box()
    desliza(q['x'] + 10, q['y'] + 20, q['x'] + q['width'] * .5, q['y'] + 22)
    d = pg.evaluate("+document.querySelector('.cor[open] .rv').dataset.d / 10300")
    ok(abs(d - .5) < .03 and pg.evaluate('SEP') == 'corridas', f'arrastar na corrida {d}')
    pg.focus('.rv-g')
    pg.keyboard.press('ArrowRight')
    ok(abs(pg.evaluate("+document.querySelector('.cor[open] .rv').dataset.d / 10300") - d - .025) < .001 and 'por km' in pg.get_attribute('.rv-g', 'aria-valuetext'), 'setas na corrida')
    pg.evaluate("rvPoe(document.querySelector('.cor[open] .rv'), 9900)")
    pg.click('.rv-p')
    pg.wait_for_function("document.querySelector('.cor[open] .rv').dataset.d === ''")
    ok(pg.get_attribute('.rv-p', 'aria-label') == 'Rever a corrida', 'fim da corrida')
    # festa: marcar o último treino da semana
    pg.evaluate("(() => { D.corridas = []; const h = hojeN(), s = segN(h) - 7; D.plano = {dist: D.prova.dist, data: D.prova.data, ini: iso(dn(s)), base: 8, dias: [1, 3, 6], certo: true, feitos: {}}; D.festa = []; const T = semPlano(prova(), D.plano, nivel(prova()))[0].ts; T.slice(1).forEach(x => { D.plano.feitos[iso(dn(x.n))] = true; }); vai('prova'); window.__falta = iso(dn(T[0].n)); })()")
    pg.wait_for_timeout(500)
    ok(pg.locator('#festa').count() == 0, 'festa antes do tempo')
    pg.evaluate("(() => { D.plano.feitos[window.__falta] = true; mostra(); })()")
    pg.locator('#festa').wait_for()
    pg.wait_for_timeout(1200)
    ok('Semana 1 completa' in pg.inner_text('#festa') and '3 treinos' in pg.inner_text('#festa'), 'festa da semana')
    pg.screenshot(path=FOTOS / 'relogio-festa-390.png')
    pg.click('[data-fecha]')
    pg.evaluate('mostra()')
    pg.wait_for_timeout(500)
    ok(pg.locator('#festa').count() == 0, 'festa repetida')
    ok(pg.get_attribute('.mds', 'aria-label').startswith('1 de '), 'semanas completas')
    ctx.close()


def parte(f, *a):
    try:
        with Paginas() as pagina:
            f(pagina, *a)
    except Exception as e:  # noqa: BLE001
        ok(False, f'{f.__name__} {a[:2]}: {type(e).__name__} {str(e)[:400]} (linha {[x.lineno for x in traceback.extract_tb(e.__traceback__) if x.filename == __file__][-1:]})')


if __name__ == '__main__':
    FOTOS.mkdir(exist_ok=True)
    ficheiro = recolha()
    P = [(vivo_movimento,), (vivo_contas,), (aspeto,), (editar, 390, 'light'), (editar, 360, 'dark'), (editar, 1280, 'light'), (leitura, 'light', '12:00'), (leitura, 'light', '07:50'), (leitura, 'light', '17:10'), (leitura, 'dark', '12:00'), (leitura, 'dark', '22:00'), (real, ficheiro)] + [(exemplo, larg, tema) for larg in (390, 1280) for tema in ('light', 'dark')]
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        list(ex.map(lambda x: parte(*x), P))
    print('ERRORS', len(ERR))
    sys.exit(bool(ERR))

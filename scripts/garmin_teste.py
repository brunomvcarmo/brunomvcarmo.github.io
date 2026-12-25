"""Teste da ligação à Garmin (API pessoal oficial, só leitura).

Os registos das Actions deste repositório são PÚBLICOS: este teste só escreve
o nome de cada consulta, se respondeu e os NOMES dos campos que vieram.
Nunca escreve valores, datas, quantidades, mensagens de erro da Garmin nem a chave.
"""
import io
import os
import re
import sys
import zipfile
from datetime import date, timedelta

CAMPO = re.compile(r'^[A-Za-z][A-Za-z_]{1,48}[A-Za-z0-9]?$')  # deixa de fora chaves que sejam datas ou ids


def vazio(v):
    return v is None or v == [] or v == {} or v == ''


def campos(v, pref='', nivel=0, out=None):
    """Nomes dos campos (até 3 níveis); «-» à frente = veio vazio."""
    out = {} if out is None else out
    if isinstance(v, list):
        for x in v[:40]:
            campos(x, pref, nivel, out)
    elif isinstance(v, dict):
        for k, x in v.items():
            nome = pref + (k if CAMPO.match(str(k)) else '*')
            out[nome] = out.get(nome, False) or not vazio(x)
            if nivel < 2 and isinstance(x, (dict, list)):
                campos(x, nome + '.', nivel + 1, out)
    return out


def erro(e):
    """Só o tipo de erro e o código HTTP: o texto pode trazer dados."""
    cod = getattr(e, 'status_code', None)
    return type(e).__name__ + (f' (HTTP {cod})' if cod else '')


def correr(cliente, hoje):
    ontem, ini = hoje - timedelta(days=1), hoje - timedelta(days=13)
    consultas = [
        ('resumo do dia', lambda: cliente.get_daily_summaries(ini, hoje)),
        ('passos', lambda: cliente.get_daily_steps(ini, hoje)),
        ('stress', lambda: cliente.get_daily_stress(ini, hoje)),
        ('body battery', lambda: cliente.get_daily_body_battery(ini, hoje)),
        ('ritmo cardíaco', lambda: cliente.get_daily_heart_rate(ontem)),
        ('sono (noite)', lambda: cliente.get_daily_sleep(hoje)),
        ('sono (resumos)', lambda: cliente.get_daily_sleep_summaries(ini, hoje)),
        ('vfc (noite)', lambda: cliente.get_daily_hrv(hoje)),
        ('vfc (resumos)', lambda: cliente.get_daily_hrv_summaries(ini, hoje)),
        ('oxigénio', lambda: cliente.get_daily_spo2(ontem)),
        ('vo2 máx', lambda: cliente.get_daily_vo2_max(ini, hoje)),
        ('idade física', lambda: cliente.get_fitness_age(hoje)),
        ('zonas de ritmo cardíaco', lambda: cliente.get_heart_rate_zones()),
        ('atividade do dia a dia', lambda: cliente.get_wellness_activity_summaries(ini, hoje)),
    ]
    ok = falhas = 0

    def tenta(nome, f):
        nonlocal ok, falhas
        try:
            r = f()
        except Exception as e:  # noqa: BLE001 - nunca deixar sair o texto do erro
            falhas += 1
            print(f'✗ {nome}: {erro(e)}')
            return None
        ok += 1
        c = campos(r)
        print(f"✓ {nome}: {'sem dados ainda' if vazio(r) else 'com dados'}")
        if c:
            print('    ' + ', '.join(('' if cheio else '-') + n for n, cheio in sorted(c.items())))
        return r

    for nome, f in consultas:
        tenta(nome, f)

    lista = tenta('lista de atividades', lambda: cliente.search_activities(limit=5))
    if isinstance(lista, dict):
        lista = next((x for x in lista.values() if isinstance(x, list)), [])
    aid = next((a['activityId'] for a in lista or [] if isinstance(a, dict) and a.get('activityId')), None)
    if aid is None:
        print('– detalhe e ficheiro da atividade: sem atividades para testar')
    else:
        tenta('detalhe da atividade', lambda: cliente.get_activity(aid))
        try:
            z = zipfile.ZipFile(io.BytesIO(cliente.download_activity(aid)))
            tipos = sorted({n.rsplit('.', 1)[-1].lower()[:5] for n in z.namelist()})
            ok += 1
            print('✓ ficheiro da atividade:', ', '.join(tipos))
        except Exception as e:  # noqa: BLE001
            falhas += 1
            print(f'✗ ficheiro da atividade: {erro(e)}')
    return ok, falhas


def main():
    chave = os.environ.get('GARMIN_PERSONAL_API_KEY', '').strip()
    if not chave:
        print('ERRO: o segredo GARMIN_PERSONAL_API_KEY não existe ou está vazio.')
        return 1
    from garmin_personal_api import GarminPersonalApiClient, PersonalApiAuthenticator
    try:
        with PersonalApiAuthenticator() as a:
            token = a.obtain_token(chave).access_token
    except Exception as e:  # noqa: BLE001
        print('ERRO: a Garmin não aceitou a chave ou o pedido:', erro(e))
        return 1
    print('✓ chave aceite pela Garmin')
    with GarminPersonalApiClient(token) as c:
        ok, falhas = correr(c, date.today())
    print(f'RESUMO: {ok} consultas responderam, {falhas} falharam')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())

"""J17, atualização de 24 dez 2026 (véspera de Natal): notícias, lesões, opiniões, leitura própria e frases. Uso: python3 _build/patches/research_j17b.py"""
import json, re
from pathlib import Path
B = Path(__file__).resolve().parents[1]; R = B / 'research'
load = lambda n: json.load(open(R / n, encoding='utf-8'))
def save(n, d, ind=1): open(R / n, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=ind) + '\n')
HOJE = '2026-12-24'; XP = 'https://fplcopilot.com/expected-points'
CITY = 'https://thefalse9.com/2026/12/haaland-rest-maresca-impossible-every-game-newcastle-everton-23-december.html'
MAT = 'https://www.espn.co.uk/football/story/_/id/50871890/crystal-palace-jean-philippe-mateta-thomas-frank'
LFC = 'https://www.liverpoolfc.com/news/andoni-iraola-press-conference-hull-city-premier-league'
ARS = 'https://sports.yahoo.com/soccer/articles/mikel-arteta-provides-fresh-bukayo-075000887.html'
CFC = 'https://www.chelseafc.com/en/news/article/xabi-alonso-confirms-chelsea-team-news-for-coventry'
AVL = 'https://www.rotowire.com/soccer/article/aston-villa-vs-leeds-prediction-predicted-lineups-team-news-152949'
IPS = 'https://www.itv.com/news/anglia/2026-12-21/ipswich-town-sack-manager-gary-oneil-after-six-months-in-charge'

# ---------- opiniões: o FPL Copilot passou o Bruno Fernandes para a frente do Haaland ----------
e, pt = load('expert.json'), load('expert_pt.json')
for s in e['sources']:
    if s['key'] == 'copilot_captain17': s.update(url=XP, page_date=HOJE)
for r in e['captain_rankings']:
    if r['source'] == 'copilot_captain17': r['order'] = ['Bruno Borges Fernandes', 'Erling Haaland', 'Florian Wirtz', 'Cole Palmer']
N = {411: ('Second captain option: 6.2 xPts at Newcastle', '2.ª opção para capitão: ≈6.2 pts esperados em Newcastle'),
     426: ('Best captain for GW17: 6.4 xPts', 'O melhor capitão da J17: ≈6.4 pts esperados em casa com o Forest'),
     366: ('5.7 xPts at Hull', '≈5.7 pts esperados em Hull: 3.ª opção para capitão')}
assert len(pt) == len(e['mentions'])
for i, m in enumerate(e['mentions']):
    if m['source'] == 'copilot_captain17' and m['id'] in N: m['note'], pt[i] = N[m['id']]
save('expert.json', e); save('expert_pt.json', pt)

# ---------- lesões ----------
j = load('injuries.json'); M = j['manual']
M['223'].update(summary_pt='Coxa (20 dez, em Sunderland). O Frank confirmou que fica fora «algumas semanas»; a imprensa fala em cerca de um mês.', source=MAT, source_date='2026-12-23', researched=HOJE,
                timeline=dict(min_days=21, max_days=42, back_date_earliest='2027-01-13', back_date_latest='2027-02-03', from_manager=False))
M['356'].update(summary_pt='Joelho: na quarta-feira ainda não tinha treinado com a equipa. O Iraola não o excluiu para o Hull (sábado), mas a FPL só dá 25%.', source=LFC, source_date='2026-12-23', researched=HOJE)
M['12'].update(summary_pt='Quadríceps (21 out). O Arteta: «ainda não» treina com o grupo. A FPL aponta agora para 30 de dezembro (J18).', source=ARS, source_date='2026-12-24', researched=HOJE,
               timeline=dict(min_days=6, max_days=14, back_date_earliest='2026-12-30', back_date_latest='2027-01-07', from_manager=False))
M['142'].update(summary_pt='Joelho (operado em outubro). O Alonso diz que deve voltar «provavelmente depois das festas».', source=CFC, source_date='2026-12-23', researched=HOJE,
                timeline=dict(min_days=9, max_days=21, back_date_earliest='2027-01-02', back_date_latest='2027-01-14', from_manager=True))
save('injuries.json', j)

# ---------- notícias ----------
n = load('noticias.json'); n['updated'] = HOJE
fora = ('Mateta saiu', 'Palmer começou', 'Alysson: dois', 'Capitão: Haaland', 'Van Dijk perto', 'Saka: o Arteta')
L = [x for x in n['items'] if not x['t'].startswith(fora)]
def nt(d, tag, imp, t, x, ids, src, url): return dict(d=d, tag=tag, imp=imp, t=t, x=x, ids=ids, src=src, url=url)
novas = [
 nt('2026-12-23', 'treinador', 3, 'Haaland vai ser poupado, mas o Maresca não diz quando', 'O treinador do City disse que é «impossível» o Haaland fazer todos os jogos das festas e que «não sabe quando» o vai poupar. Foi titular nos 16 jogos da época e os onzes prováveis para Newcastle (sábado, 20:00) continuam a tê-lo de início. O jogo com o Everton, na terça (J18), também é falado para o descanso.', [411], 'The False 9', CITY),
 nt(HOJE, 'mercado', 3, 'Capitão: Haaland e Bruno Fernandes quase empatados', 'O FPL Copilot pôs hoje o Bruno Fernandes (recebe o Forest no domingo) à frente: ≈6.4 contra ≈6.2 do Haaland. O Statz e o FPL Dave mantêm o Haaland. Cerca de 79% dos treinadores têm o Haaland, por isso não o pôr a capitão é um risco.', [411, 426], 'FPL Copilot', XP),
 nt('2026-12-23', 'lesao', 3, 'Mateta fora «algumas semanas»', 'O Thomas Frank confirmou a lesão na coxa e a FPL já o dá como lesionado, sem data de regresso. Está no plantel do Marco. O Chilwell também não joga contra o Arsenal.', [223], 'ESPN', MAT),
 nt(HOJE, 'treinador', 2, 'Alysson já aparece no onze provável do Villa', 'Depois dos dois golos ao Chelsea, o RotoWire e outros sites põem-no a titular contra o Leeds (sábado, 12:30), no onze sem o João Gomes, que está castigado. O Emery não confirmou. Tem 4 amarelos: mais um dá um jogo de castigo.', [52], 'RotoWire', AVL),
 nt('2026-12-23', 'treinador', 2, 'Palmer no onze provável para Coventry', 'Começou no banco contra o Villa por estar constipado, mas os onzes prováveis de domingo já o têm a titular. O João Pedro só se decide no sábado. O Colwill está castigado e o Reece James e o Hato só voltam depois das festas.', [154], 'Chelsea FC', CFC),
 nt('2026-12-23', 'lesao', 2, 'Liverpool: Van Dijk ainda não treina', 'O Iraola disse na quarta-feira que o Van Dijk ainda não tinha treinado com a equipa. O Araujo está castigado, o Gravenberch não deve recuperar e o Szoboszlai esteve doente.', [356, 579, 368], 'Liverpool FC', LFC),
 nt(HOJE, 'lesao', 2, 'Saka ainda fora dos treinos', 'O Arteta respondeu «ainda não» quando lhe perguntaram se o Saka já treina. A FPL adiou o regresso para 30 de dezembro, por isso deve falhar o Palace.', [12], 'Yahoo Sports', ARS),
 nt('2026-12-21', 'treinador', 1, 'Ipswich despediu o Gary O\'Neil', 'O penúltimo classificado mudou de treinador depois do 0-4 em Brighton, o 10.º jogo seguido sem ganhar. Recebe o Brentford do Igor Thiago no sábado.', [106], 'ITV', IPS),
]
n['items'] = L[:1] + novas[:3] + L[1:2] + novas[3:] + L[2:]
save('noticias.json', n)

# ---------- frases à mão ----------
q = load('notas_jornada.json')
q['risco'][0].update(note='vai a Newcastle (sábado, 20:00) e marcou nos últimos cinco jogos. O Maresca quer poupá-lo nas festas, mas não disse em que jogo; os onzes prováveis têm-no a titular. ≈6.2 no FPL Copilot.')
q['risco'][1].update(note='recebe o Forest no domingo; 15 pts na J16 no campo do Arsenal. O FPL Copilot (≈6.4) e o Beat FPL põem-no à frente do Haaland. Nenhum dos dois o tem.')
q['risco'][2].update(note='vai a Hull (sábado, 17:30); 3.º no FPL Copilot (≈5.7). Está nos dois plantéis.')
q['bruno'].update(capitao='O Maresca quer poupar o Haaland num dos jogos das festas, mas não disse qual; os onzes prováveis têm-no a titular em Newcastle. Vê as notícias antes do deadline.',
                  onze='O Alysson fez 15 pts no teu banco na J16 e já aparece no onze provável do Villa; o Calafiori continua fora do do Arsenal.')
q['marco'].update(capitao='O Maresca quer poupar o Haaland num dos jogos das festas, mas não disse qual; os onzes prováveis têm-no a titular em Newcastle.',
                  vigiar='o <b>Mateta</b> (lesionado na coxa: fora «algumas semanas») e o <b>Haaland</b> (o treinador quer poupá-lo num dos jogos das festas, sem dizer qual).')
save('notas_jornada.json', q)

# ---------- leitura própria ----------
f = B / 'pool' / 'model25.py'; s = f.read_text(encoding='utf-8'); a = s.index('READING = {'); b = s.index('# ---- V27 (15 out)')
s = s[:a] + """READING = {
    'Erling Haaland': (0.95, 'o Maresca disse que o vai poupar num dos jogos das festas, «não sei quando»; os onzes prováveis (24 dez) têm-no a titular em Newcastle.'),
    'Alysson Edward Franco da Rocha dos Santos': (0.9, '45, 15 e 72 minutos nas J14-J16 (API oficial), mas 2 golos ao Chelsea e já no onze provável do RotoWire (24 dez).'),
    'Riccardo Calafiori': (0.65, '60, 70 e 0 minutos nas J14-J16 (API oficial): ficou no banco contra o United e o onze provável (24 dez) continua a trazer o Hincapié.'),
    'Martin Dubravka': (0.05, '2.º guarda-redes: só joga se o titular falhar.'),
}
READ_KIND = {'Martin Dubravka': 'role', 'Alysson Edward Franco da Rocha dos Santos': 'role', 'Riccardo Calafiori': 'role'}
""" + s[b:]
f.write_text(s, encoding='utf-8', newline='\n')
print('J17: pesquisa de 24 dez escrita;', len(n['items']), 'notícias')

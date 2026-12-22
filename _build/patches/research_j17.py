"""J17 (22 dez 2026): ficheiros de pesquisa feitos à mão (taças, opiniões, lesões, notícias). Uso: python3 _build/patches/research_j17.py"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / 'research'
load = lambda n: json.load(open(R / n, encoding='utf-8'))
def save(n, d, ind=1): open(R / n, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=ind) + '\n')
HOJE = '2026-12-22'
CC, CT = 'https://fplcopilot.com/blog/fpl-captain-gw17', 'https://fplcopilot.com/blog/fpl-transfers-gw17'
DAVE, BEAT, STATZ = 'https://www.fpldave.com/gameweek/17', 'https://www.beatfpl.com/guides/fpl-gw17-guide-26-27', 'https://statz.ai/fpl/gameweek/17'
ALLA = 'https://allaboutfpl.com/2026/12/fpl-gameweek-17-transfer-tips-players-to-buy-avoid-sell-hold/'
HUB = 'https://www.fantasyfootballhub.co.uk/articles/fantasy-premier-league-ultimate-guide-fpl-tips'
WIKI = 'https://en.wikipedia.org/wiki/2026%E2%80%9327_EFL_Cup'
ROTO = 'https://www.rotowire.com/soccer/article/premier-league-injuries-latest-injury-news-updates-suspensions-128516'

# ---------- taças: quartos da Taça da Liga jogados, meias sorteadas ----------
c = load('cups.json'); e = c['competitions']['eflcup']
c['updated'] = HOJE
e['pl_in'] = [8, 9, 14, 15]
e['ties']['SF'] = [[9, 15], [14, 8]]
e['results']['QF'] = ['Man City 5-0 Bradford City', 'Crystal Palace 1-0 Sunderland', 'Liverpool 4-2 Bournemouth', 'Fleetwood Town 0-4 Everton']
d = 'Meias-finais a duas mãos: Everton-Man City e Liverpool-Crystal Palace (semanas de 11 jan e 1 fev).'
if d not in e['draws']: e['draws'].append(d)
if WIKI not in e['sources']: e['sources'].append(WIKI)
save('cups.json', c)

# ---------- opiniões dos sites ----------
M = [  # fonte, id, nome, posição, nota (en), nota (pt)
 ('copilot_captain17', 411, 'Erling Haaland', 'captain', 'Best captain for GW17: 6.7 xPts at Newcastle', 'O melhor capitão da J17: ≈6.7 pts esperados em Newcastle'),
 ('fpldave_gw17', 411, 'Erling Haaland', 'captain', 'Captain pick, 5.7 projected points', 'Capitão: ≈5.7 pts previstos'),
 ('statz_gw17', 411, 'Erling Haaland', 'captain', 'Top captain, 6.1 projected points', 'Capitão: ≈6.1 pts previstos'),
 ('beatfpl_gw17', 426, 'Bruno Borges Fernandes', 'captain', '6.3 at home to Forest, just ahead of Haaland (6.0)', 'Capitão: ≈6.3 em casa com o Forest, à frente do Haaland (≈6.0)'),
 ('copilot_captain17', 426, 'Bruno Borges Fernandes', 'captain', 'Second captain option: 6.2 xPts', '2.ª opção para capitão: ≈6.2 pts esperados'),
 ('copilot_captain17', 366, 'Florian Wirtz', 'start', '5.8 xPts at Hull', '≈5.8 pts esperados em Hull: 3.ª opção para capitão'),
 ('copilot_captain17', 106, 'Igor Thiago Nascimento Rodrigues', 'captain', 'Differential captain: 5.7 xPts, 8.8% owned', 'Capitão diferencial: ≈5.7 pts esperados e só 8.8% de posse'),
 ('allaboutfpl_gw17', 106, 'Igor Thiago Nascimento Rodrigues', 'buy', 'Buy: fixtures and goal threat', 'Comprar: bom calendário e perigo de golo'),
 ('copilot_transfers17', 367, 'Cody Gakpo', 'buy', '5.4 xPts, best midfielders to buy', 'Dos melhores médios para comprar: ≈5.4 pts esperados'),
 ('copilot_transfers17', 124, 'Pascal Groß', 'buy', '5.4 xPts, best midfielders to buy', 'Dos melhores médios para comprar: ≈5.4 pts esperados'),
 ('copilot_transfers17', 40, 'Morgan Rogers', 'buy', '5.1 xPts, best midfielders to buy', 'Dos melhores médios para comprar: ≈5.1 pts esperados'),
 ('copilot_transfers17', 230, 'Jarrad Branthwaite', 'buy', '5.2 xPts v Sunderland, 2.3% owned', 'O melhor defesa da J17: ≈5.2 em casa com o Sunderland'),
 ('copilot_transfers17', 229, 'James Tarkowski', 'buy', '5.0 xPts v Sunderland', 'Dos melhores defesas para comprar: ≈5.0 pts esperados'),
 ('copilot_transfers17', 115, 'Maxim De Cuyper', 'buy', '5.0 xPts, best defenders to buy', 'Dos melhores defesas para comprar: ≈5.0 pts esperados'),
 ('copilot_transfers17', 226, 'Jordan Pickford', 'buy', 'Best goalkeeper: 4.0 xPts', 'O melhor guarda-redes da J17: ≈4.0 pts esperados'),
 ('copilot_transfers17', 598, 'Nico Elvedi', 'buy', 'Value: 4.9 xPts per £m over six GWs', 'Dos que mais rendem por milhão nas próximas seis jornadas'),
 ('hub_gw17', 379, 'Alexander Isak', 'avoid', 'Sell: form has dipped, blanking', 'Vender: jogos seguidos sem golos nem assistências'),
]
assert all(' ' in m[2] for m in M)
src = [('copilot_captain17', CC, HOJE), ('copilot_transfers17', CT, HOJE), ('fpldave_gw17', DAVE, HOJE), ('beatfpl_gw17', BEAT, HOJE), ('statz_gw17', STATZ, HOJE), ('allaboutfpl_gw17', ALLA, HOJE), ('hub_gw17', HUB, HOJE)]
x = load('expert.json')
x['sources'] = [dict(key=k, url=u, page_date=dt) for k, u, dt in src]
x['captain_rankings'] = [dict(source='copilot_captain17', order=['Erling Haaland', 'Bruno Borges Fernandes', 'Florian Wirtz', 'Igor Thiago Nascimento Rodrigues']),
                         dict(source='beatfpl_gw17', order=['Bruno Borges Fernandes', 'Erling Haaland']),
                         dict(source='fpldave_gw17', order=['Erling Haaland', 'Bruno Borges Fernandes']), dict(source='statz_gw17', order=['Erling Haaland'])]
x['mentions'] = [dict(source=a, id=b, name=n, stance=s, note=t) for a, b, n, s, t, _ in M]
x['team_notes'] = []
save('expert.json', x); save('expert_pt.json', [m[5] for m in M])

# ---------- lesões ----------
j = load('injuries.json'); m = j['manual']
for k in ('19', '32'): m.pop(k, None)   # Zubimendi e Cash já estão disponíveis na FPL
T = lambda a, b, e_, l_, mg: dict(min_days=a, max_days=b, back_date_earliest=e_, back_date_latest=l_, from_manager=mg)
def inj(i, n, ty, s, tl, u, dt): m[str(i)] = dict(name=n, type=ty, summary_pt=s, timeline=tl, source=u, source_date=dt, researched=HOJE)
inj(12, 'Bukayo Saka', 'thigh', 'Quadríceps (21 out). O Arteta diz que está perto de voltar aos treinos, mas não quis dar data; o Palace, a 27 dez (J17), é o mais cedo possível. Não esteve no banco contra o United.', T(5, 14, '2026-12-27', '2027-01-05', False), 'https://sports.yahoo.com/soccer/articles/don-t-know-arteta-gives-090000330.html', '2026-12-20')
inj(356, 'Virgil van Dijk', 'knee', 'Joelho: falhou as J15 e J16. O Iraola «espera recuperá-lo» para o Hull (sábado), mas não garante; a FPL dá 25%.', T(4, 8, '2026-12-26', '2026-12-30', True), 'https://www.sportsmole.co.uk/football/liverpool/injury-news/news/return-date-iraola-on-recovering-van-dijk-after-reds-beat-spurs-at-anfield_611549.html', '2026-12-20')
inj(223, 'Jean-Philippe Mateta', 'hamstring', 'Saiu aos 90+ em Sunderland (20 dez) agarrado à coxa; já tinha falhado oito jogos esta época com o mesmo problema. O Frank ainda não sabe a gravidade («se for lesão, é um golpe grande»).', None, 'https://www.rotowire.com/soccer/headlines/jean-philippe-mateta-injury-suffers-apparent-hamstring-injury-554627', '2026-12-20')
inj(618, 'Leon Goretzka', 'hamstring', 'Saiu contra o Coventry (13 dez); o Emery: três a quatro semanas.', T(12, 19, '2027-01-03', '2027-01-10', True), 'https://readastonvilla.com/2026/12/16/aston-villa-injury-update-goretzka-lindelof-mings/', '2026-12-16')
inj(37, 'Victor Lindelöf', 'hamstring', 'Problema na coxa (13 dez); o Emery: cerca de duas semanas.', T(5, 11, '2026-12-27', '2027-01-02', True), 'https://readastonvilla.com/2026/12/16/aston-villa-injury-update-goretzka-lindelof-mings/', '2026-12-16')
inj(544, 'Granit Xhaka', 'calf', 'Barriga da perna (8 nov): teve uma recaída e só deve voltar no início de janeiro.', T(12, 21, '2027-01-03', '2027-01-12', False), ROTO, '2026-12-21')
inj(553, 'Wilson Isidor', 'hamstring', 'Coxa (13 dez): está perto de voltar, talvez já contra o Everton (sábado).', T(4, 8, '2026-12-26', '2026-12-30', False), ROTO, '2026-12-21')
m['542'].update(summary_pt='Joelho (29 nov): a FPL dá 50% para a J17; o RotoWire também o tem como dúvida.', type='knee', timeline=None, source=ROTO, source_date='2026-12-21', researched=HOJE)
save('injuries.json', j)

# ---------- notícias ----------
N = []
def nw(d, tag, imp, t, x_, ids, s, u): N.append(dict(d=d, tag=tag, imp=imp, t=t, x=x_, ids=ids, src=s, url=u))
FPL = 'https://fantasy.premierleague.com/'
nw(HOJE, 'calendario', 3, 'Deadline da J17: sábado 26 dez às 11:00', 'A J17 começa às 12:30 com o Aston Villa-Leeds. Às 15:00 há Everton-Sunderland, Fulham-Brighton, Ipswich-Brentford e Tottenham-Bournemouth; o Hull-Liverpool é às 17:30 e o Newcastle-Man City às 20:00. No domingo jogam o Chelsea (em Coventry), o Man Utd e o Arsenal.', [], 'FPL (calendário oficial)', FPL + 'fixtures')
nw(HOJE, 'calendario', 3, 'Três jornadas em seis dias — e os chips acabam na J19', 'A J17 é a 26-27 dez, a J18 fecha na terça 29 dez às 18:00 e a J19 na sexta 1 jan às 18:30. Free Hit, Wildcard, Bench Boost e Triple Captain da 1.ª metade perdem-se depois da J19 e só se usa um por jornada: quem tem três chips precisa de usar um já nesta.', [], 'FPL', FPL)
nw('2026-12-20', 'lesao', 3, 'Mateta saiu lesionado em Sunderland', 'Saiu nos descontos agarrado à coxa, o mesmo problema que já o tirou de oito jogos esta época. O Thomas Frank ainda não sabe a gravidade. A FPL dá-lhe 75%, mas o onze provável já traz o Strand Larsen. Está no plantel do Marco e a seguir recebe o Arsenal.', [223], 'RotoWire', 'https://www.rotowire.com/soccer/headlines/jean-philippe-mateta-injury-suffers-apparent-hamstring-injury-554627')
nw('2026-12-20', 'treinador', 3, 'Calafiori outra vez no banco', 'O Arteta deixou o Calafiori e o Saliba no banco contra o Man Utd; jogaram o Hincapié e o Konsa. O Calafiori não saiu do banco e é também o Hincapié que aparece no onze provável para o Palace. Está no plantel do Bruno.', [8], 'Fantasy Football Scout', 'https://www.fantasyfootballscout.co.uk/2026/12/20/arsenal-v-man-utd-team-news-konsa-starts-saliba-calafiori-benched')
nw('2026-12-21', 'lesao', 2, 'Palmer começou no banco por estar constipado', 'O Xabi Alonso explicou que o Palmer falhou treinos com uma constipação; entrou e fez 28 minutos contra o Villa (0-2). Não é lesão e deve voltar ao onze em Coventry, no domingo.', [154], 'Sports Illustrated', 'https://www.si.com/soccer/cole-palmer-isnt-playing-chelsea-vs-aston-villa-premier-league-12-21-26')
nw('2026-12-21', 'treinador', 2, 'Alysson: dois golos ao Chelsea', 'O extremo do Villa marcou os dois golos da vitória em Stamford Bridge (15 pontos). Mesmo assim, há dúvidas sobre os minutos: o onze provável do RotoWire para o Leeds não o tem. Está no plantel do Bruno, com 4 amarelos (mais um = um jogo de castigo).', [52], 'Premier League', 'https://www.premierleague.com/en/news/4803232/chelsea-0-2-aston-villa')
nw(HOJE, 'mercado', 3, 'Capitão: Haaland, com o Bruno Fernandes logo atrás', 'O Haaland marcou dois ao Hull e joga em Newcastle, que não tem o Wissa e tem o Burn em dúvida. O FPL Copilot dá-lhe ≈6.7 contra ≈6.2 do Bruno Fernandes (recebe o Forest); o Beat FPL põe o Fernandes à frente por pouco (≈6.3 contra ≈6.0).', [411, 426], 'FPL Copilot / Beat FPL', CC)
nw('2026-12-20', 'lesao', 2, 'Van Dijk perto, Araujo castigado', 'O Iraola espera recuperar o Van Dijk para o jogo em Hull, mas não garante (25% na FPL). O Araujo viu o 5.º amarelo e falha a J17; o Szoboszlai saiu maldisposto contra o Tottenham, mas deve jogar.', [356, 579, 368], 'Liverpool FC / Sports Mole', 'https://www.liverpoolfc.com/news/ronald-araujo-suspended-for-hull-city-v-liverpool')
nw('2026-12-20', 'lesao', 2, 'Saka: o Arteta não dá data', 'Está perto de voltar aos treinos, mas o Arteta não se comprometeu com o jogo em casa do Palace (27 dez), que seria o mais cedo possível.', [12], 'Yahoo Sports', 'https://sports.yahoo.com/soccer/articles/don-t-know-arteta-gives-090000330.html')
nw('2026-12-21', 'castigo', 2, 'Nove castigados para a J17', 'Falham a jornada: Araujo (Liverpool), Kelleher (Brentford), Wissa (Newcastle), Colwill (Chelsea), Robinson e Charles (Fulham), Ampadu (Leeds) e Garner (Everton). No Villa, o João Gomes foi expulso contra o Chelsea e fica fora até 2 de janeiro.', [579, 82, 464, 149, 254, 580, 338, 239, 54], 'FPL (estado oficial)', FPL)
nw(HOJE, 'mercado', 2, 'As compras da semana: Barnes, Thiago e o Everton', 'O Barnes é dos mais comprados depois dos 18 pontos ao Brentford. O AllAboutFPL manda comprar o Igor Thiago (vai a Ipswich) e o FPL Copilot gosta da defesa do Everton (Branthwaite, Tarkowski e Pickford), que recebe o Sunderland. Para vender, o Fantasy Football Hub aponta o Isak.', [453, 106, 230, 229, 226, 379], 'AllAboutFPL / FPL Copilot', ALLA)
nw('2026-12-17', 'calendario', 1, 'Taça da Liga: Everton-City e Liverpool-Palace nas meias', 'Os quartos acabaram com City 5-0 Bradford, Palace 1-0 Sunderland, Liverpool 4-2 Bournemouth e Fleetwood 0-4 Everton. As meias são a duas mãos, nas semanas de 11 de janeiro e 1 de fevereiro. Não há taças nem Europa até à J19.', [], 'Wikipedia (EFL Cup)', WIKI)
n = load('noticias.json'); n.update(updated=HOJE, gw=17, items=N); save('noticias.json', n)
print('J17: pesquisa escrita;', len(M), 'opiniões,', len(N), 'notícias')

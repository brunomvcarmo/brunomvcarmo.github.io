"""J19 (1 jan 2027): opiniões, lesões, notícias, leitura própria e frases. Uso: python3 _build/patches/research_j19.py"""
import json
from pathlib import Path
B = Path(__file__).resolve().parents[1]; R = B / 'research'; HOJE = '2027-01-01'
load = lambda n: json.load(open(R / n, encoding='utf-8'))
def save(n, d, ind=1): open(R / n, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=ind) + '\n')
COP, XP = 'https://fplcopilot.com/blog/fpl-captain-gw19', 'https://fplcopilot.com/expected-points'
DAVE, STATZ, COACH = 'https://www.fpldave.com/tips/captain-picks', 'https://statz.ai/fpl/gameweek/19', 'https://myfplcoach.com/blog/best-free-hit-team-gameweek-18-19'
HUB, BEAT, FIFY = 'https://www.fantasyfootballhub.co.uk/articles/fantasy-premier-league-ultimate-guide-fpl-tips', 'https://www.beatfpl.com/guides/fpl-gw19-guide-26-27', 'https://fplify.com/gw/19/free-hit'
LIV = 'https://sportsmole.co.uk/football/liverpool/preview/change-for-reds-as-suspended-defender-returns-liverpool-predicted-xi-vs-coventry_612261.html'
CITY = 'https://www.sportsmole.co.uk/football/man-city/predicted-lineups/rulli-or-donnarumma-man-city-predicted-xi-vs-spurs_612286.html'
ARS = 'https://www.sportsmole.co.uk/football/arsenal/predicted-lineups/declan-dropped-dowman-starts-predicted-arsenal-xi-vs-ipswich_612164.html'
REST = 'https://www.sportsmole.co.uk/football/man-city/title-race/news/marescas-hints-at-gamble-before-january-storm_611987.html'
LEE = 'https://lastwordonsports.com/football/2026/12/31/leeds-united-vs-everton/'
BAN = 'https://www.fantasyfootballscout.co.uk/2027/01/01/who-is-close-to-a-ban-or-suspended-in-fpl-gameweek-19-2'
FPL = 'https://fantasy.premierleague.com/'
EH, DS, AI, KH = 'Erling Haaland', 'Dominik Szoboszlai', 'Alexander Isak', 'Kai Havertz'

# ---------- opiniões ----------
M = [
 ('copilot_captain19', 411, EH, 'captain', 'Top captain: 6.7 xPts at home to Spurs', 'O melhor capitão da J19: ≈6.7 pts esperados em casa com o Tottenham'),
 ('beatfpl_gw19', 411, EH, 'captain', 'Top pick for captain', 'O 1.º para capitão'),
 ('fplify_fh19', 411, EH, 'captain', 'Captain of the Free Hit team', 'Capitão da equipa de Free Hit'),
 ('fpldave_gw19', 411, EH, 'start', 'Second, 5.4 projected', '2.ª opção para capitão: ≈5.4 pts previstos'),
 ('hub_gw19', 411, EH, 'avoid', 'One goal in four league home games v Spurs', 'Boa jornada para não ir com ele: só 1 golo em 4 jogos da liga em casa com o Tottenham'),
 ('copilot_captain19', 368, DS, 'captain', 'Vice-captain, 6.6 xPts', '2.ª opção para capitão: ≈6.6 pts esperados em casa com o Coventry'),
 ('hub_gw19', 366, 'Florian Wirtz', 'captain', 'Preferred alternative for chance creation', 'A alternativa preferida ao Haaland, pelas oportunidades que cria'),
 ('statz_gw19', 379, AI, 'captain', 'Captain of the Free Hit team', 'Capitão da equipa de Free Hit, com o Haaland a vice'),
 ('myfplcoach_fh19', 379, AI, 'captain', 'Captain of the Free Hit team', 'Capitão da equipa de Free Hit'),
 ('fpldave_gw19', 26, KH, 'captain', '5.8 projected v Ipswich, 9.3% owned', 'Capitão: ≈5.8 pts previstos em casa com o Ipswich, com pouca gente a tê-lo'),
 ('statz_gw19', 368, DS, 'start', 'In the Free Hit XI', 'Está no onze de Free Hit'),
 ('fpldave_gw19', 4, 'Gabriel dos Santos Magalhães', 'start', 'In the Free Hit XI', 'Está no onze de Free Hit'),
]
src = [('copilot_captain19', COP), ('beatfpl_gw19', BEAT), ('fplify_fh19', FIFY), ('fpldave_gw19', DAVE), ('hub_gw19', HUB), ('statz_gw19', STATZ), ('myfplcoach_fh19', COACH)]
x = load('expert.json')
x['sources'] = [dict(key=k, url=u, page_date=HOJE) for k, u in src]
x['captain_rankings'] = [dict(source='copilot_captain19', order=[EH, DS]), dict(source='beatfpl_gw19', order=[EH]), dict(source='fplify_fh19', order=[EH]), dict(source='fpldave_gw19', order=[KH, EH]),
                         dict(source='hub_gw19', order=['Florian Wirtz', AI]), dict(source='statz_gw19', order=[AI, EH]), dict(source='myfplcoach_fh19', order=[AI])]
x['mentions'] = [dict(source=a, id=b, name=n, stance=s, note=t) for a, b, n, s, t, _ in M]; x['team_notes'] = []
x['notes'] = 'J19 (1 jan 2027): lidos pelos resumos da pesquisa (os sites recusam leitura direta daqui).'
save('expert.json', x); save('expert_pt.json', [m[5] for m in M])
g = B / 'pool' / 'gen25.py'; s = g.read_text(encoding='utf-8')
if 'copilot_captain19' not in s:
    a = "SRC_LABEL.update({'copilot_captain18'"; assert s.count(a) == 1; i = s.index('\n', s.index(a)) + 1
    s = s[:i] + "SRC_LABEL.update({'copilot_captain19': 'FPL Copilot', 'beatfpl_gw19': 'Beat FPL', 'fplify_fh19': 'FPLify', 'fpldave_gw19': 'FPL Dave', 'hub_gw19': 'Fantasy Football Hub', 'statz_gw19': 'Statz', 'myfplcoach_fh19': 'My FPL Coach'})\n" + s[i:]
    g.write_text(s, encoding='utf-8', newline='\n')

# ---------- lesões ----------
j = load('injuries.json'); m = j['manual']
for k in ('165', '542', '37'): m.pop(k, None)   # João Pedro e Le Fée disponíveis; Lindelöf já em dúvida (50%) na FPL
m['12'].update(summary_pt='Quadríceps (21 out). A FPL aponta para 2 de janeiro, dia do jogo com o Ipswich, mas os sites ainda o dão em dúvida.', researched=HOJE)
m['356'].update(summary_pt='Joelho: continua em dúvida para o Coventry (50% na FPL).', source=LIV, source_date='2026-12-31', researched=HOJE)
m['367'].update(summary_pt='Esteve doente; em dúvida para o Coventry (75% na FPL).', source=LIV, source_date='2026-12-31', researched=HOJE)
save('injuries.json', j)

# ---------- notícias ----------
N = []
def nw(d, tag, imp, t, x_, ids, s_, u): N.append(dict(d=d, tag=tag, imp=imp, t=t, x=x_, ids=ids, src=s_, url=u))
nw(HOJE, 'calendario', 3, 'Deadline da J19: hoje, sexta 1 jan, às 18:30', 'O Leeds-Everton é hoje às 20:00. No sábado começa-se às 12:30 com o Brighton-Man Utd e no domingo jogam Chelsea-Newcastle (14:00) e Man City-Tottenham (16:30).', [], 'FPL (calendário oficial)', FPL + 'fixtures')
nw(HOJE, 'calendario', 3, 'Último dia para as chips da 1.ª metade', 'As chips da 1.ª metade que não forem usadas até às 18:30 perdem-se. As da 2.ª metade ficam disponíveis a partir da J20, que fecha já na terça, 5 de janeiro.', [], 'FPL', FPL)
nw(HOJE, 'mercado', 3, 'Capitão: Haaland, mas sem consenso', 'O Haaland ficou em branco no 0-0 com o Everton, mas continua a ser o mais escolhido: recebe o Tottenham no domingo e o FPL Copilot dá-lhe ≈6.7. O Statz prefere o Isak, o FPL Dave o Havertz e o Fantasy Football Hub o Wirtz.', [411, 379, 26, 366], 'FPL Copilot', COP)
nw('2026-12-31', 'treinador', 3, 'Rulli ou Donnarumma na baliza do City?', 'O Maresca tirou o Donnarumma no jogo com o Everton e o Rulli não sofreu golos. Para o Tottenham, o Sports Mole aposta no Rulli e outros sites no Donnarumma: nenhum dos dois é seguro.', [587, 384], 'Sports Mole', CITY)
nw('2026-12-31', 'treinador', 2, 'Haaland: o descanso ainda não chegou', 'Foi titular nos dois jogos das festas. O Maresca insiste que tem de poupar jogadores, mas o onze provável para domingo tem-no de início.', [411], 'Sports Mole', REST)
nw(HOJE, 'treinador', 2, 'Liverpool: Szoboszlai pode ficar a lateral', 'Recebe o Coventry no sábado. O Sports Mole conta com o Isak na frente e com o Szoboszlai a lateral-direito, o que lhe pode tirar golos. O Kerkez volta de castigo; o Barcola e o Van Dijk estão em dúvida.', [368, 379, 356, 627], 'Sports Mole', LIV)
nw(HOJE, 'treinador', 2, 'Arsenal: Ødegaard e Havertz no onze provável', 'Em casa com o Ipswich, os sites põem os dois a titular. O Rice pode descansar e o Saka continua em dúvida.', [15, 26, 12], 'Sports Mole', ARS)
nw('2026-12-31', 'lesao', 2, 'Leeds sem novidades para hoje', 'O Farke não recupera ninguém: o Aaronson e o Mateo Joseph continuam fora. O Leeds ganhou 5-0 em Hull e recebe um Everton que não ganha desde novembro.', [598, 346], 'Last Word on Sports', LEE)
nw(HOJE, 'castigo', 2, 'Seis castigados para a J19', 'Falham a jornada: Mings (Villa), Christie (Bournemouth), Onyeka (Coventry), Kamada (Palace), Andrey Santos (Man Utd) e Burn (Newcastle). O Mings e o Burn também falham a J20.', [33, 75, 104, 214, 162, 448], 'Fantasy Football Scout', BAN)
nw(HOJE, 'castigo', 2, 'Depois da J19 os amarelos aliviam', 'Quem chegar ao 19.º jogo da equipa com menos de 5 amarelos já não é castigado por isso; o limite seguinte é 10. O De Cuyper, o Alysson e o Igor Thiago entraram nas festas com 4.', [115, 52, 106], 'Fantasy Football Scout', BAN)
save('noticias.json', dict(load('noticias.json'), updated=HOJE, gw=19, items=N))

# ---------- frases à mão ----------
save('notas_jornada.json', dict(gw=19, risco=[
  dict(name=EH, profile='Escolha segura', note='recebe o Tottenham no domingo (16:30). Ficou em branco com o Everton, mas foi titular nos dois jogos das festas. ≈6.7 pts esperados no FPL Copilot, o 1.º da jornada.'),
  dict(name='Florian Wirtz', profile='Meio-termo', note='recebe o Coventry no sábado, depois de fazer 16 pts no campo do Villa. É a alternativa preferida do Fantasy Football Hub.'),
  dict(name=AI, profile='Diferencial', note='recebe o Coventry no sábado. Está há oito jogos sem marcar, mas o Statz e o My FPL Coach escolhem-no para capitão.')],
   bruno=dict(capitao='O Haaland recebe o Tottenham e é o mais escolhido dos sites, apesar do 0-0 com o Everton.',
              onze='A equipa do Free Hit joga toda em casa nesta jornada.',
              passado='O Wirtz e o Rogers fizeram 16 cada um, o Igor Thiago 15 e o Elvedi 14.'),
   marco=dict(capitao='O Haaland recebe o Tottenham e é o mais escolhido dos sites, apesar do 0-0 com o Everton.',
              passado='O Elvedi fez 14 pts no banco e o Wirtz 16 no onze.',
              vigiar='o <b>Haaland</b> (o treinador insiste que tem de poupar jogadores) e o <b>Ouattara</b> (poucos minutos nos últimos jogos).')))

# ---------- leitura própria ----------
f = B / 'pool' / 'model25.py'; s = f.read_text(encoding='utf-8'); a = s.index('READING = {'); b = s.index('# ---- V27 (15 out)')
s = s[:a] + """READING = {
    'Gerónimo Rulli': (0.6, 'não sofreu golos em casa do Everton, mas os onzes prováveis (1 jan) dividem-se entre ele e o Donnarumma para o Tottenham.'),
    'Dominik Szoboszlai': (0.95, 'pode voltar a jogar a lateral-direito contra o Coventry, mais longe da baliza.'),
    'Dango Ouattara': (0.85, 'minutos a descer: 62, 58 e 17 nas J16-J18 (API oficial), embora esteja no onze provável de sábado.'),
    'Declan Rice': (0.8, 'o Sports Mole admite que o Arteta o poupe contra o Ipswich.'),
}
READ_KIND = {'Dango Ouattara': 'role'}
""" + s[b:]
f.write_text(s, encoding='utf-8', newline='\n'); print('J19: pesquisa escrita;', len(M), 'opiniões,', len(N), 'notícias')

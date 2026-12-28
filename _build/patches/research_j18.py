"""J18 (28 dez 2026): opiniões, lesões, notícias, leitura própria e frases. Uso: python3 _build/patches/research_j18.py"""
import json
from pathlib import Path
B = Path(__file__).resolve().parents[1]; R = B / 'research'; HOJE = '2026-12-28'
load = lambda n: json.load(open(R / n, encoding='utf-8'))
def save(n, d, ind=1): open(R / n, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=ind) + '\n')
XP, TIPS = 'https://fplcopilot.com/expected-points', 'https://fplcopilot.com/blog/fpl-tips'
WIRE, ONS, PALS = 'https://www.fplwire.com/fpl-captain-picks/', 'https://onsidearena.com/gw', 'https://fplpals.com/gameweek/18'
CONS, ALLA = 'https://fplconsensus.com/free-hit', 'https://allaboutfpl.com/2026/12/fpl-gameweek-18-transfer-tips-players-to-buy-avoid-sell-hold/'
ROTO = 'https://www.rotowire.com/soccer/article/fpl-gameweek-18-rankings-best-players-captain-picks-gw18-154269'
HAA = 'https://britbrief.co.uk/sports/football/haaland-could-be-rested-for-man-citys-everton-clash.html'
SM = 'https://www.sportsmole.co.uk/football/everton/title-race/preview/everton-vs-man-city-prediction-team-news-lineups_611903.html'
JP = 'https://www.flashscore.com/news/chelsea-boss-alonso-confirms-hat-trick-hero-joao-pedro-went-off-with-knee-issue/QgOox4N8/'
WIR = 'https://www.rotowire.com/soccer/headlines/florian-wirtz-news-on-bench-after-illness-this-week-555268'
ALY = 'https://www.espn.com/soccer/story/_/id/50883936/alysson-aston-villa-vs-leeds-absence-premier-league'
FFS = 'https://www.fantasyfootballscout.co.uk/2026/12/28/fpl-gameweek-18-team-news-mondays-live-injury-updates'
BRE = 'https://www.sportsmole.co.uk/football/coventry-city/relegation-battle/preview/coventry-vs-brentford-prediction-team-news-lineups_611967.html'
FPL = 'https://fantasy.premierleague.com/'

# ---------- opiniões ----------
M = [
 ('copilot_captain18', 411, 'Erling Haaland', 'captain', 'Top captain for GW18: 7.2 xPts at Everton', 'O melhor capitão da J18: ≈7.2 pts esperados em casa do Everton'),
 ('fplwire_captain18', 411, 'Erling Haaland', 'captain', 'First: 6.8 expected points', 'Capitão: ≈6.8 pts esperados, bem à frente do Bruno Fernandes'),
 ('onside_gw18', 411, 'Erling Haaland', 'captain', 'Captain, 6.1 projected', 'Capitão: ≈6.1 pts previstos'),
 ('copilot_captain18', 426, 'Bruno Borges Fernandes', 'captain', '7.1 xPts, top midfielder', '2.ª opção, quase igual: ≈7.1 pts esperados em casa com o Sunderland'),
 ('fplpals_gw18', 426, 'Bruno Borges Fernandes', 'captain', 'Top captain: 6.5', 'Capitão: ≈6.5 pts esperados, à frente do Haaland (≈5.5)'),
 ('fplconsensus_fh18', 426, 'Bruno Borges Fernandes', 'captain', 'Captain of the Free Hit team, 6.8', 'Capitão da equipa de Free Hit: ≈6.8 pts esperados'),
 ('rotowire_gw18', 426, 'Bruno Borges Fernandes', 'captain', 'Better fixture and a quarter of Haaland ownership', 'Melhor jogo do que o Haaland e muito menos gente o tem'),
 ('rotowire_gw18', 106, 'Igor Thiago Nascimento Rodrigues', 'start', 'Preferred forward differential', 'O avançado diferencial preferido, apesar de uma época fraca'),
 ('allaboutfpl_gw18', 106, 'Igor Thiago Nascimento Rodrigues', 'buy', 'Buy: Coventry defence', 'Comprar: a defesa do Coventry é um convite'),
 ('allaboutfpl_gw18', 453, 'Harvey Barnes', 'avoid', 'Avoid after the big haul', 'Não comprar agora, depois da jornada grande'),
 ('onside_gw18', 453, 'Harvey Barnes', 'buy', 'Buy', 'Comprar: recebe o Forest'),
 ('fplconsensus_fh18', 40, 'Morgan Rogers', 'start', 'In the Free Hit XI', 'Está no onze de Free Hit'),
 ('fplconsensus_fh18', 346, 'Dominic Calvert-Lewin', 'start', 'In the Free Hit XI', 'Está no onze de Free Hit'),
 ('fplconsensus_fh18', 4, 'Gabriel dos Santos Magalhães', 'start', 'In the Free Hit XI', 'Está no onze de Free Hit'),
]
src = [('copilot_captain18', TIPS), ('fplwire_captain18', WIRE), ('onside_gw18', ONS), ('fplpals_gw18', PALS), ('fplconsensus_fh18', CONS), ('rotowire_gw18', ROTO), ('allaboutfpl_gw18', ALLA)]
x = load('expert.json'); BF, EH = 'Bruno Borges Fernandes', 'Erling Haaland'
x['sources'] = [dict(key=k, url=u, page_date=HOJE) for k, u in src]
x['captain_rankings'] = [dict(source='copilot_captain18', order=[EH, BF]), dict(source='fplwire_captain18', order=[EH, BF, 'Morgan Rogers']), dict(source='onside_gw18', order=[EH, BF]),
                         dict(source='fplpals_gw18', order=[BF, EH]), dict(source='fplconsensus_fh18', order=[BF]), dict(source='rotowire_gw18', order=[EH, BF, 'Igor Thiago Nascimento Rodrigues'])]
x['mentions'] = [dict(source=a, id=b, name=n, stance=s, note=t) for a, b, n, s, t, _ in M]; x['team_notes'] = []
x['notes'] = 'J18 (28 dez 2026): lidos pelos resumos da pesquisa (os sites recusam leitura direta daqui).'
save('expert.json', x); save('expert_pt.json', [m[5] for m in M])
g = B / 'pool' / 'gen25.py'; s = g.read_text(encoding='utf-8')
if 'copilot_captain18' not in s:
    a = "SRC_LABEL.update({'copilot_captain17'"; assert s.count(a) == 1; i = s.index('\n', s.index(a)) + 1
    s = s[:i] + "SRC_LABEL.update({'copilot_captain18': 'FPL Copilot', 'fplwire_captain18': 'FPL Wire', 'onside_gw18': 'Onside', 'fplpals_gw18': 'FPL Pals', 'fplconsensus_fh18': 'FPL Consensus', 'rotowire_gw18': 'RotoWire', 'allaboutfpl_gw18': 'AllAboutFPL'})\n" + s[i:]
    g.write_text(s, encoding='utf-8', newline='\n')

# ---------- lesões ----------
j = load('injuries.json'); m = j['manual']
T = lambda a, b, e_, l_, mg: dict(min_days=a, max_days=b, back_date_earliest=e_, back_date_latest=l_, from_manager=mg)
def inj(i, n_, ty, s_, tl, u, dt): m[str(i)] = dict(name=n_, type=ty, summary_pt=s_, timeline=tl, source=u, source_date=dt, researched=HOJE)
inj(165, 'Joao Pedro', 'knee', 'Saiu aos 65 minutos em Coventry, depois de fazer três golos, com uma queixa no joelho. O Alonso: «sentiu alguma coisa no joelho, temos de esperar». Notícias antes do jogo de quarta em Ipswich; a FPL dá 75%.', None, JP, '2026-12-27')
inj(12, 'Bukayo Saka', 'thigh', 'Quadríceps (21 out). A FPL aponta para 2 de janeiro (J19, em casa com o Ipswich).', T(5, 10, '2027-01-02', '2027-01-07', False), FPL, HOJE)
inj(367, 'Cody Gakpo', 'illness', 'Falhou o jogo em Hull por doença, não por lesão. O Iraola disse que podia estar pronto para o Villa; a FPL dá 75%.', None, 'https://sports.yahoo.com/soccer/articles/liverpool-ravaged-illness-injury-three-172251692.html', '2026-12-26')
m['356'].update(summary_pt='Joelho: falhou os últimos cinco jogos do Liverpool e continua em grande dúvida para o Villa (25% na FPL).', timeline=None, source=FFS, source_date=HOJE, researched=HOJE)
m.pop('553', None)
save('injuries.json', j)

# ---------- notícias ----------
N = []
def nw(d, tag, imp, t, x_, ids, s_, u): N.append(dict(d=d, tag=tag, imp=imp, t=t, x=x_, ids=ids, src=s_, url=u))
nw(HOJE, 'calendario', 3, 'Deadline da J18: terça 29 dez às 18:00', 'Na terça jogam Hull-Leeds e Tottenham-Brighton (19:30) e Everton-Man City (20:15). Os outros sete jogos são na quarta, 30 dez.', [], 'FPL (calendário oficial)', FPL + 'fixtures')
nw(HOJE, 'calendario', 3, 'As chips da 1.ª metade acabam na J19', 'A J19 fecha na sexta, 1 de janeiro, às 18:30. Só se usa uma chip por jornada: quem ainda tem duas da 1.ª metade tem de usar uma já nesta.', [], 'FPL', FPL)
nw(HOJE, 'treinador', 3, 'Haaland pode ser poupado já contra o Everton', 'O Maresca voltou a falar em dar-lhe descanso: «não é normal um ser humano jogar de três em três dias». O Haaland também não apareceu nas imagens do treino de domingo, que era de recuperação. Mesmo assim, os onzes prováveis põem-no a titular. O jogo começa duas horas depois do deadline, por isso o onze não se sabe a tempo.', [411], 'Brit Brief', HAA)
nw(HOJE, 'mercado', 3, 'Capitão: Haaland ou Bruno Fernandes', 'Estão quase iguais: o FPL Copilot dá ≈7.2 ao Haaland e ≈7.1 ao Bruno Fernandes, que recebe o Sunderland. O FPL Pals e o FPL Consensus preferem o Bruno Fernandes; o FPL Wire e o Onside, o Haaland.', [411, 426], 'FPL Copilot', TIPS)
nw('2026-12-27', 'lesao', 3, 'João Pedro saiu com uma queixa no joelho', 'Fez três golos em Coventry e saiu aos 65 minutos. O Alonso: «sentiu alguma coisa no joelho, temos de esperar». O Chelsea vai a Ipswich na quarta. A FPL dá-lhe 75%. Está no plantel do Marco.', [165], 'Flashscore', JP)
nw('2026-12-26', 'lesao', 2, 'Wirtz foi suplente em Hull por doença', 'Entrou só no fim do 1-1. Não é lesão e espera-se que volte ao onze contra o Villa, na quarta. O Gakpo também falhou por doença e está a 75% na FPL.', [366, 367], 'RotoWire', WIR)
nw('2026-12-26', 'treinador', 2, 'Alysson falhou o Leeds por um assunto pessoal', 'O Emery explicou que não era uma lesão. A FPL dá-lhe 75% para o jogo com o Liverpool, mas o onze provável não o tem. Está no plantel do Bruno.', [52], 'ESPN', ALY)
nw(HOJE, 'treinador', 2, 'Ouattara em dúvida no onze do Brentford', 'O onze do Brentford para Coventry divide os sites: o Sports Mole põe o Ouattara a titular e o RotoWire prefere o Schade. Saiu aos 58 minutos em Ipswich. Está nos dois plantéis.', [95], 'Sports Mole', BRE)
nw(HOJE, 'castigo', 2, 'Sete castigados para a J18', 'Falham a jornada: Kerkez (Liverpool), Truffert (Bournemouth), Yirenkyi e Norton-Cuffy (Coventry), Angulo e Gourna-Douath (Sunderland) e João Gomes (Villa). No Everton, o Garner volta de castigo e o Grealish não pode jogar contra o City.', [], 'Fantasy Football Scout', FFS)
nw(HOJE, 'mercado', 2, 'As compras da semana', 'O AllAboutFPL manda comprar o Igor Thiago, que vai a Coventry, e avisa para não correr atrás do Barnes; o Onside discorda e compra o Barnes. O Bruno Fernandes fez 3 golos e 3 assistências nos últimos quatro jogos.', [106, 453, 426], 'AllAboutFPL', ALLA)
nw('2026-12-23', 'lesao', 1, 'Mateta continua fora', 'Lesão na coxa, sem data de regresso.', [223], 'ESPN', 'https://www.espn.co.uk/football/story/_/id/50871890/crystal-palace-jean-philippe-mateta-thomas-frank')
save('noticias.json', dict(load('noticias.json'), updated=HOJE, gw=18, items=N))

# ---------- frases à mão ----------
save('notas_jornada.json', dict(gw=18, risco=[
  dict(name='Bruno Fernandes', profile='Escolha segura', note='recebe o Sunderland na quarta e joga sempre. Fez 3 golos e 3 assistências nos últimos quatro jogos; ≈7.1 pts esperados no FPL Copilot.'),
  dict(name=EH, profile='Meio-termo', note='vai ao Everton (terça, 20:15). Marcou em Newcastle, mas o Maresca volta a falar em poupá-lo e o onze só sai depois do deadline. ≈7.2 no FPL Copilot.'),
  dict(name='Igor Thiago', profile='Diferencial', note='vai a Coventry na quarta. Só fez 2 pts em Ipswich, mas continua a ser o avançado diferencial preferido do RotoWire.')],
   bruno=dict(capitao='O Haaland pode ser poupado e o onze do City só se sabe depois do deadline; o Bruno Fernandes joga sempre e recebe o Sunderland.',
              onze='O Kinský e o van Hecke fizeram 19 pts no teu banco na J17. O Alysson falhou o último jogo por um assunto pessoal.',
              passado='O Igor Thiago, teu capitão, só fez 2 pts; o Haaland fez 12.'),
   marco=dict(capitao='O Haaland pode ser poupado e o onze do City só se sabe depois do deadline; o Bruno Fernandes joga sempre e recebe o Sunderland.',
              passado='O João Pedro, que entrou com o Wildcard, fez três golos (17 pts).',
              vigiar='o <b>João Pedro</b> (joelho, 75% na FPL) e o <b>Haaland</b> (o treinador fala em poupá-lo).')))

# ---------- leitura própria ----------
f = B / 'pool' / 'model25.py'; s = f.read_text(encoding='utf-8'); a = s.index('READING = {'); b = s.index('# ---- V27 (15 out)')
s = s[:a] + """READING = {
    'Erling Haaland': (0.87, 'o Maresca voltou a falar em poupá-lo e não apareceu nas imagens do treino de domingo; os onzes prováveis (28 dez) ainda o têm a titular em casa do Everton.'),
    'Joao Pedro': (0.8, 'saiu aos 65 minutos em Coventry com uma queixa no joelho, à espera de notícias; o onze provável não o tem.'),
    'Alysson Edward Franco da Rocha dos Santos': (0.6, 'falhou a J17 por um assunto pessoal e não está no onze provável para o Liverpool.'),
    'Dango Ouattara': (0.88, 'saiu aos 58 minutos em Ipswich e os onzes prováveis dividem-se entre ele e o Schade.'),
    'Florian Wirtz': (0.95, 'só fez 19 minutos em Hull por estar doente; espera-se que volte ao onze contra o Villa.'),
}
READ_KIND = {}
""" + s[b:]
f.write_text(s, encoding='utf-8', newline='\n'); print('J18: pesquisa escrita;', len(M), 'opiniões,', len(N), 'notícias')

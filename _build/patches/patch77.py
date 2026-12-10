"""V77 (10 dez 2026): dados que decidem (pedido: «Faz 2 3 4»).
2. Probabilidade de jogar ao lado dos pontos (campo: só abaixo de 85%; folha do jogador; tabela de pontos esperados):
   estado oficial da FPL + minutos recentes (pPlay) + onzes prováveis da jornada (PROBABLE_LINEUPS_GW2).
3. Onze › «O banco que te protege»: titulares que podem falhar, quem entra pela ordem do banco (com as regras de
   formação) e quanto perdes; aviso se o capitão estiver em dúvida e se alguém do banco pode não jogar.
4. Preços: no cartão roxo, quem a app sugere comprar e pode subir (muita procura) e quem sugere vender e pode descer.
Só mostra o que já está nos dados; não muda os pontos esperados nem as sugestões.
Código: v77.js + v77.css. Uso (a partir da raiz, depois do patch76.py): python3 _build/patches/patch77.py"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v77.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v77.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V76_READY !== 'undefined' && V76_READY) v76Refresh(); } catch (e) { console.error(e); }   // V76\n",
    "    try { if (typeof V76_READY !== 'undefined' && V76_READY) v76Refresh(); } catch (e) { console.error(e); }   // V76\n"
    "    try { if (typeof V77_READY !== 'undefined' && V77_READY) v77Refresh(); } catch (e) { console.error(e); }   // V77\n")
m = re.search(r"      \{id: 'frente76', ix: 'competicao/h2h',", s); assert m
s = s[:m.start()] + (
    "      {id: 'joga77', ix: 'semana/onze', since: 'V77', sel: '#pitch-root', t: 'Probabilidade de jogar', d: () => 'Ao lado dos pontos esperados vês agora a probabilidade de cada jogador jogar: no campo aparece só quando é menos de 85% (amarelo ou vermelho), e na folha do jogador e na tabela de pontos esperados também. Junta o estado oficial da FPL, os minutos das últimas jornadas e os onzes prováveis.'},\n"
    "      {id: 'banco77', ix: 'semana/onze', since: 'V77', sel: '#v77-bench, #pitch-root', t: 'O banco que te protege', d: () => 'Por baixo do campo: os titulares que podem falhar, quem entra no lugar deles pela ordem do banco (com as regras da FPL) e quantos pontos perdes. Avisa também se o capitão estiver em dúvida ou se alguém do banco pode não jogar.'},\n"
    "      {id: 'preco77', ix: 'semana/resumo', since: 'V77', sel: '#sug-hero', t: 'Comprar antes de subir', d: () => 'Quando um jogador que a app te sugere comprar tem muita procura (pode subir £0,1M em breve), ou um que sugere vender tem muitas saídas (pode descer), aparece um aviso 💷 no cartão roxo. Na folha de cada jogador também vês se o preço está a subir ou a descer.'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V76';", "  var APP_VERSION = 'V77';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V77 aplicado')

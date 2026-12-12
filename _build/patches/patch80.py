"""V80 (12 dez 2026): Rivais › Classificação › «Jornada esperada»: quem deve fazer mais pontos nesta jornada e a
classificação esperada no fim dela (equipas reais depois do deadline; ao vivo junta os pontos de agora).
Código: v80.js + v80.css. Uso (a partir da raiz, depois do patch79.py): python3 _build/patches/patch80.py"""
import re, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep('</style>', (HERE / 'v80.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v80.js').read_text(encoding='utf-8').lstrip('\n') + NAV)
rep("    try { if (typeof V79_READY !== 'undefined' && V79_READY) v79Refresh(); } catch (e) { console.error(e); }   // V79\n",
    "    try { if (typeof V79_READY !== 'undefined' && V79_READY) v79Refresh(); } catch (e) { console.error(e); }   // V79\n"
    "    try { if (typeof V80_READY !== 'undefined' && V80_READY) v80Refresh(); } catch (e) { console.error(e); }   // V80\n")
rep('      <div class="subview" data-sub="previsao" hidden>\n',
    '      <div class="subview" data-sub="jornadaesp" hidden>\n        <section class="card jesp-card" id="jesp-root"></section>\n      </div>\n      <div class="subview" data-sub="previsao" hidden>\n')
rep("[['competicao/classificacao', 'Classificação'], ['competicao/previsao', 'Previsão da classificação'],",
    "[['competicao/classificacao', 'Classificação'], ['competicao/jornadaesp', 'Classificação esperada da jornada'], ['competicao/previsao', 'Previsão da classificação'],")
rep("[['Classificação', ['competicao/classificacao']], ['Previsão', ['competicao/previsao']],",
    "[['Classificação', ['competicao/classificacao']], ['Jornada esperada', ['competicao/jornadaesp']], ['Previsão', ['competicao/previsao']],")
m = re.search(r'const APP_INDEX = (\[.*?\]);\n', s); L = json.loads(m.group(1))
i = next(k for k, x in enumerate(L) if x.get('v') == 'competicao' and x.get('s') == 'previsao')
L.insert(i, {"v": "competicao", "s": "jornadaesp", "a": "Rivais", "n": "Classificação esperada da jornada",
             "syn": ["classificação esperada", "jornada esperada", "quem faz mais pontos", "melhor da jornada", "classificação no fim da jornada", "pontos esperados dos rivais", "ao vivo classificação"]})
s = s[:m.start(1)] + json.dumps(L, ensure_ascii=False) + s[m.end(1):]
m = re.search(r"      \{id: 'arruma79', ix: 'semana/resumo',", s); assert m
s = s[:m.start()] + ("      {id: 'jesp80', ix: 'competicao/jornadaesp', since: 'V80', sel: '#jesp-root', t: 'Classificação esperada da jornada', d: () => 'Quem deve fazer mais pontos nesta jornada e como fica a classificação no fim dela, com as equipas reais de cada gestor (onze, capitão e chip) depois do deadline. Durante os jogos junta os pontos ao vivo com os pontos esperados de quem ainda não jogou. Toca num gestor para veres a equipa dele.'},\n") + s[m.start():]
rep("  var APP_VERSION = 'V79';", "  var APP_VERSION = 'V80';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V80 aplicado')

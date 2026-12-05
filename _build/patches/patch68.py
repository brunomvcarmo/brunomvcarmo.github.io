"""V68 (5 dez 2026): «Quanto custou cada decisão» (A minha época › Jornada a jornada) rebentava numa jornada de
Bench Boost (o Bruno usou-o na J13): com os 15 a contar, não há ninguém «fora» e `[0].name` dava erro — e o erro
parava o resto da app ao abrir. Agora, sem suplentes de fora, a linha diz que os 15 contaram.
Uso (a partir da raiz): py -X utf8 _build/patches/patch68.py   (Linux: python3)"""
from pathlib import Path

H = Path(__file__).resolve().parents[2] / 'index.html'
s = H.read_text(encoding='utf-8')
a = "      {label:'Decisões de banco', v:lostBench, note:`${players.filter(p=>!p.started).sort((a,b)=>b.pts-a.pts)[0].name} ficou fora e fez ${players.filter(p=>!p.started).sort((a,b)=>b.pts-a.pts)[0].pts} pts`, cls:'neg'},"
b = ("      {label:'Decisões de banco', v:lostBench, note:(() => { const out = players.filter(p => !p.started).sort((a, b) => b.pts - a.pts)[0];   // V68: no Bench Boost não há ninguém fora\n"
     "        return out ? `${out.name} ficou fora e fez ${out.pts} pts` : 'Bench Boost: os 15 jogadores contaram'; })(), cls:'neg'},")
assert s.count(a) == 1
s = s.replace(a, b)
# legenda do plano de chips: não escrever um intervalo impossível ("J20-J19") quando os fixture tickers já cobrem tudo
a2 = '<span>J${CP_GWS[0]}-J${Math.max(...Object.keys(FIX_AHEAD).map(Number))}: fixture tickers · J${Math.max(...Object.keys(FIX_AHEAD).map(Number)) + 1}-J19: xgstat (${GW_META.dataDate})</span>'
b2 = '<span>${(() => { const mx = Math.max(...Object.keys(FIX_AHEAD).map(Number)), l = CP_GWS[CP_GWS.length - 1]; return mx >= l ? `J${CP_GWS[0]}-J${l}: fixture tickers (${GW_META.dataDate})` : `J${CP_GWS[0]}-J${mx}: fixture tickers · J${mx + 1}-J${l}: xgstat (${GW_META.dataDate})`; })()}</span>'
assert s.count(a2) == 1
s = s.replace(a2, b2)
s = s.replace("  var APP_VERSION = 'V67';", "  var APP_VERSION = 'V68';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V68 aplicado')

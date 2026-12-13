"""V84 (13 dez 2026): pontos ao vivo como a FPL. Durante a jornada a FPL não faz substituições automáticas nem
passa a braçadeira ao vice (só no fim da jornada); a app fazia-as logo e dava, por exemplo, 33 ao Filipe Borges
quando a FPL dizia 27. Agora `avTeam(e)` só as aplica com `AV.d.finished`; antes disso devolve `proj` (a equipa
com as substituições previstas) e o Ao vivo mostra-as como «previstas».
Uso (a partir da raiz, depois do patch83.py): python3 _build/patches/patch84.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep("  function avTeam(e) {\n    const x = AV.d && AV.d.entries[e]; if (!x) return null;",
    "  function avTeam(e, final) {\n    const x = AV.d && AV.d.entries[e]; if (!x) return null;\n"
    "    // V84: como a FPL — substituições automáticas e braçadeira do vice só no fim da jornada (antes: «previstas», em proj)\n"
    "    const fim = !!(final || AV.d.finished);")
rep("    if (!bb) {\n      // substituições automáticas pela ordem do onze",
    "    if (!bb && fim) {\n      // substituições automáticas pela ordem do onze")
rep("    const active = cap && count.includes(cap) && !avOut(cap) ? cap : vice && count.includes(vice) && !avOut(vice) ? vice : null;",
    "    const active = !fim ? (cap && count.includes(cap) ? cap : null) : cap && count.includes(cap) && !avOut(cap) ? cap : vice && count.includes(vice) && !avOut(vice) ? vice : null;")
rep("            playing: count.filter(p => p.st === 2).length, toPlay: count.filter(p => p.st === 1).length};\n  }\n  function avLeague() {",
    "            playing: count.filter(p => p.st === 2).length, toPlay: count.filter(p => p.st === 1).length, fim, proj: fim ? null : avTeam(e, true)};\n  }\n  function avLeague() {")
rep("        ${t.subs.length ? `<p class=\"note\">Substituições automáticas: ${t.subs.map(([b, o]) => `${b.name} por ${o.name}`).join(', ')}. Só contam quando o jogo de quem sai acaba sem ele ter jogado.</p>` : ''}",
    "        ${t.subs.length ? `<p class=\"note\">Substituições automáticas: ${t.subs.map(([b, o]) => `${b.name} por ${o.name}`).join(', ')}.</p>` : ''}"
    "${t.proj && (t.proj.subs.length || t.proj.active !== t.active) ? `<p class=\"note\">Previstas para o fim da jornada (a FPL só as faz quando a jornada acaba): ${[...t.proj.subs.map(([b, o]) => `${b.name} por ${o.name}`), ...(t.proj.active && t.proj.active !== t.active ? [`braçadeira para o ${t.proj.active.name}`] : [])].join(', ')} — ficarias com <b>${t.proj.net}</b> pts.</p>` : ''}")
rep("  var APP_VERSION = 'V83';", "  var APP_VERSION = 'V84';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V84 aplicado')

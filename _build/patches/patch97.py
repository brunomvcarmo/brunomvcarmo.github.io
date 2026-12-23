"""V97 (23 dez 2026): melhorar o que já existe (tabelas cortadas, calendário em grelha, linha de jogador única, um só botão para as
partes, explicações num «?»). Aplica-se ao index.html da V96; recusa correr duas vezes."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE.parents[1] / 'index.html'
s = H.read_text(encoding='utf-8')
assert '/* ===== V97:' not in s, 'o patch97 já foi aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:100], s.count(a))
    s = s.replace(a, b)


def corta(ini, fim, novo, dentro=None):
    global s
    assert s.count(ini) == 1, (ini[:100], s.count(ini))
    i = s.index(ini); j = s.index(fim, i)
    s = s[:i] + novo + s[j:]


# ---------- linha de jogador (playerCard curto) ----------
corta("    if (!full) {\n      return `<article class=\"${cls}\" data-pid", "    const [lo, hi] = range80(p, gi)", """    if (!full) {   // V97: a mesma linha da Pesquisa. big = [valor, rótulo, classe]; fx: false esconde os jogos; more = texto que abre em «Porquê»
      const pr = pricePressure(p), plain = String(o.note || '').replace(/<[^>]+>/g, ''), long = plain.length > 90, more = o.more || (long ? o.note : ''), big = o.big || [f1(ep), `pts J${HZ[gi]}`];
      const fxs = o.fx === false ? '' : `<span class="v94-fx">${HZ.map(g => { const x = fxLabel(p, g); return `<span class="k${x.d}" title="J${g}: ${x.txt}">${x.txt === 'sem jogo' ? '—' : x.txt.split(' + ').map(t => t.slice(0, 3)).join('+')}</span>`; }).join('')}</span>`;
      return `<article class="${cls} v97" data-pid="${p.id}" tabindex="0" role="button" aria-label="${label}">${shirtSvg(p.team, p.cls)}<div class="v97-i"><div class="v97-n"><b class="pc-nm">${shortName(p.name)}</b>${tags.replace('>no plantel<', '>teu<')}<span class="v94-rp">£${p.price.toFixed(1)}M${pr.lvl ? `<i class="v94-pr ${pr.lvl > 0 ? 'up' : 'dn'}">${pr.lvl > 0 ? '▲' : '▼'}</i>` : ''}</span></div>
        ${fxs}${o.note && !long ? `<div class="v97-t">${o.note}</div>` : ''}${o.extra ? `<div class="v97-x">${o.extra}</div>` : ''}${more ? `<details class="v97-m"><summary>Porquê</summary>${more}</details>` : ''}</div>
        <div class="v97-v ${big[2] || ''}"><b>${big[0]}</b>${big[1] ? `<small>${big[1]}</small>` : ''}</div></article>`;
    }
""")
# Em forma
rep("return {mine: MINE_NAMES.has(p.name), note: h.note || '', extra: `<b>${sumRecent(h.recentGwPoints, 3)}</b> pts<br><span class=\"note\">J${lastGw - 2}-J${lastGw}: ${pts.join('+')}</span>`}; })}",
    "return {big: [sumRecent(h.recentGwPoints, 3), 'pts'], note: `${pts.join(' + ')} nas J${lastGw - 2}-J${lastGw}`}; })}")
# Preços: o que vai mexer primeiro
corta("    el.innerHTML = playerCards(ps, fp => {\n      const {sig, label}", "  renderPriceSignals('price-body', ALL_PLAYERS", """    const X = ps.map(p => ({p, x: pricePressure(p)})).sort((a, b) => Math.abs(b.x.per1) - Math.abs(a.x.per1));
    const sec = (t, f) => { const L = X.filter(f); return L.length ? `<h3 class="v97-h">${t}</h3>` + playerCards(L.map(o => o.p), (p, i) => { const x = L[i].x, st = Math.abs(x.lvl) === 2 ? 'deve' : 'pode';
      return {mine: false, fx: false, big: x.lvl > 0 ? [`<span class="up">▲ ${st} subir</span>`, '', 'txt'] : x.lvl < 0 ? [`<span class="dn">▼ ${st} descer</span>`, '', 'txt'] : ['<small>estável</small>', '', 'txt'],
        note: p.cch ? `já ${p.cch > 0 ? 'subiu' : 'desceu'} £${Math.abs(p.cch / 10).toFixed(1)}M nesta jornada` : '', more: `${p.tin.toLocaleString('pt-PT')} compras e ${p.tout.toLocaleString('pt-PT')} vendas nesta jornada. Posse na FPL: ${p.own.toFixed(1)}%. Desde o início da época: ${p.ccs ? `${p.ccs > 0 ? '+' : '−'}£${(Math.abs(p.ccs) / 10).toFixed(1)}M` : 'igual'}.`}; }) : ''; };
    el.innerHTML = sec('Podem descer', o => o.x.lvl < 0) + sec('Podem subir', o => o.x.lvl > 0) + sec('Estáveis', o => !o.x.lvl);
  }
""")
# Lesões
i = s.index("    const injCard = p => ({note: `${av58RetTxt(p)}"); j = s.index("\n", i)
s = s[:i] + """    const injCard = p => { const a = av58(p) || {}, v = mine.has(p.id) && av58Verdict(p, curMgr()), m = [a.inj ? (AVAIL_PRED.tpt || {})[a.inj.ty] : '', a.web ? 'com notícias da semana' : ''].filter(Boolean).join(' · ');
      return {fx: false, note: `${av58RetTxt(p)}${m ? ' · ' + m : ''}`, more: v ? v.txt : '', extra: av58Strip(p)}; };""" + s[j:]
rep("return {note: `${head}${p.status !== 's'", "return {fx: false, note: `${head}${p.status !== 's'")
rep("const lim = AV58L.more ? 400 : 24;", "const lim = AV58L.more ? 400 : 10;")
# Onde a app discorda
rep("const card = d => ({gi, note: dis59Note(d), tags: dis59Tags(d)});", "const card = d => ({gi, fx: false, big: [d59(d.mine), `sites ${d59(d.cons)}`], more: dis59Note(d), tags: dis59Tags(d)});   // V97")
rep("(p, i) => ({gi: s0, note: dis59Note(L[i]), tags: dis59Tags(L[i])}))", "(p, i) => ({gi: s0, fx: false, big: [d59(L[i].mine), `sites ${d59(L[i].cons)}`], more: dis59Note(L[i]), tags: dis59Tags(L[i])}))")
# O que a liga tem e tu não
i = s.index("    document.getElementById('liga-template-gaps').innerHTML = `\n"); j = s.index("    `;\n", i) + len("    `;\n")
s = s[:i] + """    // V97: #liga-template-gaps é o v97Gaps (para o gestor escolhido)
""" + s[j:]

# ---------- partes num só botão ----------
rep("""    return `<div class="v72-segwrap"><div class="seg v72-seg\"""", """    const many = seg.length > 3 || seg.reduce((n, x) => n + x[0].length, 0) > 34;   // V97
    return `<div class="v72-segwrap${many ? ' v97-many' : ''}">${many ? `<label class="v97-sel"><span>A ver</span><select data-v97="${v}/${s}">${seg.map(([lab], i) => `<option value="${i}"${i === cur ? ' selected' : ''}>${lab}</option>`).join('')}</select></label>` : ''}<div class="seg v72-seg\"""")
rep("    sv.querySelectorAll('[data-v72]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.g === g)));\n", "    sv.querySelectorAll('[data-v72]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.g === g)));\n    sv.querySelectorAll('[data-v97]').forEach(x => { x.value = String(g); });\n")

# ---------- calendário das equipas ----------
i = s.index('<div class="sec-div">Calendário J<span class="gw-n">8</span>'); j = s.index('<div class="sec-div">Perfil do capitão</div>', i)
s = s[:i] + '''        <section class="card" id="v97-calc">
          <h2>Quem tem o calendário mais fácil</h2>
          <p class="note" style="margin:4px 0 0">Do mais fácil para o mais difícil. A roxo, clubes com jogadores teus. MAIÚSCULAS = em casa.</p>
          <div id="v97-cal"></div>
          <div class="fdr-legend" id="fdr-legend-2" style="margin-top:12px"></div>
        </section>
''' + s[j:]
corta('  function renderFixtureSwing() {\n', '  renderFixtureSwing();\n', '  function renderFixtureSwing() {}   // V97: v97Cal\n')

# ---------- tabelas ----------
rep('<span class="player-name" data-pid="${p.id}">${p.name}</span>${p === t.active ?', '<span class="player-name" data-pid="${p.id}">${shortName(p.name)}</span>${p === t.active ?')
rep('<span class="player-name" data-pid="${p.id}">${p.name}</span>${mine ? \' <span class="tag mine">tens</span>\'', '<span class="player-name" data-pid="${p.id}">${shortName(p.name)}</span>${mine ? \' <span class="tag mine">tens</span>\'')
rep("                <td><b>${c.name}</b></td>\n                <td class=\"mono\">${c.count}/20", "                <td><b>${shortName(c.name)}</b></td>\n                <td class=\"mono\">${c.count}/20")
rep("A.c, B.c, null, null)}", "shortName(A.c), shortName(B.c), null, null)}")
rep("pa.g1.cap.name, pb.g1.cap.name, null, null)}", "shortName(pa.g1.cap.name), shortName(pb.g1.cap.name), null, null)}")
i = s.index("    document.getElementById('liga-budgets').innerHTML = `"); j = s.index('</table>', i); T = s[i:j]
for a, b in (('<table class="form">', '<table class="form no-cards">'), ('<th class="num">Valor de mercado</th><th class="num">Orçamento real</th><th class="num">Lucro preso</th><th class="num">No banco</th><th>Chips usados</th><th>Chips disponíveis (1.ª metade)</th>', '<th class="num">Custa hoje</th><th class="num">Vende por</th><th class="num hm">Lucro preso</th><th class="num">Banco</th><th class="hm">Chips usados</th><th class="hm">Chips disponíveis (1.ª metade)</th>'),
             ('<td class="mono num">${r.bud ? (r.bud.market - r.bud.real', '<td class="mono num hm">${r.bud ? (r.bud.market - r.bud.real'), ('<td class="note">${r.used', '<td class="note hm">${r.used'), ('<td class="note">${r.available', '<td class="note hm">${r.available'),
             ("<span class=\"tag mine\">tu</span>' : ''}</td>", "<span class=\"tag mine\">tu</span>' : ''}<span class=\"bud-c\">${r.available.length ? 'por usar: ' + r.available.join(', ') : 'chips todas usadas'}</span></td>")):
    assert T.count(a) == 1, a
    T = T.replace(a, b)
s = s[:i] + T + s[j:]
rep('<li><b>Valor de mercado</b> —', '<li><b>Custa hoje</b> (valor de mercado) —'); rep('<li><b>Orçamento real</b> —', '<li><b>Vende por</b> (orçamento real) —')
rep('&lt;1,5</span><span class="hm h2">1,5-2,5</span><span class="hm h3">2,5-3,5</span><span class="hm h4">3,5-4,5</span><span class="hm h5">4,5+', '&lt;1.5</span><span class="hm h2">1.5-2.5</span><span class="hm h3">2.5-3.5</span><span class="hm h4">3.5-4.5</span><span class="hm h5">4.5+')
m = re.search(r'<p class="prose" style="margin-top:12px">Três jogadores premium.*?</p>', s); assert m
s = s[:m.start()] + '<p class="prose" style="margin-top:12px" id="v97-bud"></p>' + s[m.end():]

rep("  function v52Gaps() {\n    const mine = new Set(SQUAD_STATE.bruno.players", "  function v52Gaps(mgr) {\n    const mine = new Set(SQUAD_STATE[mgr || 'bruno'].players")
rep('<h2>Picks populares que o Bruno não tem</h2>', '<h2>O que a liga tem e tu não</h2>'); rep('Os jogadores mais comuns na liga fora do plantel do Brunorussia FC</div>', 'Os mais usados pelos 20 gestores que não estão no teu plantel</div>')

# ---------- pequenos textos ----------
rep('Esbatidos: os ${P.both} que os dois têm (anulam-se).', "Esbatidos: ${P.both === 1 ? 'o jogador' : `os ${P.both}`} que os dois têm (${P.both === 1 ? 'anula-se' : 'anulam-se'}).")
rep('${P.both} jogadores em comum (esses anulam-se).', "${P.both === 1 ? '1 jogador em comum (anula-se)' : `${P.both} jogadores em comum (anulam-se)`}.")
rep(' e UEFA (research/cups.json).', ' e UEFA.'); rep(', guardados jornada a jornada (history/points-J…).', ', guardados jornada a jornada.')
rep('"Transf. (J)" é o saldo de transferências da jornada entre todos os gestores da FPL. "Desde o início" é quanto o preço mudou desde o arranque da época. O sinal lê o saldo de transferências: muita procura costuma anteceder uma subida.', 'O sinal compara as compras e as vendas da jornada entre todos os gestores da FPL com a posse do jogador: muita procura costuma dar uma subida, muitas vendas uma descida. «Deve» é um sinal forte, «pode» é um sinal mais fraco.')
rep('<h2>Orçamento do Marco</h2>', '<h2 style="margin-bottom:12px">Orçamento do Marco</h2>')
rep("label:'Budget', sub", "label:'Baratos', sub")
rep(', de uma cópia pública da API oficial da FPL, validada contra a API jogador a jogador.</p>', ', dos dados oficiais da FPL.</p>')
rep("de capitães. A moldura marca a sugestão.</div></div></div>\n      <div class=\"table-scroll\"><div class=\"hm-grid\" style=\"", "de capitães. A moldura marca a sugestão.</div></div></div>\n      <div class=\"table-scroll\"><div class=\"hm-grid\" style=\"--k:${oppCaps.length};")

# ---------- CSS, JS, tutorial e versão ----------
rep('</style>', (HERE / 'v97.css').read_text(encoding='utf-8') + '</style>')
NAV = '  // ===== Navegação: menu lateral (áreas) + sub-abas (temas dentro de cada área) =====\n'
rep(NAV, (HERE / 'v97.js').read_text(encoding='utf-8') + NAV)
A = "    try { if (typeof V86_READY !== 'undefined' && V86_READY) v86Refresh(); }"
rep(A, "    try { if (typeof V97_READY !== 'undefined' && V97_READY) v97Refresh(); } catch (e) { console.error(e); }   // V97\n" + A)
m = re.search(r"      \{id: 'valores96', ", s)
s = s[:m.start()] + "      {id: 'simples97', ix: 'avancado/equipas', since: 'V97', sel: '#v97-calc', t: 'Mais fácil de encontrar', d: () => 'O calendário dos 20 clubes cabe num ecrã. No telemóvel, as partes de cada separador estão num só botão («A ver»), as listas de jogadores são todas iguais e as explicações abrem no «?».'},\n" + s[m.start():]
rep("  var APP_VERSION = 'V96';", "  var APP_VERSION = 'V97';")
H.write_text(s, encoding='utf-8', newline='\n')
print('V97 aplicado')

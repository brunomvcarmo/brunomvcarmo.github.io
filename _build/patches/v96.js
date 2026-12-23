  // ===================================================================
  // V96 (23 dez 2026): os três valores do plantel de cada gestor na folha dele (pedido do Bruno): por quanto comprou,
  // quanto custa hoje e por quanto vende. Preços de compra oficiais das transferências (rivals.json); quem está desde o
  // início conta ao preço de arranque. As trocas de um Free Hit não contam (o plantel volta ao que era).
  // ===================================================================
  var V96_SP = new Map(POOL24.map(r => [r.id, +(r.p - (r.cs || 0) / 10).toFixed(1)]));   // preço de arranque
  function v96Items(e) {
    const own = e === CMP_ENTRY.bruno ? 'bruno' : e === CMP_ENTRY.marco ? 'marco' : null;
    if (own) return {exact: true, bank: SQUAD_STATE[own].bank, items: SQUAD_STATE[own].players.map(x => ({p: FULL_POOL_BY_ID[x.id], buy: x.buy})).filter(x => x.p)};
    const D = typeof RIVF !== 'undefined' && RIVF && RIVF.data && RIVF.data.entries ? RIVF.data.entries[e] : null; if (!D) return null;
    const fh = new Set((D.chips || []).filter(c => c[0] === 'freehit').map(c => +c[1])), last = Math.max(...Object.keys(D.gws).map(Number)), g = fh.has(last) ? last - 1 : last, G = D.gws[g], h = (D.history || []).find(x => x[0] === last);
    if (!G || !h) return null;
    const buy = {}; D.transfers.filter(t => t[0] <= last && !fh.has(+t[0])).sort((a, b) => (a[5] < b[5] ? -1 : 1)).forEach(t => { buy[t[1]] = t[3] / 10; });
    const items = [...G.s, ...G.b].map(id => FULL_POOL_BY_ID[id]).filter(Boolean).map(p => ({p, buy: buy[p.id] != null ? buy[p.id] : V96_SP.get(p.id)}));
    return items.length === 15 ? {exact: true, bank: h[5] / 10, items} : null;
  }
  function v96Vals(e) {
    let V = v96Items(e);
    if (!V) { const b = v96BO(e, LEAGUE_SQUADS); V = {exact: false, bank: b.bank, items: b.stuck.map(x => ({p: x.p, buy: x.buy}))}; }
    const items = V.items.map(x => ({p: x.p, buy: x.buy, now: x.p.price, sell: sellPrice(x.buy, x.p.price)})), sum = k => +items.reduce((s, x) => s + x[k], 0).toFixed(1);
    return {items, bank: V.bank, exact: V.exact, buy: sum('buy'), now: sum('now'), sell: sum('sell')};
  }
  // os «Orçamentos da liga» passam a usar os mesmos preços de compra
  var v96BO = budgetOf;
  budgetOf = function (e, LS) {
    const V = v96Items(+e); if (!V) return v96BO(e, LS);
    const stuck = V.items.map(x => { const sell = sellPrice(x.buy, x.p.price); return {p: x.p, buy: x.buy, sell, lost: +(x.p.price - sell).toFixed(1)}; }).sort((a, b) => b.lost - a.lost), s = f => stuck.reduce((t, x) => t + f(x), 0) + V.bank;
    return {market: +s(x => x.p.price).toFixed(1), real: +s(x => x.sell).toFixed(1), bank: V.bank, exact: true, stuck};
  };
  function v96Html(e) {
    const V = v96Vals(e), bk = V.bank, F = v => v.toFixed(1), cell = (l, v) => `<div><span class="l">${l}</span><b>£${F(v + bk)}M</b><span class="c">${F(v)} + ${F(bk)} banco</span></div>`, at = window.__LIVE && window.__LIVE.generated;
    const L = V.items.slice().sort((a, b) => POS_ORDER[a.p.cls] - POS_ORDER[b.p.cls] || b.now - a.now);
    return `<div class="v96"><div class="v96-3">${cell('Comprou por', V.buy)}${cell('Custa hoje', V.now)}${cell('Vende por', V.sell)}</div>
      <details><summary>Ver a conta, jogador a jogador</summary><p class="note">«Custa hoje» é o valor de equipa que a FPL mostra. «Vende por» é o que tem para gastar se vender tudo: a FPL só devolve metade da subida de preço.${at ? ` Preços de ${fmtQuando(at)}.` : ''}${V.exact ? '' : ' Valores aproximados: faltam os preços a que comprou.'}</p>
      <table><thead><tr><th>Jogador</th><th>Comprou</th><th>Hoje</th><th>Vende</th></tr></thead><tbody>${L.map(x => `<tr><td data-pid="${x.p.id}">${nwEsc(shortName(x.p.name))}</td><td>${x.buy.toFixed(1)}</td><td class="${x.now > x.buy + .01 ? 'up' : x.now < x.buy - .01 ? 'dn' : ''}">${x.now.toFixed(1)}</td><td>${x.sell.toFixed(1)}</td></tr>`).join('')}</tbody><tfoot><tr><td>Os 15</td><td>${F(V.buy)}</td><td>${F(V.now)}</td><td>${F(V.sell)}</td></tr><tr><td>Banco</td><td>${F(bk)}</td><td>${F(bk)}</td><td>${F(bk)}</td></tr><tr class="t"><td>Total</td><td>${F(V.buy + bk)}</td><td>${F(V.now + bk)}</td><td>${F(V.sell + bk)}</td></tr></tfoot></table></details></div>`;
  }
  var v96H = v78Html;
  v78Html = function (e) { const h = v96H(e); try { return h.replace('<div class="seg v78-tabs"', () => v96Html(+e) + '<div class="seg v78-tabs"'); } catch (err) { console.error(err); return h; } };
  function v96Refresh() { try { renderLigaBudgets(); } catch (e) { console.error(e); } }
  var V96_READY = true;
  v96Refresh();

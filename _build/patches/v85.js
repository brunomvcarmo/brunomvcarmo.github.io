  // ===================================================================
  // V85 (15 dez 2026): «haja sempre o campo» (pedido do Bruno) — onde a app propõe uma equipa, mostra-a num campo:
  // Equipa para ganhar a… (o teu onze proposto, com quem entra marcado, ao lado do do rival), Capitão para o H2H
  // (os dois onzes com o capitão de cada um) e a equipa do Wildcard / Free Hit no cartão da jornada.
  // ===================================================================
  function v85Side(t) {
    // t = {title, cls, xi, bench, cap, vice, val, mark, dim}
    const tok = p => `<button type="button" class="dp${t.dim && t.dim(p) ? ' same' : ''}${t.mark && t.mark(p) ? ' v78-new' : ''}" data-pid="${p.id}" aria-label="${nwEsc(p.name)}">${t.cap && t.cap.id === p.id ? '<i class="dp-c">C</i>' : t.vice && t.vice.id === p.id ? '<i class="dp-c v">V</i>' : ''}${shirtSvg(p.team, p.cls)}<span class="dp-n">${nwEsc(shortName(p.name))}</span><span class="dp-v">${t.val(p)}</span></button>`;
    return `<div class="dp-side v78-pitch ${t.cls || ''}">${t.title ? `<div class="dp-h">${nwEsc(t.title)}</div>` : ''}<div class="dp-pitch">${['fwd', 'mid', 'def', 'gk'].map(c => `<div class="dp-row">${t.xi.filter(p => p.cls === c).map(tok).join('')}</div>`).join('')}</div>
      ${t.bench && t.bench.length ? `<div class="dp-bench">${t.bench.map(tok).join('')}</div>` : ''}</div>`;
  }
  const v85Ep = p => f1(epAt(p, 0));
  function v85Two(A, B) { return `<div class="dp-wrap v85-two">${v85Side(A)}${v85Side(B)}</div>`; }

  // ---------- Equipa para ganhar a… ----------
  function v85Cut(h, marker, rep) {
    const i = h.indexOf(marker); if (i < 0) return h;
    const a = h.lastIndexOf('<section', i), b = h.indexOf('</section>', i); if (a < 0 || b < 0) return h;
    return h.slice(0, a) + rep + h.slice(b + 10);
  }
  var v85WH = winHtml;
  winHtml = function (X) {
    let h = v85WH(X);
    try {
      const {mode, after, rivals} = X, R0 = rivals && rivals[0], g = HZ[0];
      const insIds = new Set((after.ins || []).map(p => p.id));
      const mine = {title: 'Tu', cls: curMgr(), xi: after.xi, bench: after.bench || [], cap: after.cap, vice: after.vice, val: v85Ep, mark: p => insIds.has(p.id)};
      const legend = `${insIds.size ? 'Contorno amarelo = quem entra. ' : ''}Números = pontos esperados na J${g} (o capitão sem dobrar).`;
      if (mode === 'h2h' && R0) {
        const oCap = R0.caps.slice().sort((a, b) => b.w - a.w)[0].cap, theirs = new Set([...R0.xi, ...(R0.bench || [])].map(p => p.id)), ours = new Set([...after.xi, ...(after.bench || [])].map(p => p.id));
        mine.dim = p => theirs.has(p.id);
        const him = {title: R0.L.m.split(' ')[0], xi: R0.xi, bench: R0.bench || [], cap: oCap, val: v85Ep, dim: p => ours.has(p.id)};
        const sec = `<section class="card v85-card"><div class="card-head"><div><h2>O teu onze e o de ${nwEsc(R0.L.m)} na J${g}</h2><div class="card-sub">O teu: escolhido para o objetivo (o banco pela ordem das substituições). O dele: ${v52After() ? `onze e capitão reais da J${g}` : `onze da J${GW_META.last} e capitão provável`} (${R0.caps.map(c => `${shortName(c.cap.name)} ${winPct(c.w)}`).join(' · ')}). Esbatidos: os que os dois têm.</div></div></div>
          ${v85Two(mine, him)}<p class="note">${legend}</p></section>`;
        h = v85Cut(h, `<h2>O teu onze para a J${g}</h2>`, sec);
        h = v85Cut(h, `<h2>A equipa de ${R0.L.m}</h2>`, '');
      } else {
        const sec = `<section class="card v85-card"><div class="card-head"><div><h2>O teu onze para a J${g}</h2><div class="card-sub">Escolhido para o objetivo; o banco pela ordem das substituições.</div></div></div>
          <div class="v85-one">${v85Side(mine)}</div><p class="note">${legend}</p></section>`;
        h = v85Cut(h, `<h2>O teu onze para a J${g}</h2>`, sec);
      }
    } catch (e) { console.error(e); }
    return h;
  };

  // ---------- Capitão para o H2H ----------
  function v85CapPitch() {
    const main = document.getElementById('caph2h-main'); if (!main || main.querySelector('.v85-cap')) return;
    const D = capH2HData(); if (!D) return;
    const mb = D.myCaps[D.best], oc = D.oppCaps[D.likely].p;
    const mySq = applyMoves(squadOf(D.mgr).filter(Boolean), D.mv || []), MX = pickXi(mySq, 0);
    const oSq = (RIVF && RIVF.predH2H) ? rivfSquad(D.oe) : [...D.O.s, ...D.O.b].map(id => FULL_POOL_BY_ID[id]).filter(Boolean), OX = pickXi(oSq, 0);
    const myIds = new Set(D.myXi.map(p => p.id)), opIds = new Set(D.oppXi.map(p => p.id));
    const mvIn = new Set((D.mv || []).map(m => m.in));
    const html = `<div class="v85-cap"><h3 style="margin:14px 0 4px">Os dois onzes</h3>
      ${v85Two({title: D.mgr === 'marco' ? 'Marco' : 'Bruno', cls: D.mgr, xi: D.myXi, bench: [...MX.benchGk, ...MX.benchOut].filter(p => !myIds.has(p.id)), cap: mb, val: v85Ep, dim: p => opIds.has(p.id), mark: p => mvIn.has(p.id)},
               {title: String(D.O.m || 'Adversário').split(' ')[0], xi: D.oppXi, bench: [...OX.benchGk, ...OX.benchOut].filter(p => !opIds.has(p.id)), cap: oc, val: v85Ep, dim: p => myIds.has(p.id)})}
      <p class="note">C = o capitão sugerido para ti e o capitão ${v52After() ? 'real' : 'mais provável'} dele. Esbatidos: os titulares que os dois têm (anulam-se).${mvIn.size ? ' Contorno amarelo = quem entra com a troca sugerida.' : ''} Números = pontos esperados na J${HZ[0]}.</p></div>`;
    const hist = main.querySelector('svg.hist');
    if (hist) hist.insertAdjacentHTML('afterend', html); else main.insertAdjacentHTML('beforeend', html);
  }
  var v85RCH = renderCapH2H;
  renderCapH2H = function () { v85RCH(); try { v85CapPitch(); } catch (e) { console.error(e); } };

  // ---------- Equipa do Wildcard / Free Hit no cartão da jornada ----------
  function v85HeroPitch() {
    const mgr = curMgr(), M = SUGGESTED_MOVES[mgr] || {}, cp = (typeof chipPlanFor === 'function' ? chipPlanFor(mgr) : CHIP_PLAN)[GW_META.next] || {};
    const k = (cp.chip === 'fh' || cp.chip === 'wc') && !cp.used && Array.isArray(M[cp.chip]) ? cp.chip : null;
    document.querySelectorAll('.sug-hero').forEach(hero => {
      const row = [...hero.querySelectorAll('.sh-row')].find(r => (r.querySelector('.sh-k') || {}).textContent === 'Equipa');
      if (!row || !k || hero.querySelector('.v85-hero')) return;
      const team = M[k].map(id => FULL_POOL_BY_ID[id]).filter(Boolean); if (team.length !== 15) return;
      const X = pickXi(team, 0), cur = new Set(squadOf(mgr).filter(Boolean).map(p => p.id));
      const cap = (M.cap && FULL_POOL_BY_ID[M.cap]) || X.cap, vice = (M.vice && FULL_POOL_BY_ID[M.vice]) || X.vice;
      const sv = row.querySelector('.sh-v'); if (sv && sv.textContent.includes('£')) sv.textContent = sv.textContent.slice(sv.textContent.indexOf('£'));
      row.insertAdjacentHTML('afterend', `<div class="v85-hero">${v85Side({xi: X.xi, bench: [...X.benchGk, ...X.benchOut], cap, vice, val: v85Ep, mark: p => !cur.has(p.id)})}<p class="note">Contorno amarelo = quem entra (${team.filter(p => !cur.has(p.id)).length} novos). Números = pontos esperados na J${GW_META.next}.</p></div>`);
    });
  }
  var v85RSH = renderSugHero;
  renderSugHero = function () { v85RSH(); try { v85HeroPitch(); } catch (e) { console.error(e); } };

  function v85Refresh() {
    try { v85HeroPitch(); } catch (e) { console.error(e); }
    try { lazyRender('semana/capitao', renderCapH2H); } catch (e) { console.error(e); }
    try { lazyRender('competicao/ganhar', renderWin); } catch (e) { console.error(e); }
  }
  var V85_READY = true;
  v85Refresh();

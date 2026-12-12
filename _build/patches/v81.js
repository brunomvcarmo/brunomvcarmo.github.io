  // ===================================================================
  // V81 (12 dez 2026): depois do deadline a app inteira passa para a jornada escolhida.
  // Folha do gestor (V78): «J<next> · escolheu» (equipa real com pontos esperados; ao vivo quando os jogos
  // começam; final quando acabam) e «J<next-1> · jogou». Títulos que ficavam na jornada anterior (Capitães da
  // liga, análise do adversário H2H, nota do capitão no H2H) passam para a jornada das equipas.
  // ===================================================================
  function v81Live(g) { return AV.d && +AV.d.event === g && (AV.d.fixtures || []).some(f => f.s) ? AV.d : null; }
  function v81Gw(e, g) {
    const L = LEAGUE_SQUADS[e], D = RIVF && RIVF.data && RIVF.data.entries ? RIVF.data.entries[e] : null, G = D && D.gws ? D.gws[g] : null;
    const cur = g === (GW_META.squadsGw || GW_META.last);
    if (!G && !cur) return null;
    const ids = G ? {s: G.s, b: G.b} : {s: L.s, b: L.b};
    const xi = ids.s.map(id => FULL_POOL_BY_ID[id]).filter(Boolean), bench = ids.b.map(id => FULL_POOL_BY_ID[id]).filter(Boolean);
    const capP = G && G.c ? FULL_POOL_BY_ID[G.c] : xi.find(p => p.name === L.c), viceP = G && G.v ? FULL_POOL_BY_ID[G.v] : xi.find(p => p.name === L.vc);
    const chip = (G ? G.chip : L['chip' + g]) || null;
    const H = D ? (D.history || []).find(h => h[0] === g) : null, tr = D ? (D.transfers || []).filter(t => t[0] === g) : null;
    return {g, xi, bench, capP, viceP, chip, mult: chip === '3xc' ? 3 : 2, H, tr};
  }
  function v81Trf(A) {
    if (A.tr == null) return '';
    const all = A.tr.map(t => { const o = FULL_POOL_BY_ID[t[2]], n = FULL_POOL_BY_ID[t[1]]; return o && n ? `<span data-pid="${o.id}">${nwEsc(shortName(o.name))}</span> → <b data-pid="${n.id}">${nwEsc(shortName(n.name))}</b>` : ''; }).filter(Boolean);
    const txt = all.length ? all.slice(0, 6).join(' · ') + (all.length > 6 ? ` · e mais ${all.length - 6}` : '') : 'nenhuma';
    return `<p class="v78-line"><span class="v78-k">Trocas na J${A.g}</span><span>${A.chip === 'freehit' || A.chip === 'wildcard' ? `${CHIP_PT[A.chip]}: ` : ''}${txt}</span></p>`;
  }
  // a jornada das equipas (o deadline já passou): pontos esperados, ao vivo ou finais
  function v81Now(e) {
    const g = GW_META.next, A = v81Gw(e, g); if (!A) return '';
    const live = v81Live(g), fin = live && live.finished;
    let t = null; try { t = jespCalc().T.find(x => x.e === e); } catch (err) {}
    const val = live
      ? p => { const a = live.el[p.id], v = a ? a[0] + (a[2] || 0) : 0; return String(p === A.capP ? v * A.mult : v); }
      : p => f1(epAt(p, 0) * (p === A.capP ? A.mult : 1));
    const hit = A.H ? A.H[4] : 0, chipTxt = A.chip ? (CHIP_PT[A.chip] || A.chip) : 'sem chip';
    const head = live && t && t.liveNow != null
      ? `<span><b>${t.liveNow}</b> pts ${fin ? 'na' : 'até agora na'} J${g}${hit ? ` (−${hit} de hits)` : ''}</span>${fin ? '' : `<span>≈<b>${f1(t.gw)}</b> no fim</span>`}`
      : `<span>≈<b>${t ? f1(t.gw) : '—'}</b> pts esperados na J${g}${hit ? ` (já com −${hit} de hits)` : ''}</span>${t ? `<span><b>${t.gRank}.º</b> da liga na jornada</span>` : ''}`;
    return `<div class="v78-sum">${head}<span>Capitão <b>${A.capP ? nwEsc(shortName(A.capP.name)) : '—'}</b></span><span>${nwEsc(chipTxt)}</span></div>
      ${v78Pitch(A.xi, A.bench, val, {cap: A.capP && A.capP.id, vice: A.viceP && A.viceP.id})}
      ${v81Trf(A)}
      <p class="note v78-n">A equipa que ele escolheu para a J${g} (o deadline já passou). Números no campo = ${live ? `pontos ${fin ? '' : 'ao vivo '}de cada um` : 'pontos esperados de cada um'}, o capitão já a ${A.mult === 3 ? 'triplicar' : 'dobrar'}${A.chip === 'bboost' ? '; com o Bench Boost o banco também conta' : ''}.</p>`;
  }
  // a jornada anterior, já jogada
  function v81Prev(e) {
    const g = GW_META.next - 1, A = v81Gw(e, g); if (!A) return '';
    const val = p => { const v = (p.ptsGw || [])[g - 1]; return v == null ? '—' : String(p === A.capP ? v * A.mult : v); };
    const chipTxt = A.chip ? (CHIP_PT[A.chip] || A.chip) : 'sem chip';
    return `<div class="v78-sum"><span><b>${A.H ? A.H[1] : '—'}</b> pts na J${g}${A.H && A.H[4] ? ` (−${A.H[4]} de hits)` : ''}</span><span>Capitão <b>${A.capP ? nwEsc(shortName(A.capP.name)) : '—'}</b></span><span>${nwEsc(chipTxt)}</span></div>
      ${v78Pitch(A.xi, A.bench, val, {cap: A.capP && A.capP.id, vice: A.viceP && A.viceP.id})}
      ${v81Trf(A)}
      <p class="note v78-n">Números no campo = pontos de cada um na J${g}, o capitão já a ${A.mult === 3 ? 'triplicar' : 'dobrar'}.</p>`;
  }
  function v81Html(e) {
    const L = LEAGUE_SQUADS[e], g = GW_META.next, live = v81Live(g), me = CMP_ENTRY[curMgr()], mine = e === me;
    const row = LEAGUE_STANDINGS.find(r => r.team === L.tn) || {}, myRow = LEAGUE_STANDINGS.find(r => curMgr() === 'marco' ? r.marco : r.mine) || {}, gap = (row.pts || 0) - (myRow.pts || 0);
    const p0 = v81Now(e), p1 = v81Prev(e), tabs = [[`J${g} · ${live ? (live.finished ? 'jogou' : 'a decorrer') : 'escolheu'}`, p0], [`J${g - 1} · jogou`, p1]].filter(x => x[1]);
    if (V78.tab >= tabs.length) V78.tab = 0;
    return `<div class="v74-grab" aria-hidden="true"></div>
      <div class="v78-h"><span class="v78-rk">${row.rank || '—'}.º</span><div><h2 id="v78-t">${nwEsc(L.m)}${mine ? ' <span class="tag mine">tu</span>' : ''}</h2>
        <div class="note">${nwEsc(L.tn)} · ${row.pts != null ? row.pts : L.tot} pts${mine ? '' : ` · ${gap > 0 ? `${gap} à tua frente` : gap < 0 ? `${-gap} atrás de ti` : 'empatado contigo'}`}</div></div>
        <button type="button" class="v74-x" data-v78close aria-label="Fechar">×</button></div>
      <div class="seg v78-tabs" role="tablist" aria-label="Ver">${tabs.map((t, i) => `<button type="button" class="seg-btn" role="tab" data-v78tab="${i}" aria-selected="${V78.tab === i}" aria-pressed="${V78.tab === i}">${t[0]}</button>`).join('')}</div>
      ${tabs.map((t, i) => `<div class="v78-panel"${V78.tab === i ? '' : ' hidden'}>${t[1]}</div>`).join('')}
      <p class="note v81-next">A previsão do que ele vai fazer na J${g + 1} aparece quando a app for atualizada depois desta jornada.</p>
      <div class="v74-ps-a">${!mine ? `<button type="button" class="btn" data-v78frente="${e}">Frente a frente</button><button type="button" class="btn" data-act="rcmp" data-e="${e}">Comparar tudo</button>` : ''}</div>`;
  }
  var v81H = v78Html;
  v78Html = function (e) { if (!v52After()) return v81H(e); try { return v81Html(e); } catch (err) { console.error(err); return v81H(e); } };
  // títulos que ficavam na jornada anterior
  function v81Titles() {
    const after = v52After(), g = GW_META.squadsGw || GW_META.last;
    const lc = document.getElementById('liga-captains'), card = lc && lc.closest('.card');
    if (card) {
      const h = card.querySelector('h2'), sub = card.querySelector('.card-sub');
      if (h) h.textContent = `Capitães na J${g}`;
      if (sub) { if (!sub.dataset.v81) sub.dataset.v81 = sub.textContent; sub.textContent = after ? `A escolha real de cada gestor para a J${g} (o deadline já passou) e os pontos esperados de cada capitão` : sub.dataset.v81; }
    }
    document.querySelectorAll('.card-sub').forEach(s => {
      if (!s.dataset.v81h && /^Plantel real dele na J/.test(s.textContent)) s.dataset.v81h = s.innerHTML;
      if (s.dataset.v81h) s.innerHTML = after ? `Equipa real dele na J${g}: o deadline já passou, já não pode mudar.` : s.dataset.v81h;
    });
  }
  function v81Refresh() { try { v81Titles(); } catch (e) { console.error(e); } const s = document.getElementById('v78-ms'); if (s && !s.hidden && V78.e) try { v78Open(V78.e); } catch (e) {} }
  var V81_READY = true;
  v81Refresh();

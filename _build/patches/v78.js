  // ===================================================================
  // V78 (11 dez 2026): tocar num gestor da Classificação abre uma folha com a equipa que usou na última jornada
  // (campo com os pontos de cada um, capitão, chip e trocas) e a previsão da próxima (equipa prevista com pontos
  // esperados, trocas e capitão prováveis com %, chips por usar e o «perfil» dele). Previsões do rivals.json
  // (no site) ou, sem ele, das regras da app (rivfRule/rivfCaps). Nunca mostrar como certo.
  // ===================================================================
  var V78 = {e: null, tab: 0};
  function v78Entry(r) { const k = Object.keys(LEAGUE_SQUADS).find(x => LEAGUE_SQUADS[x].tn === r.team); return k ? +k : null; }
  function v78Rows() {
    const body = document.getElementById('liga-standings-body'); if (!body) return;
    body.querySelectorAll('tbody tr').forEach((tr, i) => {
      const r = LEAGUE_STANDINGS[i], e = r && v78Entry(r); if (!e) return;
      tr.dataset.v78e = e; tr.classList.add('v78-row');
      const td = tr.children[1]; if (!td || td.querySelector('.v78-open')) return;
      td.insertAdjacentHTML('beforeend', `<button type="button" class="v78-open" data-v78e="${e}" aria-label="Ver a equipa e a previsão de ${nwEsc(r.manager)}">Ver equipa ›</button>`);
    });
  }
  var v78RL = renderLiga;
  renderLiga = function () { v78RL(); try { v78Rows(); } catch (e) { console.error(e); } };
  const v78Pct = x => Math.round(x * 100) + '%';
  function v78Pitch(xi, bench, val, opts) {
    opts = opts || {};
    const tok = p => `<button type="button" class="dp${opts.dim && opts.dim(p) ? ' same' : ''}${opts.mark && opts.mark(p) ? ' v78-new' : ''}" data-pid="${p.id}" aria-label="${nwEsc(p.name)}">${opts.cap === p.id ? '<i class="dp-c">C</i>' : opts.vice === p.id ? '<i class="dp-c v">V</i>' : ''}${shirtSvg(p.team, p.cls)}<span class="dp-n">${nwEsc(shortName(p.name))}</span><span class="dp-v">${val(p)}</span></button>`;
    return `<div class="dp-side v78-pitch"><div class="dp-pitch">${['fwd', 'mid', 'def', 'gk'].map(c => `<div class="dp-row">${xi.filter(p => p.cls === c).map(tok).join('')}</div>`).join('')}</div>
      <div class="dp-bench">${bench.map(tok).join('')}</div></div>`;
  }
  // a jornada que ele jogou (a dos plantéis da app)
  function v78Last(e) {
    const L = LEAGUE_SQUADS[e], g = GW_META.squadsGw || GW_META.last, D = RIVF && RIVF.data, G = D && D.entries && D.entries[e] && D.entries[e].gws ? D.entries[e].gws[g] : null;
    const ids = G ? {s: G.s, b: G.b} : {s: L.s, b: L.b};
    const xi = ids.s.map(id => FULL_POOL_BY_ID[id]).filter(Boolean), bench = ids.b.map(id => FULL_POOL_BY_ID[id]).filter(Boolean);
    const capP = G && G.c ? FULL_POOL_BY_ID[G.c] : xi.find(p => p.name === L.c), viceP = G && G.v ? FULL_POOL_BY_ID[G.v] : xi.find(p => p.name === L.vc);
    const chip = (G ? G.chip : L['chip' + g]) || null;
    const live = AV.d && +AV.d.event === g && !AV.d.finished ? AV.d : null;
    const ptsOf = p => { if (live) { const a = live.el[p.id]; return a ? a[0] + (a[2] || 0) : 0; } const v = (p.ptsGw || [])[g - 1]; return v == null ? null : v; };
    const mult = chip === '3xc' ? 3 : 2;
    const val = p => { const v = ptsOf(p); return v == null ? '—' : String(p === capP ? v * mult : v); };
    const row = LEAGUE_STANDINGS.find(r => r.team === L.tn) || {};
    const H = D && D.entries && D.entries[e] ? (D.entries[e].history || []).find(h => h[0] === g) : null;
    const tr = D && D.entries && D.entries[e] ? (D.entries[e].transfers || []).filter(t => t[0] === g) : null;
    return {g, xi, bench, capP, viceP, chip, val, live, pts: H ? H[1] : (row.gw != null ? row.gw : null), hits: H ? H[4] : null, tr, row};
  }
  // a previsão da próxima jornada
  function v78Next(e) {
    const P = rivfPredData(e), L = LEAGUE_SQUADS[e];
    let squad, R = [], none = null, src;
    if (P && P.squad && P.squad.length === 15) {
      squad = P.squad.map(id => FULL_POOL_BY_ID[id]).filter(Boolean); src = 'modelo';
      R = (P.top || []).map(t => ({out: FULL_POOL_BY_ID[t.out], inn: FULL_POOL_BY_ID[t.in], p: t.p})).filter(t => t.out && t.inn);
      none = P.p_none != null ? P.p_none : null;
    } else {
      squad = rivfSquad(e); src = 'regra';
      R = rivfRule(e).map(t => ({out: t.out, inn: t.inn, rank: t.rank}));
    }
    const X = pickXi(squad, 0), C = rivfCaps(e, X.xi), caps = C.caps.slice().sort((a, b) => b.w - a.w);
    const cap = caps[0] ? caps[0].cap : X.cap, vice = X.xi.filter(p => p !== cap).sort((a, b) => epAt(b, 0) - epAt(a, 0))[0];
    const total = X.base + epAt(cap, 0);
    // a equipa de referência: a de antes do Free Hit, se ele o usou na última jornada (a do Free Hit só valeu uma semana)
    const g = GW_META.squadsGw || GW_META.last, D = RIVF && RIVF.data && RIVF.data.entries ? RIVF.data.entries[e] : null;
    const fh = (L['chip' + g] || (D && D.gws && D.gws[g] ? D.gws[g].chip : null)) === 'freehit';
    const pre = fh && D && D.gws && D.gws[g - 1] ? [...D.gws[g - 1].s, ...D.gws[g - 1].b] : null;
    const cur = new Set(pre || [...L.s, ...L.b]);
    const radar = RIVF && RIVF.data && RIVF.data.chips_radar ? (RIVF.data.chips_radar[String(GW_META.next)] || {})[e] : null;
    const prof = RIVF && RIVF.data && RIVF.data.profiles ? RIVF.data.profiles[e] : null;
    return {X, caps: caps.slice(0, 3), capSrc: C.src, cap, vice, total, R: R.slice(0, 3), none, src, fh, fhUnknown: fh && !pre && src !== 'modelo', isNew: p => (!fh || pre) && !cur.has(p.id), left: rivfChipsLeft(e), radar, labels: (P && P.labels) || (prof && prof.labels) || []};
  }
  function v78Html(e) {
    const L = LEAGUE_SQUADS[e], A = v78Last(e), me = CMP_ENTRY[curMgr()], own = e === CMP_ENTRY.bruno || e === CMP_ENTRY.marco, mine = e === me;
    const myRow = LEAGUE_STANDINGS.find(r => curMgr() === 'marco' ? r.marco : r.mine) || {}, gap = (A.row.pts || 0) - (myRow.pts || 0);
    const N = mine ? null : v78Next(e), passed = v52After();
    const tabs = `<div class="seg v78-tabs" role="tablist" aria-label="Ver"><button type="button" class="seg-btn" role="tab" data-v78tab="0" aria-selected="${V78.tab === 0}" aria-pressed="${V78.tab === 0}">J${A.g} · ${A.live ? 'a decorrer' : 'jogou'}</button>${N ? `<button type="button" class="seg-btn" role="tab" data-v78tab="1" aria-selected="${V78.tab === 1}" aria-pressed="${V78.tab === 1}">J${GW_META.next} · previsão</button>` : ''}</div>`;
    const chipTxt = A.chip ? (CHIP_PT[A.chip] || A.chip) : 'sem chip';
    const trAll = A.tr == null ? [] : A.tr.map(t => { const o = FULL_POOL_BY_ID[t[2]], n = FULL_POOL_BY_ID[t[1]]; return o && n ? `<span data-pid="${o.id}">${nwEsc(shortName(o.name))}</span> → <b data-pid="${n.id}">${nwEsc(shortName(n.name))}</b>` : ''; }).filter(Boolean);
    const trTxt = A.tr == null ? '' : trAll.length ? trAll.slice(0, 6).join(' · ') + (trAll.length > 6 ? ` · e mais ${trAll.length - 6}` : '') : 'nenhuma';
    const p0 = `<div class="v78-sum"><span><b>${A.pts != null ? A.pts : '—'}</b> pts na J${A.g}${A.hits ? ` (−${A.hits} de hits)` : ''}</span><span>Capitão <b>${A.capP ? nwEsc(shortName(A.capP.name)) : '—'}</b></span><span>${nwEsc(chipTxt)}</span></div>
      ${v78Pitch(A.xi, A.bench, A.val, {cap: A.capP && A.capP.id, vice: A.viceP && A.viceP.id})}
      ${A.tr != null ? `<p class="v78-line"><span class="v78-k">Trocas na J${A.g}</span><span>${A.chip === 'freehit' || A.chip === 'wildcard' ? `${CHIP_PT[A.chip]}: ` : ''}${trTxt}</span></p>` : ''}
      <p class="note v78-n">Números no campo = pontos de cada um na J${A.g}${A.live ? ' (ao vivo)' : ''}, o capitão já a ${A.chip === '3xc' ? 'triplicar' : 'dobrar'}.</p>`;
    let p1 = '';
    if (N) {
      const trList = N.R.length ? N.R.map((t, i) => `<li><span data-pid="${t.out.id}">${nwEsc(shortName(t.out.name))}</span> → <b data-pid="${t.inn.id}">${nwEsc(shortName(t.inn.name))}</b>${t.p != null ? ` <span class="v78-p">${v78Pct(t.p)}</span>` : i === 0 ? ` <span class="note">(${t.rank}.º mais comprado da semana)</span>` : ''}</li>`).join('') : '<li class="note">Sem troca provável.</li>';
      const capList = N.caps.map(c => `<span><b data-pid="${c.cap.id}">${nwEsc(shortName(c.cap.name))}</b> <span class="v78-p">${v78Pct(c.w)}</span></span>`).join('');
      const chipLine = N.left.length ? N.left.map(c => { const R = N.radar && N.radar[c]; return `<span><b>${CHIP_PT[c]}</b>${R && R.peak ? ` · mais provável na J${R.peak} (${v78Pct((R.p || {})[R.peak] || 0)})` : ''}</span>`; }).join('') : '<span>Já usou as 4 da 1.ª metade.</span>';
      p1 = passed ? `<p class="v78-line"><span>O deadline da J${GW_META.next} já passou: vê o separador ao lado. A previsão da jornada seguinte aparece quando a app for atualizada.</span></p>` : `
        ${N.fh ? `<p class="v78-line"><span>Na J${GW_META.squadsGw || GW_META.last} usou o <b>Free Hit</b>: na J${GW_META.next} volta à equipa que tinha antes.</span></p>` : ''}
        ${N.fhUnknown ? '' : `<div class="v78-sum"><span>Equipa prevista</span><span><b>≈${f1(N.total)}</b> pts esperados</span></div>
        ${v78Pitch(N.X.xi, [...N.X.benchGk, ...N.X.benchOut], p => f1(epAt(p, 0)), {cap: N.cap && N.cap.id, vice: N.vice && N.vice.id, mark: N.isNew})}`}
        ${N.fhUnknown ? '' : `<div class="v78-line"><span class="v78-k">Trocas prováveis</span>${N.none != null ? `<span class="note">Não trocar: ${v78Pct(N.none)}</span>` : ''}<ol class="v78-ol">${trList}</ol></div>`}
        <div class="v78-line"><span class="v78-k">Capitão provável</span><span class="v78-caps">${capList}</span></div>
        <div class="v78-line"><span class="v78-k">Chips por usar até à J19</span><span class="v78-caps">${chipLine}</span></div>
        ${N.labels.length ? `<div class="v78-line"><span class="v78-k">Como costuma jogar</span><span class="v78-tags">${N.labels.map(t => `<span>${nwEsc(t)}</span>`).join('')}</span></div>` : ''}
        <p class="note v78-n">${N.src === 'modelo' ? 'Previsão do modelo dos rivais (histórico de cada gestor, o mercado da semana e o calendário).' : 'Previsão pelas regras da app (o mais comprado da semana que lhe cabe; capitão pelo histórico dele).'} Previsões, não certezas: no teste das J2-J6 a troca mais provável acertou ${RIVF_HIT.in1}% das vezes (${RIVF_HIT.in3}% numa das 3) e o capitão ${RIVF_HIT.cap}%. A contorno: quem entra.</p>`;
    }
    return `<div class="v74-grab" aria-hidden="true"></div>
      <div class="v78-h"><span class="v78-rk">${A.row.rank || '—'}.º</span><div><h2 id="v78-t">${nwEsc(L.m)}${mine ? ' <span class="tag mine">tu</span>' : ''}</h2>
        <div class="note">${nwEsc(L.tn)} · ${L.tot != null ? L.tot : A.row.pts} pts${mine ? '' : ` · ${gap > 0 ? `${gap} à tua frente` : gap < 0 ? `${-gap} atrás de ti` : 'empatado contigo'}`}</div></div>
        <button type="button" class="v74-x" data-v78close aria-label="Fechar">×</button></div>
      ${tabs}
      <div class="v78-panel"${V78.tab === 0 || !N ? '' : ' hidden'}>${p0}</div>
      ${N ? `<div class="v78-panel"${V78.tab === 1 ? '' : ' hidden'}>${p1}</div>` : ''}
      <div class="v74-ps-a">${!mine ? `<button type="button" class="btn" data-v78frente="${e}">Frente a frente</button><button type="button" class="btn" data-act="rcmp" data-e="${e}">Comparar tudo</button>` : ''}</div>`;
  }
  function v78Open(e, tab) {
    let s = document.getElementById('v78-ms');
    if (!s) {
      document.body.insertAdjacentHTML('beforeend', '<div class="tsheet v74-ps v78-ms" id="v78-ms" hidden><div class="tsheet-bg" data-v78close></div><div class="v74-psbox v78-box" role="dialog" aria-modal="true" aria-labelledby="v78-t" tabindex="-1"></div></div>');
      s = document.getElementById('v78-ms');
    }
    if (V78.e !== e) V78.tab = tab != null ? tab : 0;
    V78.e = e; V78.from = V78.from || document.activeElement;
    const box = s.querySelector('.v78-box'); box.innerHTML = v78Html(e);
    if (s.hidden) { s.hidden = false; box.scrollTop = 0; box.focus(); }
  }
  function v78Close() { const s = document.getElementById('v78-ms'); if (!s || s.hidden) return; s.hidden = true; const f = V78.from; V78.from = null; V78.e = null; if (f && f.focus) try { f.focus(); } catch (e) {} }
  document.addEventListener('click', ev => {
    const t = ev.target;
    if (t.closest('[data-v78close]')) { v78Close(); return; }
    const tb = t.closest('[data-v78tab]'); if (tb && V78.e) { V78.tab = +tb.dataset.v78tab; v78Open(V78.e); const n = document.querySelector(`#v78-ms [data-v78tab="${V78.tab}"]`); if (n) n.focus(); return; }
    const fr = t.closest('[data-v78frente]'); if (fr) { const e = +fr.dataset.v78frente; v78Close(); try { V76.sel[curMgr()] = e; } catch (err) {} showView('competicao', 'h2h'); try { v76Render(); } catch (err) {} return; }
    const op = t.closest('.v78-open, tr.v78-row');
    if (op && !t.closest('[data-pid], a, input, select')) { const e = +(op.dataset.v78e || (op.closest('tr') || {}).dataset.v78e); if (e && LEAGUE_SQUADS[e]) { V78.from = op.closest('tr') ? op.closest('tr').querySelector('.v78-open') || op : op; v78Open(e); } }
  });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape') { const s = document.getElementById('v78-ms'); if (s && !s.hidden) v78Close(); } });
  // ao abrir uma ficha de jogador a partir da folha, a folha fecha (a ficha fica por cima e o «voltar» é simples)
  var v78OP = openPlayer;
  openPlayer = function (id, from, full) { const s = document.getElementById('v78-ms'); if (s && !s.hidden) { s.hidden = true; V78.e = null; } return v78OP(id, from, full); };
  var v78CP = closePlayer;
  closePlayer = function () { v78Close(); v78CP(); };   // «Comparar tudo» (data-act) e a troca de gestor fecham a folha
  function v78Refresh() { try { v78Rows(); } catch (e) { console.error(e); } const s = document.getElementById('v78-ms'); if (s && !s.hidden && V78.e) try { v78Open(V78.e); } catch (e) {} }
  var V78_READY = true;
  v78Refresh();

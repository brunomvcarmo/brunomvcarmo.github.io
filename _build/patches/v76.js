  // ===================================================================
  // V76 (10 dez 2026): «Ver o confronto» abre os dois campos frente a frente (o teu e o de outro gestor), com o
  // placar e a % de ganhar; uma lista escolhe com quem comparar (começa no adversário H2H da jornada).
  // ===================================================================
  var V76 = {sel: {}, cache: {}};
  function v76Opp(m) {
    const e = V76.sel[m];
    if (e && LEAGUE_SQUADS[e] && e !== CMP_ENTRY[m]) return e;
    const h = h2hOppEntry(m); return h || CMP_ENTRY[m === 'bruno' ? 'marco' : 'bruno'];
  }
  function v76Mine(m) {
    if (v74Passed()) return v74PX(squadOf(m).filter(Boolean), 0);
    try { return v74Lineup(m).r; } catch (e) { return v74PX(squadOf(m).filter(Boolean), 0); }
  }
  function v76Render() {
    const el = document.getElementById('v76-cf'); if (!el) return;
    const m = curMgr(), me = CMP_ENTRY[m], oe = v76Opp(m), O = LEAGUE_SQUADS[oe];
    if (!O) { el.hidden = true; return; }
    const g = HZ[0], h2h = h2hOppEntry(m), XA = v76Mine(m);
    const sqB = [...O.s, ...O.b].map(id => FULL_POOL_BY_ID[id]).filter(Boolean), XB = v74PX(sqB, 0);
    const live = AV.d && +AV.d.event === g && AV.d.fixtures.some(f => f.s) ? AV.d : null;
    let a, b, pw = null;
    if (live) { try { const A = avTeam(me), B = avTeam(oe); if (A && B) { a = A.net; b = B.net; } } catch (e) {} }
    if (a == null) {
      a = f1(XA.total); b = f1(XB.total);
      const key = [oe, XA.xi.map(p => p.id).join(','), XA.cap.id, XB.xi.map(p => p.id).join(',')].join('|');
      if (!V76.cache[key]) { try { const T = X => ({xi: X.xi, bench: [...X.benchGk, ...X.benchOut], caps: [{cap: X.cap, vice: X.vice, w: 1}]}); const S = labSim([T(XA), T(XB)], 7000 + (+oe % 997)); V76.cache[key] = labVs(S[0], S[1]); } catch (e) { console.error(e); } }
      pw = V76.cache[key] || null;
    }
    const allA = new Set([...XA.xi, ...XA.benchGk, ...XA.benchOut].map(p => p.id)), allB = new Set(sqB.map(p => p.id));
    const both = [...allA].filter(id => allB.has(id)).length;
    const val = (p, X) => { if (live) { const x = live.el[p.id]; const v = x ? x[0] + (x[2] || 0) : 0; return p === X.cap ? v * 2 : v; } return f1(epAt(p, 0)); };
    const tok = (p, X, other) => `<button type="button" class="dp${other.has(p.id) ? ' same' : ''}" data-pid="${p.id}" aria-label="${nwEsc(p.name)}">${p === X.cap ? '<i class="dp-c">C</i>' : ''}${shirtSvg(p.team, p.cls)}<span class="dp-n">${nwEsc(shortName(p.name))}</span><span class="dp-v">${val(p, X)}</span></button>`;
    const field = (X, other, cls, name) => `<div class="dp-side ${cls}"><div class="dp-h">${nwEsc(name)}</div><div class="dp-pitch">${['fwd', 'mid', 'def', 'gk'].map(c => `<div class="dp-row">${X.xi.filter(p => p.cls === c).map(p => tok(p, X, other)).join('')}</div>`).join('')}</div>
      <div class="dp-bench">${[...X.benchGk, ...X.benchOut].map(p => tok(p, X, other)).join('')}</div></div>`;
    const first = s => String(s || '').split(' ')[0];
    const myName = m === 'marco' ? 'Marco' : 'Bruno', opName = first(O.m) || O.tn;
    const rows = LEAGUE_STANDINGS.slice().sort((x, y) => x.rank - y.rank);
    const entryOf = r => +Object.keys(LEAGUE_SQUADS).find(k => LEAGUE_SQUADS[k].tn === r.team) || null;
    const opts = rows.map(r => ({r, e: entryOf(r)})).filter(x => x.e && x.e !== me)
      .map(({r, e}) => `<option value="${e}"${e === oe ? ' selected' : ''}>${r.rank}.º ${nwEsc(r.manager)} · ${nwEsc(r.team)}${e === h2h ? ' — H2H da J' + g : ''}</option>`).join('');
    el.hidden = false;
    el.innerHTML = `<div class="card-head"><div><h2>Frente a frente</h2><div class="card-sub">${live ? 'Pontos ao vivo (o capitão já a dobrar).' : `Pontos esperados na J${g}.`} O teu onze ${v74Passed() ? 'real' : 'com a troca sugerida (e o que mudaste no Onze)'}; o dele ${v74Passed() ? 'real' : 'pelo plantel atual, com o capitão provável'}.</div></div></div>
      <label class="v76-pick"><span>Comparar com</span><select id="v76-sel" aria-label="Escolher o gestor para comparar">${opts}</select></label>
      <div class="v76-score"><div class="s"><span class="n">${myName}</span><b>${a}</b></div><span class="x">–</span><div class="s op"><b>${b}</b><span class="n">${nwEsc(opName)}</span></div></div>
      ${pw ? `<div class="winbar"><span class="w" style="width:${pw.pw * 100}%"></span><span class="d" style="width:${pw.pd * 100}%"></span><span class="l" style="width:${pw.pl * 100}%"></span></div>
        <div class="winlbl"><span>Ganhas ${pctR(pw.pw)}</span><span>Empate ${pctR(pw.pd)}</span><span>Perdes ${pctR(pw.pl)}</span></div>` : ''}
      <p class="note v76-same">Esbatidos: os ${both} jogadores que os dois têm (anulam-se). A cores: os que fazem a diferença. Toca num jogador para o ver.</p>
      <div class="dp-wrap">${field(XA, allB, 'bruno', myName)}${field(XB, allA, 'marco', opName)}</div>
      <div class="v76-acts"><button type="button" class="btn small" data-act="rcmp" data-e="${oe}">Comparar tudo com ${nwEsc(opName)}</button>${oe === h2h ? '' : `<button type="button" class="btn small" data-v76reset>Voltar ao adversário H2H</button>`}</div>`;
  }
  document.addEventListener('change', ev => { const s = ev.target.closest('#v76-sel'); if (!s) return; V76.sel[curMgr()] = +s.value; v76Render(); const n = document.getElementById('v76-sel'); if (n) n.focus(); });
  document.addEventListener('click', ev => { if (!ev.target.closest('[data-v76reset]')) return; delete V76.sel[curMgr()]; v76Render(); });
  function v76Refresh() { try { lazyRender('competicao/h2h', v76Render); } catch (e) { console.error(e); } }
  var V76_READY = true;
  v76Refresh();

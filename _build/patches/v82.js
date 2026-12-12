  // ===================================================================
  // V82 (12 dez 2026): com a jornada a decorrer, o Duelo fica na jornada das equipas reais (antes saltava para a
  // jornada dos palpites seguintes e mostrava os onzes que a app escolheria) e o plano de chips diz que a chip
  // planeada para esta jornada não foi ativada (e que o resto do plano será revisto).
  // ===================================================================
  function duelReal(g) { return g === GW_META.next && v52After(); }
  pgDuelGw = function () { const n = GW_META.next; if (v52After() && !pgFinal(n)) return n; return pgTarget() || n; };
  var v82CPF = chipPlanFor;
  chipPlanFor = function (mgr) {
    const P = v82CPF(mgr), g = GW_META.next;
    if (!v52After() || !P[g] || !P[g].chip || P[g].used) return P;
    const c = P[g].chip, real = (LEAGUE_SQUADS[CMP_ENTRY[mgr]] || {})['chip' + g];
    if (real) return P;
    P[g] = {why: `Sem chip na J${g}: o plano era o ${CHIP_NAMES[c]}, mas não foi ativado (equipa real da J${g}). Fica por usar até à J19; o plano novo vem com a atualização da J${g + 1}.`, missed: c};
    Object.keys(P).forEach(k => { if (+k > g && P[k].chip && !P[k].used) P[k].why += ` <span class="note">(A rever: este plano contava com o ${CHIP_NAMES[c]} na J${g}, que não foi ativado.)</span>`; });
    return P;
  };
  // Depois do deadline, «Antes do deadline» passa a «O que fizeste na J<n>»: trocas, capitão, chip e onze reais,
  // ao lado do que a app sugeria (nunca uma sugestão dada como feita: só o que está nos dados oficiais).
  function v82Done(m) {
    const g = GW_META.next, e = CMP_ENTRY[m], el = document.getElementById(m + '-todo-list'); if (!el) return;
    const X = pickXi(squadOf(m).filter(Boolean), 0); if (!X.real) return;
    const D = RIVF && RIVF.data && RIVF.data.entries ? RIVF.data.entries[e] : null;
    const tr = D ? (D.transfers || []).filter(t => t[0] === g) : null, H = D ? (D.history || []).find(h => h[0] === g) : null;
    const nm = id => { const p = FULL_POOL_BY_ID[id]; return p ? nwEsc(shortName(p.name)) : '?'; };
    const chip = (LEAGUE_SQUADS[e] || {})['chip' + g] || null, plan = (v82CPF(m)[g] || {}).chip || null, S = SUGGESTED_MOVES[m] || {};
    const sug = S.wc ? `o ${chip === 'wildcard' ? 'Wildcard' : 'Wildcard (equipa nova)'}` : S.fh ? 'o Free Hit' : (S.transfers || []).length ? S.transfers.map(t => `${nm(t.out)} → ${nm(t.in)}`).join(', ') : '';
    const trTxt = tr == null ? 'vê-as em Rivais › Classificação (tocar no teu nome)' : tr.length ? tr.map(t => `${nm(t[2])} → ${nm(t[1])}`).join(', ') + (H && H[4] ? ` (−${H[4]} de hits)` : ' (sem custo)') : 'nenhuma';
    let t = null; try { t = jespCalc().T.find(x => x.e === e); } catch (err) {}
    el.innerHTML = `
      <li><b>Trocas: ${trTxt}.</b><span>${sug ? `A app sugeria ${sug}${S.alt && S.alt.transfers ? ` (ou, sem chip: ${S.alt.transfers.map(x => `${nm(x.out)} → ${nm(x.in)}`).join(', ')})` : ''}.` : 'Dados oficiais da FPL.'}</span></li>
      <li><b>Capitão: ${nm(X.cap.id)} · vice ${nm(X.vice.id)}.</b><span>${S.cap ? (S.cap === X.cap.id ? 'O mesmo que a app sugeria.' : `A app sugeria o ${nm(S.cap)}.`) : 'Dados oficiais da FPL.'}</span></li>
      <li><b>Chip: ${chip ? CHIP_PT[chip] || chip : 'nenhuma'}.</b><span>${plan && !chip ? `O plano era o ${CHIP_NAMES[plan]}: fica por usar até à J19; o plano novo vem com a atualização da J${g + 1}.` : plan && chip ? 'Como no plano.' : 'Como no plano.'}</span></li>
      <li><b>Onze: banco ${[...X.benchGk, ...X.benchOut].map(p => nm(p.id)).join(' → ')}.</b><span>${t ? `≈${f1(t.gw)} pts esperados na J${g} (${t.gRank}.º da liga na jornada).` : ''}</span></li>`;
    const card = el.closest('.card'), h = card && card.querySelector('h2'), sub = card && card.querySelector('.card-sub');
    if (h) h.textContent = `O que fizeste na J${g} — ${m === 'marco' ? 'Xarola Team' : 'Brunorussia FC'}`;
    if (sub) sub.textContent = 'O deadline já passou: a equipa real (dados oficiais da FPL).';
    const n = document.getElementById(m + '-todo-note'); if (n) n.textContent = `As sugestões da J${g + 1} chegam com a atualização da jornada, depois de a J${g} fechar.`;
  }
  var v82T = v53Texts;
  v53Texts = function () { v82T(); if (v52After()) ['bruno', 'marco'].forEach(m => { try { v82Done(m); } catch (e) { console.error(e); } }); };
  function v82Refresh() { try { renderChipPlan(); } catch (e) {} if (v52After()) ['bruno', 'marco'].forEach(m => { try { v82Done(m); } catch (e) { console.error(e); } }); }
  var V82_READY = true;

  // ===================================================================
  // V94 (22 dez 2026): aspeto mais simples e mais visual (pedido do Bruno, imagens «Agora / Ideia» aprovadas):
  //  1 camisolas com o desenho de cada clube (shirtSvg/TEAM_KIT) · 2 Resumo: a resposta numa frase, o onze em campo e três linhas
  //  3 Jogos da jornada por dia e hora, com as camisolas e os teus · 4 Pesquisa: uma linha por jogador · 5 Transferências sem repetições
  // ===================================================================
  var V94 = {day: null};
  function v94Fora(p, g) { return fixturesFor(p.team, g).map(f => `${f.home ? 'em casa com o' : 'fora com o'} ${TEAMS[f.opp]}`).join(' e ') || 'sem jogo'; }
  function v94Dl() { const L = v88Left(); return L ? `<span class="v88-dl${L.urg ? ' urg' : ''}">${L.txt}</span>` : ''; }
  function v94Fecha() { return fmtQuando(GW_META.deadline); }
  // uma linha «feito / por fazer»
  function v94Li(ok, t, sub, btn) { return `<li class="${ok ? 'ok' : 'td'}"><span class="v94-ck" aria-hidden="true">${ok ? '✓' : ''}</span><span class="v94-tx"><b>${t}</b>${sub ? `<small>${sub}</small>` : ''}<span class="v94-sr">${ok ? ' (feito)' : ' (por fazer)'}</span></span>${btn || ''}</li>`; }

  // ---------- Resumo ----------
  function v94Hero() {
    const el = document.getElementById('sug-hero'); if (!el) return;
    if (el.hidden || v74Passed() || !el.querySelector('.sh-eye')) { el.classList.remove('v94'); return; }
    const m = curMgr(), g = GW_META.next, S = v74Sug(m), L = v88Line(m), st = SQUAD_STATE[m] || {}, M = SUGGESTED_MOVES[m] || {}, P = pl93Plan(m), cf = v74Of(V74_CF, m, g) || {};
    const nm = p => nwEsc(shortName(p.name)), nid = id => nm(FULL_POOL_BY_ID[id]), one = P && P.ft[P.rec], n1 = P && P.ft.find(x => x.n === (one ? one.n : 0) + 1);
    const chip = S.cp.chip && !S.cp.used ? S.cp.chip : null, chipN = chip ? CHIP_NAMES[chip] : '', big = !!S.chipK, mul = chip === 'tc' ? 3 : 2;
    const capC = cf.cap && FULL_POOL_BY_ID[cf.cap] && S.sq.concat(S.team).some(p => p.id === cf.cap) ? FULL_POOL_BY_ID[cf.cap] : null, cap = capC || S.cap;
    const left = Math.max(0, (st.ft || 0) - S.mv.length), nxt = Math.min(5, left + 1);
    // a resposta
    const t1 = big ? `Usa o ${chipN}.` : S.mv.length === 1 ? `Troca o ${nid(S.mv[0].out)} pelo ${nid(S.mv[0].in)}.` : S.mv.length ? `Faz ${S.mv.length} trocas.` : S.done ? 'Troca feita.' : 'Não mexas na equipa.';
    const t2 = `${!big && chip ? `Usa o ${chipN}, com o ${nm(cap)}` : nm(cap)} a capitão.`;
    // as linhas
    const LI = [];
    if (!big) {
      if (S.mv.length) S.mv.forEach((x, i) => LI.push(v94Li(false, `${nid(x.out)} → ${nid(x.in)}`, i ? '' : (one && one.n ? `≈${sgn(one.tot - P.ft[0].tot)} em ${HZ.length} jornadas contra guardar` : `≈${sgn(shGain(S.sq, S.mv).g1)} pts na J${g}`), i ? '' : '<button type="button" class="btn" data-goto="semana" data-goto-sub="registo">Já fiz</button>')));
      else LI.push(v94Li(true, S.done ? 'Troca feita' : !st.ft ? 'Sem mais trocas grátis' : st.ft === 1 ? 'Guardas a troca grátis' : `Guardas as ${st.ft} trocas`, `ficas com ${nxt} na J${g + 1}${!S.done && st.ft && n1 && n1.first.length ? `; trocar só dava ≈${sgn(n1.tot - one.tot)}` : ''}`));
    } else LI.push(v94Li(cf.chip === chip, cf.chip === chip ? `${chipN} ativado` : `Ativa o ${chipN}`, chip === 'wc' ? 'a equipa nova fica para as jornadas seguintes' : `equipa só para a J${g}; a tua volta na J${g + 1}`, cf.chip === chip ? '' : `<button type="button" class="btn" data-v74chip="${chip}">Já ativei</button>`));
    LI.push(v94Li(!!capC, `${nm(cap)} a capitão`, `≈${f1(epAt(cap, 0))} pts, ${v94Fora(cap, g)}${capC && capC.id !== S.cap.id ? ` · a app sugere o ${nm(S.cap)}` : ''}`, capC ? '' : `<button type="button" class="btn primary" data-v74cap="${S.cap.id}">Confirmar</button>`));
    if (!big) {
      const pl = chipPlanFor(m), nx = Object.keys(pl).map(Number).sort((a, b) => a - b).find(k => k > g && pl[k].chip && !pl[k].used);
      LI.push(chip ? v94Li(cf.chip === chip, cf.chip === chip ? `${chipN} ativado` : `Ativa o ${chipN}`, chip === 'bb' ? 'contam os pontos dos 15' : 'o capitão conta a triplicar', cf.chip === chip ? '' : `<button type="button" class="btn" data-v74chip="${chip}">Já ativei</button>`)
        : v94Li(true, 'Sem chip', nx ? `o ${CHIP_NAMES[pl[nx].chip]} fica para a J${nx}` : 'sem chips por usar para já'));
    }
    const mine = new Set(S.sq.map(p => p.id)), isNew = L.S.team.some(p => !mine.has(p.id)), wc = el.querySelector('.v88-wc'), price = (S.mv.length || big) && el.querySelector('.v77-price'), gain = (S.mv.length || big) ? v88Gain(m) : null;
    el.classList.add('v94');
    el.innerHTML = `<div class="sh-eye v94-eye"><span>J${g} · fecha ${v94Fecha()}</span>${v94Dl()}</div>
      <h2>${t1}<br>${t2}</h2>
      <div class="v94-2"><div class="v94-pit">${v85Side({xi: L.xi, bench: big || chip === 'bb' ? L.bench : [], cap: L.cap, vice: L.vice, val: p => f1(epAt(p, 0) * (p.id === L.cap.id ? mul : 1)), mark: p => !mine.has(p.id)})}
      ${isNew || gain != null ? `<p class="v94-n">${isNew ? 'Contorno amarelo = quem entra. ' : ''}${gain != null ? `≈${f1(L.total)} pts esperados na J${g}, ≈${sgn(gain)} face a não mexer.` : ''}</p>` : ''}</div>
      <div class="v94-do"><ul class="v94-l">${LI.join('')}</ul>
      <div class="v94-f"><button type="button" class="btn" data-goto="semana" data-goto-sub="transferencias">Porquê</button><button type="button" class="btn" data-goto="semana" data-goto-sub="onze">Mudar o onze</button></div></div></div>`;
    const f = el.querySelector('.v94-f'); if (price) f.before(price); if (wc) f.before(wc);
    el.querySelectorAll('[data-goto]').forEach(b => b.addEventListener('click', () => showView(b.dataset.goto, b.dataset.gotoSub)));
  }
  // o H2H da jornada em uma linha
  function v94H2h() {
    const el = document.getElementById('v94-h2h'); if (!el) return;
    const m = curMgr(), H = GW_META.h2h[m] || {}, e = H.nextEntry; el.hidden = true; if (!e || v74Passed()) return;
    const V = v88Vs(CMP_ENTRY[m], e); if (!V || !isFinite(V.a) || !isFinite(V.b)) return;
    el.hidden = false;
    el.innerHTML = `<span class="v94-hs"><small>Tu</small><b>${f1(V.a)}</b></span><span class="v94-hm"><small>H2H da J${GW_META.next}</small>${V.pw == null ? '' : `<span class="v94-hb"><i style="width:${Math.round(V.pw * 100)}%"></i></span><small>${pctR(V.pw)} de ganhar</small>`}</span><span class="v94-hs r"><small>${nwEsc(H.next || '')}</small><b>${f1(V.b)}</b></span>`;
    el.setAttribute('aria-label', `H2H da J${GW_META.next}: tu ${f1(V.a)}, ${H.next || 'adversário'} ${f1(V.b)} pontos esperados. Ver o confronto`);
  }

  // ---------- Transferências: a decisão e as opções lado a lado, uma só vez ----------
  function v94HeroT() {
    const el = document.getElementById('sug-hero-t'); if (!el) return;
    if (el.hidden || v74Passed() || !el.querySelector('.sh-eye')) { el.classList.remove('v94'); return; }
    const m = curMgr(), g = GW_META.next, S = v74Sug(m), P = pl93Plan(m), st = SQUAD_STATE[m] || {}, big = !!S.chipK, chipN = big ? CHIP_NAMES[S.chipK] : '', wc = el.querySelector('.v88-wc'), price = el.querySelector('.v77-price') || (document.querySelector('#sug-hero .v77-price') || {cloneNode: () => null}).cloneNode(true);
    const seq = P && Object.keys(P.o).length ? ` Já conta com as chips do plano: ${pl93And(pl93Seq(P.o))}.` : '';
    if (!big && !S.done && !FTC[m] && pl93Fresh(m)) try { FTC[m] = ftCompare(m); } catch (e) { console.error(e); }
    el.classList.add('v94');
    el.innerHTML = `<div class="sh-eye v94-eye"><span>J${g} · fecha ${v94Fecha()}</span>${v94Dl()}</div>
      <h2>${big ? `Usa o ${chipN}: as trocas ficam sem custo` : S.done ? 'Trocas sugeridas feitas ✓' : S.mv.length ? `Faz ${S.mv.length === 1 ? 'esta troca' : `estas ${S.mv.length} trocas`}` : st.ft === 1 ? 'Guarda a troca grátis' : st.ft ? `Guarda as ${st.ft} trocas` : 'Sem mais trocas nesta jornada'}</h2>
      ${S.mv.length ? `<div class="v94-mv">${shMoves(S.mv)}</div>` : ''}
      ${big ? `<p class="v94-n">${pl93Why(P || {o: {}}, g, true)}</p>` : `<div class="sh-ft">${FTC[m] ? ftCompareHtml(m) : '<button type="button" class="btn" data-shft>Usar ou guardar? Comparar</button>'}</div>${FTC[m] ? `<p class="v94-n">Cada troca a mais tem de render mais de ${FT_RULE} pts; abaixo disso é ruído e a app guarda.${seq}</p>` : ''}`}
      <div class="v94-f">${S.mv.length || big ? '<button type="button" class="btn primary" data-goto="semana" data-goto-sub="registo">Já fiz: registar</button>' : ''}<button type="button" class="btn" data-goto="semana" data-goto-sub="chips">Ver o plano das 5 jornadas</button></div>`;
    const f = el.querySelector('.v94-f'); if (price && price.nodeType) f.before(price); if (wc) f.before(wc);
    el.querySelectorAll('[data-goto]').forEach(b => b.addEventListener('click', () => showView(b.dataset.goto, b.dataset.gotoSub)));
  }
  var v94RSH = renderSugHero;
  renderSugHero = function () {
    ['sug-hero', 'sug-hero-t'].forEach(id => { const e = document.getElementById(id); if (e) e.classList.remove('v94'); });
    v94RSH();
    try { v94HeroT(); } catch (e) { console.error(e); }   // antes do Resumo: usa o aviso de preço dele
    try { v94Hero(); } catch (e) { console.error(e); }
    try { v94H2h(); } catch (e) { console.error(e); }
  };

  // ---------- Jogos da jornada: por dia e hora ----------
  var V94_DIF = ['', 'muito fácil', 'fácil', 'médio', 'difícil', 'muito difícil'];
  function v94Dif(d) { const n = Math.max(1, Math.min(5, Math.round(d))); return `<span class="v94-df k${n}"><i aria-hidden="true"></i>${V94_DIF[n]}</span>`; }
  function v94Games() {
    const el = document.getElementById('gw2-body'); if (!el) return;
    const g = GW_META.next, m = curMgr(), sq = squadOf(m).filter(Boolean), o = {timeZone: 'Europe/Lisbon'}, F = (FIX_AHEAD[g] || []).slice().sort((a, b) => String(a.k).localeCompare(String(b.k)));
    const live = typeof AV !== 'undefined' && AV.d && +AV.d.event === g ? AV.d.fixtures : [], D = new Map();
    F.forEach(x => { const d = new Date(x.k), day = d.toLocaleDateString('pt-PT', Object.assign({weekday: 'long', day: 'numeric', month: 'long'}, o)), h = d.toLocaleTimeString('pt-PT', Object.assign({hour: '2-digit', minute: '2-digit'}, o)); if (!D.has(day)) D.set(day, new Map()); const H = D.get(day); if (!H.has(h)) H.set(h, []); H.get(h).push(x); });
    const side = (id, d, r) => `<span class="v94-gt${r ? ' r' : ''}"><b>${TEAMS[id]}</b>${v94Dif(d)}</span>`;
    const row = x => {
      const L = live.find(f => f.h === x.h && f.a === x.a && f.s), ps = sq.filter(p => p.team === x.h || p.team === x.a), O = MATCH_ODDS.find(q => q.h === x.h && q.a === x.a), dh = x.th ?? x.dh, da = x.ta ?? x.da;
      const open = `<div class="v94-od"><div><small>Dificuldade</small><b>${f1(dh)}</b><b>${f1(da)}</b></div>${O ? `<div><small>Golos esperados</small><b>${f1(O.lh)}</b><b>${f1(O.la)}</b></div><div><small>Baliza a zero</small><b>${O.cs_h}%</b><b>${O.cs_a}%</b></div><p class="note">Odds da bet365: casa ${O.o.home.toFixed(2)}, empate ${O.o.draw.toFixed(2)}, fora ${O.o.away.toFixed(2)}.</p>` : '<p class="note">Ainda sem odds para este jogo.</p>'}</div>`;
      return `<details class="v94-g"><summary>${side(x.h, dh, true)}${shirtSvg(x.h, 'def')}${L ? `<span class="v94-sc${L.d ? '' : ' on'}">${L.hs}–${L.as}</span>` : ''}${shirtSvg(x.a, 'def')}${side(x.a, da)}${ps.length ? `<span class="v94-me">Teus: <b>${ps.map(p => nwEsc(shortName(p.name))).join(', ')}</b></span>` : ''}</summary>${open}</details>`;
    };
    el.innerHTML = [...D].map(([day, H]) => `<h2 class="v94-day">${day[0].toUpperCase() + day.slice(1)}</h2>${[...H].map(([h, L]) => `<section class="card v94-gc"><h3>${h}</h3>${L.map(row).join('')}</section>`).join('')}`).join('') + `<p class="note v94-gn">A cor diz a dificuldade do jogo para cada equipa. Toca num jogo para ver os golos esperados e as odds (lidas a ${nwEsc(GW_META.dataDate)}).</p>`;
  }

  // ---------- Pesquisa: uma linha por jogador ----------
  var V94_SORT = {ep1: () => `pts esperados na J${HZ[0]}`, ep5: () => `pts esperados J${HZ[0]}-J${HZ[HZ.length - 1]}`, val: () => 'pts esperados por £M', form: () => 'pts nas últimas 3', total: () => 'pts na época', own: () => 'posse na FPL', lown: () => 'posse na liga', price: () => 'preço', xgi: () => 'xG+xA nas últimas 3', haul: () => 'hipótese de 10+'};
  function v94Val(p, k) { return {ep1: () => f1(epAt(p, 0)), ep5: () => f1(sum5(p)), val: () => (sum5(p) / p.price).toFixed(2), form: () => last3(p), total: () => p.total, own: () => (p.own || 0).toFixed(1) + '%', lown: () => (p.lown || 0) + '%', price: () => '£' + p.price.toFixed(1), xgi: () => ((p.xg3 || 0) + (p.xa3 || 0)).toFixed(1), haul: () => pctR(pAtLeast(p, 0, 10))}[k](); }
  function v94Row(p, k, my) {
    const s = PC_STATUS[p.status], pr = pricePressure(p), on = PL.sel.includes(p.id), fx = HZ.map(g => { const x = fxLabel(p, g); return `<span class="k${x.d}" title="J${g}: ${x.txt}">${x.txt === 'sem jogo' ? '—' : x.txt.split(' + ').map(t => t.slice(0, 3)).join('+')}</span>`; }).join('');
    const st = s ? `<span class="v94-st ${s[0]}">${p.status === 'd' && p.chance != null ? p.chance + '%' : s[1]}</span>` : '', arr = pr.lvl ? `<i class="v94-pr ${pr.lvl > 0 ? 'up' : 'dn'}" title="${pr.lvl > 0 ? 'Pode subir de preço' : 'Pode descer de preço'}">${pr.lvl > 0 ? '▲' : '▼'}</i>` : '';
    return `<li class="v94-r${on ? ' sel' : ''}"><button type="button" class="v94-rb" data-pid="${p.id}" aria-label="${nwEsc(p.name)}, ${TEAMS[p.team]}, ${POS_SHORT[p.cls]}, £${p.price.toFixed(1)}M, ${v94Val(p, k)} ${V94_SORT[k]()}${s ? ', ' + s[1] : ''}">${shirtSvg(p.team, p.cls)}<span class="v94-ri"><span class="v94-rn"><b>${nwEsc(shortName(p.name))}</b>${my.has(p.id) ? '<span class="v94-mine">teu</span>' : ''}${st}<span class="v94-rp">£${p.price.toFixed(1)}M${arr}</span></span><span class="v94-fx">${fx}</span></span><span class="v94-rv">${v94Val(p, k)}</span></button>
      <label class="v94-ck2"><input type="checkbox" data-sel="${p.id}" ${on ? 'checked' : ''} ${!on && PL.sel.length >= 4 ? 'disabled' : ''} aria-label="Marcar ${nwEsc(p.name)} para comparar"></label></li>`;
  }
  renderPlayers = function () {
    const body = document.getElementById('pl-body'); if (!body) return;
    const list = plFiltered(), my = mineIds(), k = document.getElementById('pl-sort').value, V = id => document.getElementById(id);
    V('pl-count').textContent = `${list.length} jogador${list.length === 1 ? '' : 'es'}`; V('v94-key').textContent = V94_SORT[k]();
    body.innerHTML = list.length ? `<ul class="v94-pl">${list.slice(0, PL.limit).map(p => v94Row(p, k, my)).join('')}</ul>` : '<p class="note">Nenhum jogador com estes filtros.</p>';
    V('pl-more').hidden = list.length <= PL.limit;
    // botões das posições e nº de filtros ligados
    const pos = V('pl-pos').value; document.querySelectorAll('#v94-pos [data-pos]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.pos === pos)));
    const pr = V('pl-price'), n = (V('pl-team').value ? 1 : 0) + (+pr.value < +pr.max ? 1 : 0) + (k !== 'ep1' ? 1 : 0) + (V('pl-avail').checked ? 1 : 0) + (V('pl-mine').checked ? 1 : 0);
    const F = V('v94-fil'); F.textContent = n ? `Filtros · ${n}` : 'Filtros'; F.classList.toggle('on', n > 0);
    v94CmpBar();
  };
  function v94CmpBar() {
    const on = !!V94.cmp, b = document.getElementById('v94-cmp'), body = document.getElementById('pl-body'); if (!b) return;
    body.classList.toggle('v94-cmpon', on); b.setAttribute('aria-pressed', String(on)); b.textContent = !on ? 'Comparar vários' : PL.sel.length > 1 ? `Comparar os ${PL.sel.length}` : 'Marca até 4';
  }
  v89PlCompact = function () {};
  (function v94Init() {
    const V = id => document.getElementById(id), body = V('pl-body'); if (!body) return;
    const old = V('v89-plc'); if (old) old.remove(); body.classList.remove('v89-cmp');
    V('v94-pos').addEventListener('click', ev => { const b = ev.target.closest('[data-pos]'); if (!b) return; V('pl-pos').value = b.dataset.pos; V('pl-pos').dispatchEvent(new Event('change')); });
    V('v94-fil').addEventListener('click', () => { const p = V('v94-fp'), o = p.hidden; p.hidden = !o; V('v94-fil').setAttribute('aria-expanded', String(o)); });
    V('v94-cmp').addEventListener('click', () => { if (V94.cmp && PL.sel.length > 1) { showView('mercado', 'comparador'); renderPc(); return; } V94.cmp = !V94.cmp; v94CmpBar(); });
    body.addEventListener('change', ev => { const c = ev.target.closest('[data-sel]'); if (!c) return; const id = +c.dataset.sel; PL.sel = c.checked ? [...PL.sel.filter(x => x !== id), id].slice(0, 4) : PL.sel.filter(x => x !== id); renderPlayers(); renderPc(); });
    renderPlayers();
  })();

  // ---------- arrumar as Transferências: o contexto vai para «A explicação completa» ----------
  try {
    const why = document.getElementById('v72-why'), tr = document.querySelector('[data-part="semana/transferencias"] > .subview');
    if (why && tr) ['gw2-suggestion', 'marco-subs-note'].forEach(id => { const e = document.getElementById(id), v = e && e.closest('.mgr-view'); if (v && !why.contains(v)) why.appendChild(v); });
  } catch (e) { console.error(e); }

  function v94Refresh() { try { v94Games(); } catch (e) { console.error(e); } try { renderSugHero(); } catch (e) { console.error(e); } }
  var V94_READY = true;
  v94Refresh();

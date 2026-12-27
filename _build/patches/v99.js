  // ---------- V99: a cena do Resumo ----------
  function v99Luz(d) {   // luz pela altura do sol em Lisboa
    d = d || new Date(); const R = Math.PI / 180, n = (d - Date.UTC(d.getUTCFullYear(), 0, 0)) / 864e5, dec = -23.44 * Math.cos(2 * Math.PI / 365 * (n + 10)) * R, la = 38.72 * R;
    const ha = ((d.getUTCHours() + d.getUTCMinutes() / 60) * 15 - 9.14 - 180) * R, al = Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(ha);
    return al > .14 ? 'dia' : al > -.12 ? 'tarde' : 'noite';
  }
  function v99Falta(ms) {
    const d = Math.floor(ms / 864e5), h = Math.floor(ms % 864e5 / 36e5), mi = Math.floor(ms % 36e5 / 6e4);
    return d ? `${d}<small>${d === 1 ? 'dia' : 'dias'}</small>${h}<small>h</small>` : h ? `${h}<small>h</small>${mi}<small>min</small>` : `${mi}<small>min</small>`;
  }
  function v99Cena() {
    const el = document.getElementById('v99-cena'), hero = document.getElementById('sug-hero'); if (!el || !hero) return;
    const m = curMgr(), g = GW_META.next, now = Date.now(); let k = '', n = '', s = '';
    if (!v74Passed()) { k = `J${g} · fecha em`; n = v99Falta(Date.parse(GW_META.deadline) - now); s = v94Fecha(); }
    else {
      let t = null; if (AV.d && +AV.d.event === g) { try { t = avTeam(CMP_ENTRY[m]); } catch (e) { t = null; } }
      const ko = (FIX_AHEAD[g] || []).map(x => Date.parse(x.k)).filter(x => x > now).sort((a, b) => a - b)[0], all = (FIX_AHEAD[g] || []).every(x => Date.parse(x.k) > now);
      if (t) { k = `J${g} · ${AV.d.finished ? 'acabou' : avIsLive() ? 'a decorrer' : 'em curso'}`; n = `${t.net}<small>pts</small>`; s = t.cost ? `já com −${t.cost} de trocas a mais` : t.toPlay ? `${t.toPlay} por jogar` : 'já jogaram todos'; }
      else if (ko && all) { k = `J${g} · começa em`; n = v99Falta(ko - now); s = 'o deadline já passou'; }
    }
    el.classList.toggle('on', !!n && !hero.hidden); if (!n) return;
    el.dataset.luz = v99Luz();
    const h = `<p class="v99-k">${k}</p><p class="v99-n">${n}</p><p class="v99-s">${s}</p>`; if (el.v99 !== h) { el.v99 = h; el.innerHTML = h; }
  }
  var v99Hero = v74Hero;
  v74Hero = function () { v99Hero.apply(this, arguments); try { v99Cena(); } catch (e) { console.error(e); } };
  var v99RSH = renderSugHero;
  renderSugHero = function () { v99RSH.apply(this, arguments); try { v99Cena(); } catch (e) { console.error(e); } };
  setInterval(() => { if (document.visibilityState === 'visible') try { v99Cena(); } catch (e) { console.error(e); } }, 30000);


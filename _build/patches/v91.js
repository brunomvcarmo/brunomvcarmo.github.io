
  // ===== V91 (17 dez 2026): pequenas coisas (/impeccable critique, parte 4 de 4) =====
  // Datas com um só formato, sino e Avisos com a mesma contagem, «clica» no computador, títulos pela ordem certa
  // para os leitores de ecrã.

  // ---------- datas: um só formato «qua 16 dez, 02:42» (hora de Lisboa) ----------
  function fmtQuando(x) {
    const d = x instanceof Date ? x : new Date(x); if (isNaN(d)) return '';
    const p = {};
    new Intl.DateTimeFormat('en-GB', {timeZone: 'Europe/Lisbon', weekday: 'short', day: 'numeric', month: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'})
      .formatToParts(d).forEach(o => { p[o.type] = o.value; });
    const wd = {Sun: 'dom', Mon: 'seg', Tue: 'ter', Wed: 'qua', Thu: 'qui', Fri: 'sex', Sat: 'sáb'}[p.weekday] || '';
    const mes = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'][+p.month - 1] || '';
    return `${wd} ${+p.day} ${mes}, ${p.hour}:${p.minute}`;
  }

  // ---------- sino e Avisos: «1 importante · 7 avisos» nos dois ----------
  var v91RA = renderAlerts;
  renderAlerts = function () {
    v91RA();
    const L = document.querySelectorAll('#alerts .al-list > li'), n = L.length;
    const hi = document.querySelectorAll('#alerts .al-list > li.s2, #alerts .al-list > li.s3').length;
    const av = n + ' ' + (n === 1 ? 'aviso' : 'avisos');
    const txt = hi ? `${hi} ${hi === 1 ? 'importante' : 'importantes'} · ${av}` : av;
    const c = document.querySelector('#alerts .al-count');
    if (c) {
      c.textContent = hi ? `${hi} ${hi === 1 ? 'importante' : 'importantes'}` : av;
      if (hi) c.insertAdjacentHTML('afterend', `<span class="v91-alt">· ${av}</span>`);
    }
    const b = document.getElementById('bell-btn');
    if (b) { b.setAttribute('aria-label', 'Avisos: ' + txt); b.title = txt; }
  };

  // ---------- no computador «clica», no telemóvel «toca»; títulos dos cartões como nível 2 ----------
  var V91_MOUSE = !!(window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches);
  function v91Words(root) {
    if (!V91_MOUSE || !root) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {acceptNode: t => (/\b[Tt]oca/.test(t.nodeValue) && !t.parentNode.closest('script,style,textarea,input')) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT});
    const L = []; while (w.nextNode()) L.push(w.currentNode);
    L.forEach(t => { t.nodeValue = t.nodeValue.replace(/\bToca(r?)\b/g, 'Clica$1').replace(/\btoca(r?)\b/g, 'clica$1').replace(/\bTocas\b/g, 'Clicas').replace(/\btocas\b/g, 'clicas'); });
  }
  function v91Heads(root) {
    root = root || document;
    const C = [...root.querySelectorAll('.card')]; if (root.matches && root.matches('.card')) C.push(root);
    C.forEach(c => {
      const h = c.querySelector('h2, h3'); if (h && h.tagName === 'H3' && !c.querySelector('h2') && !h.hasAttribute('aria-level')) h.setAttribute('aria-level', '2');
    });
  }
  var V91_Q = new Set(), V91_RAF = 0;
  function v91Flush() {
    V91_RAF = 0; const L = [...V91_Q]; V91_Q.clear();
    L.forEach(n => { if (n.isConnected) { v91Words(n); if (n.nodeType === 1) v91Heads(n.closest('.card') || n); } });
  }
  (function v91Init() {
    try { renderAlerts(); } catch (e) { console.error(e); }
    v91Words(document.body); v91Heads(document);
    try {
      new MutationObserver(ms => {
        ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1) V91_Q.add(n); else if (n.nodeType === 3 && n.parentNode) V91_Q.add(n.parentNode); }));
        if (V91_Q.size && !V91_RAF) V91_RAF = requestAnimationFrame(v91Flush);
      }).observe(document.body, {childList: true, subtree: true});
    } catch (e) {}
  })();

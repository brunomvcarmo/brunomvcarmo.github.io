
  // ===== V92: unslop (heydamir/unslop, CC BY 4.0) — no telemóvel o separador e a parte ativos ficam à vista na linha que desliza =====
  function v92ShowActive() {
    if (!window.matchMedia || !matchMedia('(max-width: 960px)').matches) return;
    document.querySelectorAll('.view.active > .subtabs, .view.active .v72-seg').forEach(function (bar) {
      if (bar.scrollWidth <= bar.clientWidth + 2) return;
      const a = bar.querySelector('.active, [aria-selected="true"], [aria-pressed="true"]');
      if (!a) return;
      const bb = bar.getBoundingClientRect(), ab = a.getBoundingClientRect();
      const l = ab.left - bb.left + bar.scrollLeft, r = l + ab.width;
      if (l < bar.scrollLeft + 16) bar.scrollLeft = Math.max(0, l - 16);
      else if (r > bar.scrollLeft + bar.clientWidth - 16) bar.scrollLeft = r - bar.clientWidth + 16;
    });
  }
  var v92SV = showView;
  showView = function () {
    const r = v92SV.apply(this, arguments);
    try { requestAnimationFrame(v92ShowActive); } catch (e) { console.error(e); }
    return r;
  };
  document.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('.subtab, .v72-seg > *')) requestAnimationFrame(v92ShowActive);
  });


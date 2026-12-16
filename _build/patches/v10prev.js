// ======================= V10: microinterações (compressão, manter premido, botões magnéticos, pílula que desliza,
// esqueleto → conteúdo, botão que vira progresso, menus que abrem do sítio certo, pesquisa que se expande, inclinação)
var FX = {
  rato: window.matchMedia('(hover: hover) and (pointer: fine)'),
  calmo: window.matchMedia('(prefers-reduced-motion: reduce)'),
  ok: function () { return FX.rato.matches && !FX.calmo.matches; }
};
// no iPhone o :active só funciona com um touchstart registado
document.addEventListener('touchstart', function () {}, {passive: true});

// ---- 2. Manter premido para confirmar (rato, toque e teclado: Espaço/Enter seguros)
var HOLD = null;
function holdStart(b) {
  if (HOLD) return;
  var ms = +b.dataset.hold || 900, t0 = performance.now();
  HOLD = {b: b, raf: 0, p: 0};
  b.classList.add('hold-on'); b.classList.remove('hold-ok');
  (function passo(t) {
    if (!HOLD || HOLD.b !== b) return;
    var p = Math.min(1, (t - t0) / ms); HOLD.p = p;
    b.style.setProperty('--hp', p.toFixed(3));
    if (p >= 1) { holdEnd(true); return; }
    HOLD.raf = requestAnimationFrame(passo);
  })(t0);
}
function holdEnd(ok) {
  if (!HOLD) return;
  var b = HOLD.b, p = HOLD.p; cancelAnimationFrame(HOLD.raf); if (HOLD.sai) HOLD.sai(); HOLD = null;
  b.classList.remove('hold-on');
  if (ok) {
    b.classList.add('hold-ok');
    if (navigator.vibrate) try { navigator.vibrate(20); } catch (e) {}
    b.dispatchEvent(new CustomEvent('holdok', {bubbles: true}));
  } else {
    b.style.setProperty('--hp', 0);
    if (p < 0.6) aviso('Mantém premido até a barra encher');
  }
}
document.addEventListener('pointerdown', function (e) {
  var b = e.target.closest && e.target.closest('[data-hold]');
  if (!b || e.button > 0) return;
  holdStart(b);
  var fim = function () { if (HOLD && HOLD.b === b) holdEnd(false); };
  HOLD.sai = function () { b.removeEventListener('pointerleave', fim); };
  b.addEventListener('pointerleave', fim);
});
['pointerup', 'pointercancel'].forEach(function (ev) { document.addEventListener(ev, function () { if (HOLD) holdEnd(false); }); });
document.addEventListener('keydown', function (e) {
  var b = document.activeElement;
  if (!b || !b.dataset || b.dataset.hold == null || (e.key !== ' ' && e.key !== 'Enter')) return;
  e.preventDefault(); if (!e.repeat) holdStart(b);
});
document.addEventListener('keyup', function (e) { if (HOLD && (e.key === ' ' || e.key === 'Enter')) holdEnd(false); });
document.addEventListener('contextmenu', function (e) { if (e.target.closest && e.target.closest('[data-hold]')) e.preventDefault(); });
// a ação de cada botão de manter premido
document.addEventListener('holdok', function (e) {
  var gd = e.target.closest('[data-gdel]');
  if (gd) {
    var det = gd.closest('.g-ap');
    if (det) det.classList.add('g-sai');
    setTimeout(function () {
      GUARD = GUARD.filter(function (a) { return a.id !== gd.dataset.gdel; }); guardGrava();
      aviso('Aposta apagada'); renderApostas();
    }, FX.calmo.matches ? 0 : 260);
  }
});

// ---- 6. Botão que se transforma em progresso (impede carregar duas vezes; sucesso; erro com nova tentativa)
function btnProg(b, tarefa, tx) {
  if (!b || b.classList.contains('bp-load')) return Promise.resolve();
  if (!b.dataset.bpOrig) b.dataset.bpOrig = b.innerHTML;
  var orig = b.dataset.bpOrig;
  clearTimeout(b._bpT);
  b.style.minWidth = b.offsetWidth + 'px';
  b.classList.remove('bp-ok', 'bp-err'); b.classList.add('bp-load');
  b.setAttribute('aria-busy', 'true'); b.disabled = true;
  var poe = function (p) {
    b.style.setProperty('--bp', p == null ? 0.35 : Math.max(0.04, Math.min(1, p)).toFixed(3));
    b.innerHTML = '<span class="bp-t">' + esc(tx.load) + (p == null ? '…' : ' ' + Math.round(p * 100) + '%') + '</span>';
  };
  poe(0);
  return Promise.resolve().then(function () { return tarefa(poe); }).then(function () {
    poe(1);
    b.classList.remove('bp-load'); b.classList.add('bp-ok'); b.removeAttribute('aria-busy'); b.disabled = false;
    b.innerHTML = '<span class="bp-t">✓ ' + esc(tx.ok) + '</span>';
    b._bpT = setTimeout(function () { b.classList.remove('bp-ok'); b.innerHTML = orig; b.style.minWidth = ''; b.style.removeProperty('--bp'); }, 1400);
  }, function (err) {
    b.classList.remove('bp-load'); b.classList.add('bp-err'); b.removeAttribute('aria-busy'); b.disabled = false;
    b.style.removeProperty('--bp');
    b.innerHTML = '<span class="bp-t">⚠ ' + esc(tx.err) + ' · tentar de novo</span>';
    aviso(tx.err + (err && err.message ? ' (' + err.message + ')' : ''));
  });
}
// raspadinha às prestações: cada teto de odd é um passo (a % é dos passos feitos), para o ecrã não congelar
var RASPA_A_FAZER = false;
function raspaNovaPassos(prog) {
  if (RASPA_A_FAZER) return Promise.resolve();
  RASPA_A_FAZER = true;
  return new Promise(function (ok, falha) {
    var js = multJogos(), r = {legs: []}, teto = 0, i = 0, N = RASPA_TETOS.length;
    function passo() {
      try {
        if (i < N && !r.legs.length) {
          teto = RASPA_TETOS[i];
          if (raspaChega(js, teto, EST.rOdd)) {
            var op = {maxJ: RASPA_MAXJ, por: 'real', oMax: teto, U: 200};
            r = multCalc(js.filter(function () { return Math.random() >= 0.25; }), EST.rOdd, op);
            if (!r.legs.length) r = multCalc(js, EST.rOdd, op);
          }
          i++;
          prog(r.legs.length ? 0.8 : 0.8 * i / N);
          setTimeout(passo, 0); return;
        }
        var alt = r.legs.length ? multCalc(js, EST.rOdd, {maxJ: 8, por: 'real', U: 200}).legs : [];
        RASPA = {alvo: EST.rOdd, legs: r.legs, teto: teto, alt: alt.length ? multTot(alt) : null, nAlt: alt.length, raspado: false};
        var b = document.getElementById('r-box'); if (b) { b.innerHTML = raspaBox(); raspaCapa(); }
        RASPA_A_FAZER = false;
        if (!r.legs.length) { falha(new Error('não há jogos suficientes')); return; }
        ok();
      } catch (er) { RASPA_A_FAZER = false; falha(er); }
    }
    passo();
  });
}
raspaNova = function () {
  var b = document.querySelector('#v-apostas [data-rnova]');
  if (!b) return raspaNovaPassos(function () {});
  return btnProg(b, raspaNovaPassos, {load: 'A escolher', ok: 'Pronta, raspa!', err: 'Sem raspadinha'});
};
// atualizar as previsões sem recarregar a página: % real do que já chegou do dados.json
function baixaDados(prog) {
  return fetch('dados.json?t=' + Date.now(), {cache: 'no-store'}).then(function (r) {
    if (!r.ok) throw new Error('erro ' + r.status);
    var tam = +r.headers.get('content-length') || 0, comp = r.headers.get('content-encoding');
    var est = (tam && !comp) ? tam : (+localStorage.getItem('prev-tam') || 600000);
    if (!r.body || !r.body.getReader || !window.TextDecoder) { prog(null); return r.json(); }
    var rd = r.body.getReader(), partes = [], n = 0;
    return (function le() {
      return rd.read().then(function (x) {
        if (x.done) {
          try { localStorage.setItem('prev-tam', String(n)); } catch (e) {}
          var tudo = new Uint8Array(n), k = 0; partes.forEach(function (p) { tudo.set(p, k); k += p.length; });
          return JSON.parse(new TextDecoder('utf-8').decode(tudo));
        }
        partes.push(x.value); n += x.value.length; prog(Math.min(0.97, n / est));
        return le();
      });
    })();
  });
}
function atualizaAgora() {
  var b = document.getElementById('quando');
  return btnProg(b, function (prog) {
    return baixaDados(prog).then(function (d) {
      if (!d || !d.jogos) throw new Error('dados vazios');
      D = d; marcaTopo(d);
      var y = window.scrollY; RENDER[EST.vista](); topo(); window.scrollTo(0, y);
      aoVivo();
    });
  }, {load: 'A atualizar', ok: 'Atualizado', err: 'Sem ligação'});
}

// ---- 7. Menus que abrem a partir de quem os chamou, para cima ou para baixo conforme o espaço
var MENU = null;
function posiciona(el, r, larg) {
  var vw = document.documentElement.clientWidth, vh = window.innerHeight;
  var fundo = window.innerWidth < 900 ? 96 : 12;   // no telemóvel a barra de baixo tapa o fim do ecrã
  el.style.visibility = 'hidden'; el.style.left = '0px'; el.style.top = '0px';
  if (larg) el.style.width = larg + 'px';
  var mw = el.offsetWidth, mh = el.offsetHeight;
  var cima = r.bottom + 6 + mh > vh - fundo && r.top - 6 - mh > 8;
  var top = cima ? r.top - 6 - mh : r.bottom + 6;
  if (!cima && top + mh > vh - 8) { top = Math.max(8, vh - 8 - mh); }
  var left = larg ? r.left : r.right - mw;
  left = Math.max(8, Math.min(left, vw - mw - 8));
  el.style.left = left + 'px'; el.style.top = top + 'px';
  el.style.transformOrigin = Math.max(0, Math.min(mw, r.left + r.width / 2 - left)) + 'px ' + (cima ? mh + 'px' : '0px');
  el.classList.toggle('cima', cima);
  el.style.visibility = '';
  return cima;
}
function menuFecha(semFoco) {
  if (!MENU) return;
  var m = MENU; MENU = null;
  m.el.classList.remove('on'); m.el.classList.add('sai');
  if (m.trig) { m.trig.setAttribute('aria-expanded', 'false'); if (!semFoco && document.body.contains(m.trig)) m.trig.focus({preventScroll: true}); }
  setTimeout(function () { m.el.remove(); }, FX.calmo.matches ? 0 : 160);
}
function menuAbre(trig, itens) {
  var era = MENU && MENU.trig === trig; menuFecha(true);
  if (era) return;
  var el = document.createElement('div');
  el.className = 'menu'; el.setAttribute('role', 'menu');
  el.innerHTML = itens.map(function (x, i) { return x === '-' ? '<div class="menu-sep" role="separator"></div>' : '<button role="menuitem" data-mi="' + i + '"><span class="mi-ic" aria-hidden="true">' + x.ic + '</span>' + x.t + '</button>'; }).join('');
  document.body.appendChild(el);
  posiciona(el, trig.getBoundingClientRect());
  MENU = {el: el, trig: trig, itens: itens, y: window.scrollY};
  trig.setAttribute('aria-expanded', 'true');
  requestAnimationFrame(function () { el.classList.add('on'); });
  var b0 = el.querySelector('button'); if (b0) b0.focus({preventScroll: true});
  el.addEventListener('click', function (e) {
    var b = e.target.closest('[data-mi]'); if (!b) return;
    var it = itens[+b.dataset.mi]; menuFecha(true); it.fn();
  });
  el.addEventListener('keydown', function (e) {
    var bs = Array.prototype.slice.call(el.querySelectorAll('button')), i = bs.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); bs[(i + (e.key === 'ArrowDown' ? 1 : -1) + bs.length) % bs.length].focus(); }
    else if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); bs[e.key === 'Home' ? 0 : bs.length - 1].focus(); }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); menuFecha(); }
    else if (e.key === 'Tab') menuFecha(true);
  });
}
document.addEventListener('pointerdown', function (e) {
  if (MENU && !MENU.el.contains(e.target) && !MENU.trig.contains(e.target)) menuFecha(true);
}, true);
window.addEventListener('scroll', function () { if (MENU && Math.abs(window.scrollY - MENU.y) > 24) menuFecha(true); }, {passive: true});
window.addEventListener('resize', function () { menuFecha(true); });
function menuJogo(trig) {
  var id = trig.dataset.menu, j = D.jogos.filter(function (x) { return x.id === id; })[0]; if (!j) return;
  var it = [
    {ic: '🛡️', t: 'Página do ' + esc(nome(j.casa)), fn: function () { abreEquipa(j.casa); }},
    {ic: '🛡️', t: 'Página do ' + esc(nome(j.fora)), fn: function () { abreEquipa(j.fora); }}, '-'];
  [j.casa, j.fora].forEach(function (t) {
    it.push({ic: eFav(t) ? '★' : '☆', t: (eFav(t) ? 'Deixar de seguir o ' : 'Seguir o ') + esc(nome(t)), fn: function () { trocaFav(t); RENDER[EST.vista](); }});
  });
  it.push('-',
    {ic: '⚔️', t: 'Comparar no Frente a frente', fn: function () { EST.simC = j.casa; EST.simF = j.fora; EST.simN = false; guarda(); mostra('equipas'); var ff = document.getElementById('ff'); if (ff) ff.scrollIntoView({block: 'start'}); }},
    {ic: '↗', t: 'Partilhar a previsão', fn: function () { partilha(j.id); }},
    {ic: EST.abertos[j.id] ? '▴' : '▾', t: EST.abertos[j.id] ? 'Fechar os detalhes' : 'Ver todos os detalhes', fn: function () { EST.abertos[j.id] = !EST.abertos[j.id]; refazCartao(j.id); }});
  menuAbre(trig, it);
}

// ---- 8. Pesquisa que se expande (no topo, em qualquer separador)
var SRCH = {sel: -1, lista: []};
function srchAbre() {
  var top = document.querySelector('.top'), i = document.getElementById('srch-i');
  if (top.classList.contains('srch-on')) { i.focus(); return; }
  top.classList.add('srch-on'); document.getElementById('srch-b').setAttribute('aria-expanded', 'true');
  i.tabIndex = 0; i.value = ''; srchMostra('');
  setTimeout(function () { i.focus({preventScroll: true}); }, FX.calmo.matches ? 0 : 60);
}
function srchFecha() {
  var top = document.querySelector('.top'); if (!top.classList.contains('srch-on')) return;
  top.classList.remove('srch-on'); document.getElementById('srch-b').setAttribute('aria-expanded', 'false');
  var i = document.getElementById('srch-i'); i.tabIndex = -1; i.blur();
  var r = document.getElementById('srch-r'); r.classList.remove('on'); r.innerHTML = '';
}
function srchMostra(q) {
  var r = document.getElementById('srch-r'), i = document.getElementById('srch-i');
  q = semAcento(String(q).trim());
  SRCH.sel = -1; SRCH.lista = [];
  if (!D || q.length < 2) { r.classList.remove('on'); r.innerHTML = ''; return; }
  var ids = Object.keys(D.params.t).filter(function (t) { var e = D.equipas[t] || {}; return semAcento((e.n || '') + ' ' + (e.c || '') + ' ' + (e.a || '')).indexOf(q) >= 0; });
  ids.sort(function (a, b) { var na = semAcento(nomeLongo(a)), nb = semAcento(nomeLongo(b)); return (na.indexOf(q) === 0 ? 0 : 1) - (nb.indexOf(q) === 0 ? 0 : 1) || na.localeCompare(nb); });
  ids = ids.slice(0, 7);
  var h = '';
  if (!ids.length) h = '<div class="sr-vazio">Nenhuma equipa com «' + esc(i.value.trim()) + '» nas ligas da app.</div>';
  ids.forEach(function (t, k) {
    var l = D.params.liga[t], px = D.jogos.filter(function (j) { return (j.casa === t || j.fora === t) && estadoJogo(j).st === 'MARCADO'; })[0];
    h += '<div class="sr-l"><button class="sr-eq" role="option" id="sr-' + k + '" data-sreq="' + t + '">' + crest(t) + '<span><b>' + esc(nomeLongo(t)) + '</b><small>' + esc(D.comps[l] ? compNome(l) : 'Taças europeias') + '</small></span></button>';
    if (px) {
      var cas = px.casa === t, ad = cas ? px.fora : px.casa, d = dt(px.data);
      h += '<button class="sr-j" data-srir="' + px.id + '">' + esc(nomeDia(d)) + ' ' + fHora.format(d) + ' · ' + (cas ? 'vs ' : 'em ') + esc(nome(ad)) + ' <b>' + pcs(px.p[cas ? 0 : 2]) + '</b></button>';
    }
    h += '</div>';
    SRCH.lista.push(t);
  });
  r.innerHTML = h; r.setAttribute('role', 'listbox');
  var cx = i.getBoundingClientRect();
  r.classList.add('on');
  posiciona(r, cx, Math.min(cx.width + 40, document.documentElement.clientWidth - 16));
}
function srchMarca(k) {
  var bs = document.querySelectorAll('#srch-r .sr-eq'); if (!bs.length) return;
  SRCH.sel = (k + bs.length) % bs.length;
  bs.forEach(function (b, n) { b.classList.toggle('sel', n === SRCH.sel); });
  document.getElementById('srch-i').setAttribute('aria-activedescendant', 'sr-' + SRCH.sel);
  bs[SRCH.sel].scrollIntoView({block: 'nearest'});
}
function srchLiga() {
  document.getElementById('srch-b').addEventListener('click', srchAbre);
  document.getElementById('srch-x').addEventListener('click', srchFecha);
  var i = document.getElementById('srch-i');
  i.addEventListener('input', function () { srchMostra(i.value); });
  i.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); srchFecha(); document.getElementById('srch-b').focus(); }
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); srchMarca(SRCH.sel + (e.key === 'ArrowDown' ? 1 : -1)); }
    else if (e.key === 'Enter') { e.preventDefault(); var t = SRCH.lista[Math.max(0, SRCH.sel)]; if (t) { srchFecha(); abreEquipa(t); } }
  });
  i.addEventListener('blur', function () { setTimeout(function () { if (!i.value.trim() && document.activeElement !== i && !document.getElementById('srch-r').contains(document.activeElement)) srchFecha(); }, 150); });
  document.getElementById('srch-r').addEventListener('click', function (e) {
    var a = e.target.closest('[data-sreq]'), b = e.target.closest('[data-srir]');
    if (a) { srchFecha(); abreEquipa(a.dataset.sreq); }
    else if (b) { srchFecha(); irPara(b.dataset.srir); }
  });
  document.addEventListener('pointerdown', function (e) {
    var s = document.getElementById('srch'), r = document.getElementById('srch-r');
    if (document.querySelector('.top.srch-on') && !s.contains(e.target) && !r.contains(e.target) && !document.getElementById('srch-i').value.trim()) srchFecha();
  });
  window.addEventListener('resize', function () { var r = document.getElementById('srch-r'); if (r.classList.contains('on')) posiciona(r, i.getBoundingClientRect(), Math.min(i.getBoundingClientRect().width + 40, document.documentElement.clientWidth - 16)); });
}
srchLiga();

// ---- 4. Pílula que desliza nos separadores, filtros e botões de escolha (uma só opção ativa)
var GL_SEL = '.chips, .seg, .toggle, #tabs, .dias, .m-op', GL_MEM = {}, glPedido = 0;
function glChave(c) {
  if (c.id === 'tabs') return 'tabs';
  var b = c.querySelector(':scope > button'), at = '';
  if (b) for (var i = 0; i < b.attributes.length; i++) if (b.attributes[i].name.indexOf('data-') === 0) { at = b.attributes[i].name; break; }
  var cart = c.closest('[data-j]');
  return (cart ? cart.dataset.j + '|' : '') + c.classList[0] + '|' + at;
}
function glUm(c) {
  var bs = c.querySelectorAll(':scope > button'), on = c.querySelectorAll(':scope > button.on'), pill = c.querySelector(':scope > .glide');
  if (bs.length < 2 || on.length !== 1 || !c.offsetWidth) {
    if (c.classList.contains('gl')) c.classList.remove('gl');
    if (pill) pill.remove();
    return;
  }
  var t = on[0], ic = c.id === 'tabs' ? t.querySelector('.ic') : null;
  var g = {x: t.offsetLeft + (ic ? ic.offsetLeft : 0), y: t.offsetTop + (ic ? ic.offsetTop : 0), w: (ic || t).offsetWidth, h: (ic || t).offsetHeight};
  var k = glChave(c), velho = GL_MEM[k];
  GL_MEM[k] = g;
  var poe = function (el, v) { el.style.width = v.w + 'px'; el.style.height = v.h + 'px'; el.style.transform = 'translate(' + v.x + 'px,' + v.y + 'px)'; };
  if (!pill) {
    pill = document.createElement('span'); pill.className = 'glide'; pill.setAttribute('aria-hidden', 'true');
    c.insertBefore(pill, c.firstChild);
    pill.style.transition = 'none'; poe(pill, velho || g);
    if (!c.classList.contains('gl')) c.classList.add('gl');
    void pill.offsetWidth; pill.style.transition = '';
    if (velho) poe(pill, g);
  } else {
    if (!c.classList.contains('gl')) c.classList.add('gl');
    if (pill.style.width !== g.w + 'px' || pill.style.transform !== 'translate(' + g.x + 'px,' + g.y + 'px)') poe(pill, g);
  }
}
function glTudo() { glPedido = 0; document.querySelectorAll(GL_SEL).forEach(glUm); }
function glPede() { if (!glPedido) glPedido = requestAnimationFrame(glTudo); }
new MutationObserver(glPede).observe(document.body, {childList: true, subtree: true, attributes: true, attributeFilter: ['class']});
window.addEventListener('resize', glPede);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(glPede);

// ---- 3. Botões magnéticos e 9. inclinação dos cartões (só com rato; nada no telemóvel nem com «menos movimento»)
var MAG_SEL = '.btn, .pill, .voltar, .resumo-ir, .srch-b, #quando', TILT_SEL = '.hero, .jogo:not(.aberto), .favc, .big, .r-card, .resumo';
var FXP = {x: 0, y: 0, vx: 0, vy: 0, t: 0, raf: 0, mag: [], tilt: null};
function fxFrame() {
  FXP.raf = 0;
  // ímanes: puxam até 6 px na direção do rato quando ele está a menos de 36 px do botão
  var novos = [];
  document.querySelectorAll(MAG_SEL).forEach(function (b) {
    if (b.disabled || b.classList.contains('bp-load')) return;
    var r = b.getBoundingClientRect(), mx = b._mx || 0, my = b._my || 0;
    var cx = r.left + r.width / 2 - mx, cy = r.top + r.height / 2 - my, dx = FXP.x - cx, dy = FXP.y - cy;
    var fx = Math.max(0, Math.abs(dx) - r.width / 2), fy = Math.max(0, Math.abs(dy) - r.height / 2), dist = Math.sqrt(fx * fx + fy * fy);
    if (dist < 36 && r.bottom > 0 && r.top < window.innerHeight) novos.push([b, dx, dy, 1 - dist / 36, r]);
  });
  FXP.mag.forEach(function (b) { if (!novos.some(function (n) { return n[0] === b; })) { b._mx = b._my = 0; b.style.removeProperty('--mx'); b.style.removeProperty('--my'); b.classList.remove('fx-live'); } });
  FXP.mag = novos.map(function (n) {
    var b = n[0], k = n[3], lim = 6;
    b._mx = Math.max(-lim, Math.min(lim, n[1] * 0.22 * k)); b._my = Math.max(-lim * 0.6, Math.min(lim * 0.6, n[2] * 0.3 * k));
    b.classList.add('fx-live'); b.style.setProperty('--mx', b._mx.toFixed(2) + 'px'); b.style.setProperty('--my', b._my.toFixed(2) + 'px');
    return b;
  });
  // inclinação: a posição do rato e a velocidade a que se mexe (até 3°; 1,6° nos cartões de jogo, que são largos)
  var T = FXP.tilt;
  if (T && T.el.isConnected) {
    var r = T.el.getBoundingClientRect();
    var px = (FXP.x - r.left) / r.width - 0.5, py = (FXP.y - r.top) / r.height - 0.5;
    var max = T.el.classList.contains('jogo') ? 1.6 : 3;
    var ty = px * max * 1.4 + Math.max(-1, Math.min(1, FXP.vx * 0.9)) * max * 0.6;
    var tx = -py * max * 1.4 - Math.max(-1, Math.min(1, FXP.vy * 0.9)) * max * 0.6;
    T.rx += (Math.max(-max, Math.min(max, tx)) - T.rx) * 0.2; T.ry += (Math.max(-max, Math.min(max, ty)) - T.ry) * 0.2;
    T.el.style.setProperty('--rx', T.rx.toFixed(2) + 'deg'); T.el.style.setProperty('--ry', T.ry.toFixed(2) + 'deg');
    FXP.vx *= 0.85; FXP.vy *= 0.85;
    if (Math.abs(FXP.vx) > 0.01 || Math.abs(FXP.vy) > 0.01 || Math.abs(tx - T.rx) > 0.05 || Math.abs(ty - T.ry) > 0.05) FXP.raf = requestAnimationFrame(fxFrame);
  }
}
function tiltSolta() {
  var T = FXP.tilt; if (!T) return; FXP.tilt = null;
  T.el.classList.remove('fx-live'); T.el.style.removeProperty('--rx'); T.el.style.removeProperty('--ry');
}
document.addEventListener('pointermove', function (e) {
  if (e.pointerType !== 'mouse' || !FX.ok()) { if (FXP.tilt) tiltSolta(); return; }
  var t = performance.now(), dt_ = Math.max(8, t - (FXP.t || t - 16));
  FXP.vx = 0.7 * FXP.vx + 0.3 * (e.clientX - FXP.x) / dt_; FXP.vy = 0.7 * FXP.vy + 0.3 * (e.clientY - FXP.y) / dt_;
  FXP.x = e.clientX; FXP.y = e.clientY; FXP.t = t;
  var c = e.target.closest && e.target.closest(TILT_SEL);
  if (c && e.buttons) c = null;   // a carregar no botão: fica a compressão, sem inclinar
  if (!FXP.tilt || FXP.tilt.el !== c) { tiltSolta(); if (c) { FXP.tilt = {el: c, rx: 0, ry: 0}; c.classList.add('fx-live'); } }
  if (!FXP.raf) FXP.raf = requestAnimationFrame(fxFrame);
}, {passive: true});
document.addEventListener('pointerleave', function () { tiltSolta(); FXP.x = FXP.y = -999; if (!FXP.raf) FXP.raf = requestAnimationFrame(fxFrame); });
document.addEventListener('pointerdown', function (e) { if (FXP.tilt && e.pointerType === 'mouse') tiltSolta(); });
FX.calmo.addEventListener && FX.calmo.addEventListener('change', function () { tiltSolta(); FXP.x = FXP.y = -999; fxFrame(); });

// ---- 5. Do esqueleto para o conteúdo: cada separador entra com um fade curto (o esqueleto tem a forma dos cartões)
function entra(v) {
  var s = document.getElementById('v-' + v); if (!s || FX.calmo.matches) return;
  s.classList.remove('entra'); void s.offsetWidth; s.classList.add('entra');
}

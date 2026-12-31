/* Panel interactivo de Ba-Thoot: el widget dibujado en HTML, con sus cinco formatos, sus tonos, claro u oscuro y la
   pastilla en fila o en columna. Va cambiando solo hasta que alguien lo toca. Medidas y colores: src/app/rows.rs y
   src/theme.rs del programa; si cambian allí, cambiarlos también aquí y en css/demo-ba-thoot.css.
   Se monta en cada .btd: con data-controles lleva los controles debajo y, sin él, solo rota; data-escala es el tamaño máximo, y
   los textos van en un JSON dentro. */
(function () {
  'use strict';
  var TRAZOS = {
    a: 'M4 14V8l4-4h8l4 4v6M3 14h4.5v6.5H3zM16.5 14H21v6.5h-4.5z',
    g: 'M2.5 6h19v12.5H18L15 15H9l-3 3.5H2.5zM6 10.5h4M8 8.5v4M16.5 10.5h.01',
    r: 'M6 3h12v18H6zM12 7v4',
    k: 'M2.5 5.5h19v13h-19zM7 10h.01M12 10h.01M17 10h.01M8 14.5h8',
    app: 'M3 6h9v15H3zM6 3h3M16 8l2 2.5v6L16 19M19.5 5l2.8 4v9l-2.8 4',
    mas: 'M12 5v14M5 12h14', menos: 'M5 12h14', puntos: 'M6 12h.01M12 12h.01M18 12h.01',
    ajustes: 'M3 7.5h9M12 5h5v5h-5zM17 7.5h4M3 16.5h4M7 14h5v5H7zM12 16.5h9',
    fila: 'M2 8.5h20v7H2zM8.7 8.5v7M15.3 8.5v7', columna: 'M8.5 2h7v20h-7zM8.5 8.7h7M8.5 15.3h7',
    luna: 'M14 3.5H9l-5 5v7l5 5h6.5L20 16h-5.5l-4-4V7z', sol: 'M8.5 8.5h7v7h-7zM12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M5 5l1.5 1.5M17.5 17.5L19 19M19 5l-1.5 1.5M6.5 17.5L5 19'
  };
  // Nombre, icono, grupo y batería: los mismos dispositivos inventados de las capturas.
  var APARATOS = [['Vento 700', 'a', 'auriculares', 80], ['Brisa Buds', 'a', 'auriculares', 35], ['Pulsar Pad', 'g', 'mandos', 45], ['Trazo M2', 'r', 'raton', 15], ['Norte 60', 'k', 'raton', 100]];
  var TONOS = 6, EN_PASTILLA = 3;
  // Lo que enseña mientras nadie lo toca: formato, tono, claro y en columna.
  var RONDA = [[0, 0, 0, 1], [1, 0, 1, 0], [3, 1, 0, 1], [2, 2, 0, 0], [4, 3, 0, 1], [0, 5, 1, 0]];

  function icono(n, t) { return '<svg class="btd-i" width="' + t + '" height="' + t + '" viewBox="0 0 24 24" aria-hidden="true"><path d="' + TRAZOS[n] + '"/></svg>'; }
  function nivel(b) { return b <= 20 ? 'baja' : b <= 50 ? 'media' : ''; }

  function montar(raiz) {
    var x = JSON.parse(raiz.querySelector('script').textContent), controles = 'controles' in raiz.dataset, tope = +raiz.dataset.escala || 1;
    var e = { f: 0, t: 0, l: 0, c: 1, on: [1, 0, 1, 1, 1] }, tocado = false, turno = 0, reloj = 0, visible = false, alto = 0, larga = 368;
    function pct(b) { return x.pct.replace('#', b); }
    function par(n, b) { return x.par.replace('$', n).replace('#', pct(b)); }

    // ---- El panel ----
    function marco(i, t) {
      var a = APARATOS[i], on = e.on[i], g = t < 36 ? 2 : 3, m = g / 2, d = 'M' + m + ' ' + m + 'H' + (t - m) + 'V' + (t - m) + 'H' + m + 'z';
      var lleno = on ? '<path class="filo" pathLength="100" stroke-dasharray="' + a[3] + ' 200" stroke-width="' + (g + 1) + '" d="' + d + '"/><path class="nivel" pathLength="100" stroke-dasharray="' + a[3] + ' 200" stroke-width="' + g + '" d="' + d + '"/>' : '';
      return '<span class="btd-marco ' + (on ? '' : 'apagado') + '" data-n="' + nivel(a[3]) + '" style="width:' + t + 'px;height:' + t + 'px"><svg viewBox="0 0 ' + t + ' ' + t + '" aria-hidden="true"><path class="via" stroke-width="' + g + '" d="' + d + '"/>' + lleno + '</svg>' + icono(a[1], t / 2) + '</span>';
    }
    function tramos(b, n) {
      var s = '', c = Math.max(1, Math.floor((b * n + 50) / 100));
      for (var i = 0; i < n; i++) s += '<u' + (i < c ? ' class="si"' : '') + '></u>';
      return '<span class="btd-tramos" data-n="' + nivel(b) + '">' + s + '</span>';
    }
    function boton(i, clase) {
      var on = e.on[i], t = on ? x.desconectar : x.conectar;
      return '<button type="button" class="' + (clase || 'btd-boton') + (on ? '' : ' tinte') + '" data-k="on' + i + '" aria-label="' + t + ': ' + APARATOS[i][0] + '">' + (e.f === 4 ? t.toLowerCase() : t) + '</button>';
    }
    function estado(i) {
      var b = APARATOS[i][3];
      if (!e.on[i]) return '<small class="gris">' + par(x.ultimo, b) + '</small>';
      return b <= 20 ? '<small class="fuerte">' + par(x.baja, b) + '</small>' : '<small>' + par(x.bateria, b) + '</small>';
    }
    function cabecera() {
      return '<div class="btd-cab' + (e.f === 4 ? ' consola' : '') + '"><i class="btd-llave"></i><b>' + (e.f === 4 ? 'bluetooth' : 'Bluetooth') + '</b>' +
        ['mas', 'ajustes', 'menos'].map(function (n) { return '<span class="btd-ico">' + icono(n, 20) + '</span>'; }).join('') + '</div>';
    }
    function lista() {
      var s = '', grupo = '';
      APARATOS.forEach(function (a, i) {
        var on = e.on[i], n = nivel(a[3]);
        if (e.f === 0) {
          if (a[2] !== grupo) { s += '<div class="btd-grupo">' + x[a[2]] + '</div>'; grupo = a[2]; }
          s += '<div class="btd-fila">' + marco(i, 40) + '<span class="btd-txt"><b>' + a[0] + '</b>' + estado(i) + '</span>' + boton(i) + '</div>';
        } else if (e.f === 1) {
          s += '<div class="btd-ancha' + (on ? '' : ' gris') + '">' + (on ? '<div>' + icono(a[1], 20) + '<b>' + a[0] + '</b><strong>' + pct(a[3]) + '</strong>' + icono('puntos', 18) + '</div>' + tramos(a[3], 20)
            : '<div>' + icono(a[1], 20) + '<span class="btd-txt"><b>' + a[0] + '</b>' + estado(i) + '</span>' + boton(i) + icono('puntos', 18) + '</div>') + '</div>';
        } else if (e.f === 2) {
          s += '<div class="btd-casilla' + (on ? '' : ' gris') + '">' + marco(i, 40) + icono('puntos', 18) + (on ? '<strong>' + pct(a[3]) + '</strong>' : boton(i)) + '<b>' + a[0] + '</b></div>';
        } else if (e.f === 3) {
          s += '<div class="btd-llena' + (on ? '' : ' gris') + '" data-n="' + n + '">' + (on ? '<em style="width:' + a[3] + '%"></em>' : '') + icono(a[1], 20) + '<span class="btd-txt"><b>' + a[0] + '</b>' +
            (on ? (n === 'baja' ? '<small class="fuerte">' + x.baja + '</small>' : '<small>' + x.conectado + '</small>') : estado(i)) + '</span>' + (on ? '<strong>' + pct(a[3]) + '</strong>' : boton(i)) + icono('puntos', 18) + '</div>';
        } else {
          s += '<div class="btd-linea' + (on ? '' : ' gris') + '" data-n="' + n + '"><span>' + a[0].toLowerCase() + '</span><s></s>' + (on ? '<span class="marca">' + pct(a[3]) + '</span>' : boton(i, 'btd-enlace')) + '</div>';
        }
      });
      return '<div class="btd-lista f' + e.f + '">' + s + '</div>';
    }
    function pastilla() {
      var van = APARATOS.map(function (a, i) { return i; }).filter(function (i) { return e.on[i]; }), s = '';
      if (!van.length) return '<span class="btd-nada">' + icono('app', 20) + '<b>' + x.nada + '</b></span>';
      van.slice(0, EN_PASTILLA).forEach(function (i) {
        var a = APARATOS[i], p = pct(a[3]);
        s += '<span class="btd-pieza" data-n="' + nivel(a[3]) + '">' + [marco(i, 32) + '<b>' + p + '</b>', icono(a[1], 20) + tramos(a[3], 10) + '<b>' + p + '</b>', '<b' + (a[3] > 99 ? ' class="tres"' : '') + '>' + a[3] + '</b>',
          '<em style="width:' + a[3] + '%"></em>' + icono(a[1], 20) + '<b>' + p + '</b>', '<span class="marca">' + p + '</span>'][e.f] + '</span>';
      });
      if (van.length > EN_PASTILLA) s += '<span class="btd-mas">+' + (van.length - EN_PASTILLA) + '</span>';
      return s;
    }

    // ---- Los controles ----
    function opcion(k, v, dentro, nombre) { return '<button type="button" data-k="' + k + v + '" aria-pressed="' + (e[k] === v) + '"' + (nombre ? ' aria-label="' + nombre + '" title="' + nombre + '"' : '') + '>' + dentro + '</button>'; }
    var formatos = x.formatos.map(function (n, i) { return opcion('f', i, n); }).join('');
    var tonos = x.tonos.map(function (n, i) { return opcion('t', i, '<i data-t="' + i + '"></i>', n); }).join('');
    var fondos = opcion('l', 0, icono('luna', 18), x.oscuro) + opcion('l', 1, icono('sol', 18), x.claro);
    var sentido = '<button type="button" class="btd-sentido" data-k="c" aria-label="' + x.columna + '" title="' + x.columna + '">' + icono('fila', 18) + icono('columna', 18) + '</button>';

    raiz.innerHTML = '<div class="btd-escena"><div class="btd-w btd-panel"></div><div class="btd-w btd-past" aria-hidden="true"></div></div>' +
      (controles ? '<div class="btd-barra"><div class="btd-formatos" role="group" aria-label="' + x.formato + '">' + formatos + '</div><div class="btd-resto"><div class="btd-tonos" role="group" aria-label="' + x.tono + '">' + tonos + '</div><div class="btd-pares" role="group" aria-label="' + x.fondo + '">' + fondos + '</div>' + sentido + '</div></div>' : '');
    raiz.classList.add('lista');
    var escena = raiz.querySelector('.btd-escena'), panel = escena.firstChild, past = escena.lastChild, pintado = '';

    function pintar() {
      var foco = document.activeElement, clave = raiz.contains(foco) && foco.dataset.k;
      raiz.dataset.t = e.t; raiz.dataset.l = e.l;
      past.className = 'btd-w btd-past f' + e.f + (e.c ? ' en-columna' : '');
      var que = e.f + e.on.join('');
      if (que !== pintado) {
        pintado = que;
        panel.innerHTML = cabecera() + lista();
        past.innerHTML = pastilla();
      }
      raiz.querySelectorAll('[data-k]').forEach(function (b) {
        var k = b.dataset.k;
        if (/^[ftl]\d$/.test(k)) b.setAttribute('aria-pressed', e[k[0]] === +k[1]);
        if (k === 'c') b.setAttribute('aria-pressed', !!e.c);
      });
      if (clave && !document.contains(foco)) { var b = raiz.querySelector('[data-k="' + clave + '"]') || panel.querySelector('button'); if (b) b.focus({ preventScroll: true }); }
      colocar();
    }
    // La pastilla, encima si va en fila y al lado si va en columna, como en el programa. Todo encoge si no cabe y queda centrado.
    function colocar() {
      // En fila, siempre a la misma escala: la de la pastilla más larga.
      var hay = escena.clientWidth, w = past.offsetWidth, ancho = e.c ? 380 + w : Math.max(368, w), k0 = Math.min(tope, hay / larga), k = e.c ? Math.min(tope, hay / ancho) : k0;
      if (!hay) return;
      var h = (alto + 56) * k0, x0 = (hay - ancho * k) / 2, y0 = (h - (panel.offsetHeight + (e.c ? 0 : 56)) * k) / 2;
      escena.style.height = Math.ceil(h) + 'px';
      panel.style.transform = 'translate(' + x0 + 'px,' + (y0 + (e.c ? 0 : 56) * k) + 'px) scale(' + k + ')';
      past.style.transform = 'translate(' + (x0 + (e.c ? 380 * k : 0)) + 'px,' + y0 + 'px) scale(' + k + ')';
    }
    // El alto del formato más alto, para que la página no salte al cambiar.
    function medir() {
      var f = e.f; alto = 0;
      [0, 1, 2, 3, 4].forEach(function (i) { e.f = i; panel.innerHTML = cabecera() + lista(); alto = Math.max(alto, panel.offsetHeight); });
      e.f = 1; past.className = 'btd-w btd-past f1'; past.innerHTML = pastilla(); larga = Math.max(368, past.offsetWidth);
      e.f = f; pintado = '';
    }
    function parar() { tocado = true; clearInterval(reloj); reloj = 0; }
    function girar() {
      var quieto = tocado || !visible || matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (quieto) { clearInterval(reloj); reloj = 0; return; }
      if (!reloj) reloj = setInterval(function () {
        // El aviso de que ha salido de la pantalla puede tardar: se mira también aquí.
        var y = escena.getBoundingClientRect();
        if (y.bottom < 0 || y.top > innerHeight || document.hidden || raiz.matches(':hover') || raiz.querySelector(':focus-visible')) return;
        var r = RONDA[turno = (turno + 1) % RONDA.length];
        e.f = r[0]; e.t = r[1]; e.l = r[2]; e.c = r[3]; pintar();
      }, 3600);
    }
    raiz.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-k]');
      if (!b) return;
      if (controles) parar();
      var k = b.dataset.k;
      if (k === 'c') e.c = e.c ? 0 : 1;
      else if (k.slice(0, 2) === 'on') e.on[k[2]] = e.on[k[2]] ? 0 : 1;
      else e[k[0]] = +k[1];
      pintar();
    });
    medir(); pintar();
    requestAnimationFrame(function () { raiz.classList.add('viva'); });
    new ResizeObserver(function () { if (!alto) { medir(); pintar(); } else colocar(); }).observe(escena);
    if (document.fonts) document.fonts.ready.then(function () { medir(); pintar(); });
    new IntersectionObserver(function (v) { visible = v[v.length - 1].isIntersecting; girar(); }, { threshold: .4 }).observe(escena);
  }
  document.querySelectorAll('.btd').forEach(montar);
})();

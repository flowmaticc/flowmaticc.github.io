---
layout: null
# Jekyll rellena los textos: _data/aviso_idioma.yml
---
/**
 * lang-redirect.js
 * En las páginas en español, si el navegador está en otro idioma muestra un aviso
 * descartable con un enlace a esta misma página en ese idioma. No redirige: así
 * buscadores, IA y personas ven la dirección que han pedido.
 * (El nombre del archivo se conserva de cuando redirigía.)
 */
(function () {
  const TEXTOS = {{ site.data.aviso_idioma | jsonify }};
  // Códigos del navegador que no coinciden con los de la web
  const ALIAS = { no: 'nb', nn: 'nb', tl: 'fil' };
  const CERRADO = 'lang_aviso_cerrado';

  // El almacenamiento puede estar bloqueado: el aviso sale igualmente
  try {
    if (localStorage.getItem(CERRADO)) return;                      // ya lo descartó
    if (sessionStorage.getItem('lang_chosen') === 'manual') return; // ya eligió idioma
  } catch (e) {}

  let idioma = (navigator.language || 'es').toLowerCase().split('-')[0];
  idioma = ALIAS[idioma] || idioma;
  if (idioma === 'es' || !TEXTOS[idioma]) return;

  // Las direcciones salen de los hreflang de la página: solo hay enlace si la traducción
  // existe. Si no existe en el idioma del navegador, se ofrece la inglesa.
  const alterna = l => document.querySelector('link[rel="alternate"][hreflang="' + l + '"]');
  let enlace = alterna(idioma);
  if (!enlace) { idioma = 'en'; enlace = alterna(idioma); }
  if (!enlace) return;

  const texto = TEXTOS[idioma];
  const aviso = document.createElement('div');
  aviso.className = 'aviso-idioma';
  aviso.lang = idioma;
  aviso.setAttribute('role', 'region');
  aviso.setAttribute('aria-label', texto.ver);
  aviso.setAttribute('data-nosnippet', '');   // que no salga en los extractos de los buscadores

  const ir = document.createElement('a');
  // Ruta relativa al sitio, para que funcione también en local
  ir.href = new URL(enlace.href).pathname + location.search + location.hash;
  ir.hreflang = idioma;
  ir.textContent = texto.ver + ' →';
  ir.setAttribute('data-umami', 'idioma');
  ir.setAttribute('data-umami-donde', 'aviso-' + idioma);
  ir.addEventListener('click', () => {
    try { sessionStorage.setItem('lang_chosen', 'manual'); } catch (e) {}
  });

  const cerrar = document.createElement('button');
  cerrar.type = 'button';
  cerrar.textContent = '×';
  cerrar.setAttribute('aria-label', texto.cerrar);
  cerrar.title = texto.cerrar;
  cerrar.addEventListener('click', () => {
    try { localStorage.setItem(CERRADO, '1'); } catch (e) {}
    aviso.remove();
  });

  aviso.append(ir, cerrar);
  document.body.appendChild(aviso);
})();

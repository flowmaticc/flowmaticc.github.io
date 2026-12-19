---
layout: null
# Jekyll rellena la lista: los idiomas de Vexo en _data/herramientas.yml (incluye los de toda la web)
---
/**
 * lang-redirect.js
 * Auto-detects browser language and redirects to the matching version.
 * Only runs on the ES pages (the other languages live under /<code>/).
 * Respects user choice: if they manually navigated, don't redirect again.
 */
(function () {
  // Supported language prefixes
  {%- assign _vexo = site.data.herramientas | where: 'id', 'vexo' | first %}
  const SUPPORTED = {{ _vexo.idiomas | jsonify }}.filter(l => l !== 'es');
  // Códigos del navegador que no coinciden con los de la web
  const ALIAS = { no: 'nb', nn: 'nb', tl: 'fil' };

  // Don't redirect if already on a language-prefixed path
  const path = window.location.pathname;
  const onLangPath = SUPPORTED.some(l => path.startsWith('/' + l + '/') || path === '/' + l);
  if (onLangPath) return;

  // Don't redirect if the user already made a manual language choice
  const chosen = sessionStorage.getItem('lang_chosen');
  if (chosen) return;

  // Get browser language (e.g. "fr-FR" → "fr")
  let browserLang = (navigator.language || navigator.userLanguage || 'es').toLowerCase().split('-')[0];
  browserLang = ALIAS[browserLang] || browserLang;

  // Spanish is default — no redirect needed
  if (browserLang === 'es') return;

  // Find a supported match
  let match = SUPPORTED.find(l => l === browserLang);
  if (!match) return; // Unknown language → stay on ES (fallback)

  // Pages that only exist in some languages declare them in <meta name="available-langs">.
  // If the browser language isn't one of them, use English when available; otherwise stay.
  const meta = document.querySelector('meta[name="available-langs"]');
  if (meta) {
    const available = meta.content.split(',').map(s => s.trim());
    if (!available.includes(match)) {
      if (!available.includes('en')) return;
      match = 'en';
    }
  }

  // Build target URL preserving the current path suffix
  // e.g. /novedades/ → /en/changelog/  (special mapping)
  let targetPath = '/' + match + path;

  // Special path mappings ES → other lang
  if (match === 'en') {
    targetPath = targetPath.replace('/novedades/', '/changelog/');
  } else {
    // fr/de/pt also use /changelog/
    targetPath = targetPath.replace('/novedades/', '/changelog/');
  }

  // Las estadísticas (visitas.js) no cuentan la página de la que se redirige
  window.__vexoRedirigiendo = true;

  // Mark as auto-redirected so we don't loop
  sessionStorage.setItem('lang_chosen', 'auto');

  window.location.replace(targetPath);
})();

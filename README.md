# flowmaticc.github.io

Web de **Flowmaticc**: herramientas pequeñas y gratuitas para tareas concretas.
Jekyll en GitHub Pages (rama `main` = lo publicado).

## Estructura

| Dirección | Qué es |
|---|---|
| `/` (+ `/en/`, `/fr/`…) | Portada: una tarjeta por herramienta (sale de `_data/herramientas.yml`) |
| `/vexo/` | Vexo, con su subsección: `extension/` (Position Caret), `novedades/` (`/xx/vexo/changelog/` en otros idiomas) y `ayuda/` |
| `/garbillo/` | Garbillo (español e inglés), con `privacidad/` (`/en/garbillo/privacy/`) |
| `/qr-flow/` | QR-Flow, lector QR seguro (español e inglés), con `privacidad/` (`/en/qr-flow/privacy/`). Misma estructura que Garbillo (`_includes/pages/qrflow-body.html`, textos en `qrflow:`) |
| `/mobile-login/` | MobileLogin, huella del móvil para entrar en Linux (español e inglés), con `privacidad/` (`/en/mobile-login/privacy/`). Capturas pendientes: ver `_includes/pages/mobilelogin-body.html` y `visual:` en `_data/herramientas.yml` |
| `/bluetooth/` | Widget de Bluetooth para Windows, **próximamente y sin nombre** (54 idiomas), con `ayuda/` y `privacidad/`. Las páginas y sus textos los genera `_herramientas/bluetooth.py` |
| `/google-auth-extractor/` | Google Auth Extractor (8 idiomas) |
| `/guias/` | Guías en español (`_layouts/guia.html`; la lista y los enlaces desde cada herramienta salen de `_data/guias.yml`) |
| `/legal/…` | Textos legales comunes |
| `/config/endpoints.json` | Direcciones que lee Vexo para actualizarse. **No mover nunca** |

Las direcciones antiguas (`/utilities/extension/`, `/utilities/bloqueador-android/`, `/utilities/google-auth/`, `/novedades/`, `/xx/changelog/`, `/ayuda/`)
redirigen a las nuevas (`_layouts/redirect.html`): Vexo instalado y la ficha de la Chrome Web Store las usan.

Los vídeos de `/vexo/` (dos por idioma) están en su propio repositorio, `flowmaticc/vexo-videos` (también GitHub Pages, `links.videos` en `_config.yml`): pesan unos 230 MB. En `/vexo/` salen como dos tarjetas (`<tipo>-<idioma>.jpg`) que se amplían al pulsarlas; en la portada, la tarjeta de Vexo reproduce sola el de ejemplos mientras se ve en pantalla, sin controles, y se amplía al pulsarla (`visual-herramienta.html`). Duraciones: `_data/videos_vexo.json`, que genera `herramientas/videos_idiomas.py --web` del repositorio de Vexo.

## Añadir una herramienta

1. Una entrada en `_data/herramientas.yml` (nombre, estado, plataformas, ruta, visual y textos por idioma).
2. Su página (con `seccion: <id>` en la cabecera para que el menú la marque).
3. La portada, el menú «Herramientas» y el pie la incluyen solos.

## Piezas

- `_includes/navbar-v2.html`, `footer-v2.html`: cabecera y pie de Flowmaticc. El selector de idioma lleva a la misma página en el otro idioma (`url-idioma.html`).
- `_includes/vexo-subnav.html`: barra de Vexo (Extensión, Novedades, Ayuda, Descargar) en las páginas con `seccion: vexo`.
- `_includes/demo-vexo.html` + `js/demo-vexo.js` + `_data/demo_vexo.yml`: demo interactiva de Vexo (escribir `/` en un correo y usar el popup, con el aspecto del popup real de `rust/vexo/src/popup.rs`). Plantillas de ejemplo en los 8 idiomas.
- Aviso «ver en tu idioma» de las páginas en español: `js/lang-redirect.js` + `_data/aviso_idioma.yml` (un texto por idioma). No redirige.
- Textos: `_data/i18n/<idioma>.yml` (`sitio:` para lo común, `vexo:` para la página de Vexo…).
- Marca: `img/marca/` (icono y `og-flowmaticc.png`), `img/vexo/og-vexo.png`. Se generan con `_herramientas/crear_iconos.py` y `_herramientas/crear_og.py`.

## Widget de Bluetooth

- Textos: `_herramientas/bluetooth/<idioma>.txt`, una línea por texto en el orden de `_claves.txt`. Tras cambiarlos: `python _herramientas/bluetooth.py textos` (los comprueba y escribe `_data/bluetooth/` y las páginas; no editar esos a mano).
- Capturas: `python _herramientas/bluetooth.py capturas <carpeta>` con las que dibuja el programa (`src/app/shots.rs` de su proyecto).
- **Ponerle nombre**: en `_data/herramientas.yml`, `nombre:` y quitar `sin_nombre`; después, `python _herramientas/bluetooth.py textos` (lo pone en el título de las páginas). Las capturas no llevan nombre: no hay que rehacerlas.
- **Publicarlo**: ahí mismo, el enlace en `store:` y `estado: estable`. Los botones «Próximamente» pasan a ser de descarga. Cambiar también la primera pregunta (cuándo sale y cómo se llamará) y la línea 67 de cada texto.

## Probar en local

Ruby + `gem install jekyll -v "~>3.10"` y, en esta carpeta, `jekyll serve` → http://127.0.0.1:4000

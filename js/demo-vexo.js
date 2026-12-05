/**
 * demo-vexo.js — Demo interactiva de Vexo (ver _includes/demo-vexo.html).
 *
 * Un correo de mentira: al escribir «/» sale el popup con el aspecto del real
 * (rust/vexo/src/popup.rs: fondo #202030, filas de 32 px, la elegida en azul
 * #0078D4, pastilla W/O/T/P/F con su color y la carpeta a la derecha). Lo que
 * se escribe tras «/» filtra; ↑↓ eligen; Enter, Tab o clic pegan la plantilla
 * con su formato; Esc cierra.
 *
 * La línea que se escribe vive en un <textarea> oculto (así funcionan también
 * los teclados de móvil y los acentos). Si nadie la toca, la demo se escribe
 * sola una vez al verse.
 */
(function () {
  "use strict";

  const PASTILLA = {
    docx: ["#1565C0", "W"], odt: ["#1A6B3C", "O"], txt: ["#5D3B8C", "T"],
    web: ["#0F766E", "P"], firma: ["#B45309", "F"]
  };

  const norm = s => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function iniciar(raiz) {
    const plantillas = JSON.parse(raiz.querySelector(".dv-datos").textContent);
    const cuerpo = raiz.querySelector(".dv-cuerpo");
    const doc = raiz.querySelector(".dv-doc");
    const hoja = raiz.querySelector(".dv-hoja");
    const entrada = raiz.querySelector(".dv-entrada");
    const popup = raiz.querySelector(".dv-popup");
    const pista = raiz.querySelector(".dv-pista");
    const docInicial = doc.innerHTML;

    let linea, texto, inicio = -1, resultados = [], sel = 0, auto = null, tocada = false;

    function enlazar() {
      linea = doc.querySelector(".dv-linea");
      texto = linea.querySelector(".dv-texto");
    }
    enlazar();

    function pintarLinea() {
      texto.textContent = entrada.value;
      hoja.scrollTop = hoja.scrollHeight;   // como un editor: siempre se ve la última línea
    }

    // ── Popup ────────────────────────────────────────────────
    function filtrar() {
      const q = norm(entrada.value.slice(inicio + 1));
      resultados = plantillas.filter(p => norm(p.nombre).includes(q));
      sel = Math.min(sel, Math.max(0, resultados.length - 1));
    }

    function pintarPopup() {
      if (inicio < 0 || !resultados.length) { popup.hidden = true; return; }
      popup.innerHTML = resultados.map((p, i) => {
        const [color, letra] = PASTILLA[p.tipo] || ["#555577", "?"];
        return `<div class="dv-fila${i === sel ? " dv-sel" : ""}" role="option" data-i="${i}">` +
          `<span class="dv-pastilla" style="--c:${color}">${letra}</span>` +
          `<span class="dv-nombre">${esc(p.nombre)}</span>` +
          (p.carpeta ? `<span class="dv-carpeta">${esc(p.carpeta)}</span>` : "") + `</div>`;
      }).join("");
      popup.hidden = false;
      colocar();
    }

    // Junto al cursor, debajo de la línea; arriba si no cabe
    function colocar() {
      const c = linea.querySelector(".dv-cursor").getBoundingClientRect();
      const r = cuerpo.getBoundingClientRect();
      const pw = popup.offsetWidth, ph = popup.offsetHeight;
      let x = c.left - r.left - 12;
      x = Math.max(4, Math.min(x, r.width - pw - 4));
      let y = c.bottom - r.top + 6;
      if (y + ph > r.height + 40 && c.top - r.top - ph - 6 > 0) y = c.top - r.top - ph - 6;
      popup.style.left = x + "px";
      popup.style.top = y + "px";
    }

    function cerrar() { inicio = -1; popup.hidden = true; }

    function pegar(i) {
      const p = resultados[i];
      if (!p) return;
      const antes = entrada.value.slice(0, inicio);
      cerrar();
      if (antes.trim()) {
        const prev = document.createElement("p");
        prev.textContent = antes;
        linea.before(prev);
      }
      const bloque = document.createElement("div");
      bloque.className = "dv-pegado";
      bloque.innerHTML = p.html;
      linea.before(bloque);
      entrada.value = "";
      pintarLinea();
      setTimeout(() => { hoja.scrollTop = hoja.scrollHeight; }, 30);
      requestAnimationFrame(() => bloque.classList.add("dv-pegado--visto"));
    }

    // ── Escritura ────────────────────────────────────────────
    let anterior = "";
    function alEscribir() {
      let v = entrada.value;
      if (v.includes("\n")) {              // Enter de algunos teclados de móvil
        entrada.value = v.replace(/\n/g, "");
        pintarLinea();
        anterior = entrada.value;
        intro();
        return;
      }
      // «/» recién escrito (también si llega junto con más texto: pegar, dictado, autocompletar)
      if (v.length > anterior.length && v.startsWith(anterior)) {
        const k = v.slice(anterior.length).lastIndexOf("/");
        if (k >= 0) { inicio = anterior.length + k; sel = 0; }
      } else if (inicio >= 0 && !v.startsWith(anterior.slice(0, inicio + 1))) {
        cerrar();
      }
      if (inicio >= 0 && v.length <= inicio) cerrar();
      anterior = v;
      pintarLinea();
      if (inicio >= 0) { filtrar(); pintarPopup(); }
    }

    function intro() {
      if (inicio >= 0 && resultados.length) { pegar(sel); anterior = ""; return; }
      cerrar();
      const p = document.createElement("p");
      p.textContent = entrada.value || " ";
      linea.before(p);
      entrada.value = anterior = "";
      pintarLinea();
    }

    // Borrar con la línea vacía: quita lo último pegado o vuelve a la línea anterior
    function borrarAtras() {
      const prev = linea.previousElementSibling;
      if (!prev || prev === doc.firstElementChild) return;
      if (prev.classList.contains("dv-pegado")) { prev.remove(); return; }
      entrada.value = anterior = prev.textContent.replace(/ /g, "");
      prev.remove();
      pintarLinea();
    }

    entrada.addEventListener("input", alEscribir);
    entrada.addEventListener("keydown", e => {
      if (!popup.hidden && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
        e.preventDefault();
        sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + resultados.length) % resultados.length;
        pintarPopup();
      } else if (e.key === "Enter" || (e.key === "Tab" && !popup.hidden)) {
        e.preventDefault();
        intro();
      } else if (e.key === "Escape") {
        cerrar();
      } else if (e.key === "Backspace" && entrada.value === "") {
        e.preventDefault();
        borrarAtras();
      }
    });

    popup.addEventListener("mousemove", e => {
      const f = e.target.closest(".dv-fila");
      if (f && +f.dataset.i !== sel) { sel = +f.dataset.i; pintarPopup(); }
    });
    popup.addEventListener("mousedown", e => {
      const f = e.target.closest(".dv-fila");
      if (!f) return;
      e.preventDefault();
      pegar(+f.dataset.i);
      anterior = "";
      entrada.focus({ preventScroll: true });
    });

    function enfocar() { entrada.focus({ preventScroll: true }); }
    cuerpo.addEventListener("click", enfocar);
    cuerpo.addEventListener("keydown", e => { if (e.target === cuerpo) enfocar(); });
    entrada.addEventListener("focus", () => raiz.classList.add("dv-activa"));
    entrada.addEventListener("blur", () => { raiz.classList.remove("dv-activa"); setTimeout(() => { if (document.activeElement !== entrada) cerrar(); }, 150); });

    // El usuario toma el control: se para la demo automática
    ["pointerdown", "keydown"].forEach(ev => raiz.addEventListener(ev, () => {
      tocada = true;
      raiz.classList.remove("dv-tu-turno");
      if (auto) { clearTimeout(auto); auto = null; }
    }, true));

    raiz.querySelector(".dv-reiniciar").addEventListener("click", e => {
      e.stopPropagation();
      cerrar();
      doc.innerHTML = docInicial;
      enlazar();
      entrada.value = anterior = "";
      pintarLinea();
      enfocar();
    });

    // ── Demo automática (una vez, al verse, si nadie la ha tocado) ──
    function escribirSolo(cadena, i) {
      if (tocada) return;
      if (i < cadena.length) {
        entrada.value += cadena[i];
        alEscribir();
        auto = setTimeout(() => escribirSolo(cadena, i + 1), 170);
      } else {
        auto = setTimeout(() => {
          if (tocada) return;
          intro();
          raiz.classList.add("dv-tu-turno");
          pista.dataset.ahora = raiz.dataset.ahora;
        }, 1100);
      }
    }
    if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const io = new IntersectionObserver(es => {
        if (es[0].isIntersecting) {
          io.disconnect();
          auto = setTimeout(() => escribirSolo(raiz.dataset.auto || "/", 0), 900);
        }
      }, { threshold: 0.6 });
      io.observe(raiz);
    }
    window.addEventListener("resize", () => { if (!popup.hidden) colocar(); });
  }

  document.querySelectorAll(".demo-vexo").forEach(iniciar);
})();

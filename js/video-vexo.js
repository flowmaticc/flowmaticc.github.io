/*
 * video-vexo.js — Controles de los vídeos ampliados (.video-lightbox): solo
 * play/pausa y pantalla completa, sin el menú del navegador (descargar…).
 */
(function () {
  function icono(d) { return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + d + '"/></svg>'; }
  var PLAY = icono("M7 4.5v15l12.5-7.5z"), PAUSA = icono("M6 5h4v14H6zM14 5h4v14h-4z");
  var AMPLIAR = icono("M4 4h7v2H6v5H4zM13 4h7v7h-2V6h-5zM4 13h2v5h5v2H4zM18 13h2v7h-7v-2h5z");

  document.querySelectorAll(".video-lightbox video").forEach(function (v) {
    var marco = document.createElement("div"), barra = document.createElement("div");
    marco.className = "video-marco";
    barra.className = "video-mandos";
    barra.innerHTML = '<i></i><button type="button" aria-label="Play / Pause"></button><button type="button" aria-label="Fullscreen">' + AMPLIAR + "</button>";
    v.parentNode.insertBefore(marco, v);
    marco.appendChild(v);
    marco.appendChild(barra);
    v.controls = false;
    var linea = barra.firstChild, play = barra.children[1], ampliar = barra.children[2];

    function alternar() { if (v.paused) v.play().catch(function () {}); else v.pause(); }
    function pintar() { play.innerHTML = v.paused ? PLAY : PAUSA; marco.classList.toggle("parado", v.paused); }
    function completa() {
      if (document.fullscreenElement) document.exitFullscreen();
      else if (marco.requestFullscreen) marco.requestFullscreen().catch(function () {});
      else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen(); // iPhone: la suya
    }
    v.addEventListener("click", alternar);
    play.addEventListener("click", alternar);
    ampliar.addEventListener("click", completa);
    v.addEventListener("play", pintar);
    v.addEventListener("pause", pintar);
    v.addEventListener("timeupdate", function () { linea.style.width = (v.duration ? 100 * v.currentTime / v.duration : 0) + "%"; });
    pintar();
  });
})();

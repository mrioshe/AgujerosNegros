/* ============================================================
   Fondo de estrellas con parpadeo suave y leve deriva.
   Dibuja sobre un canvas fijo a pantalla completa.
   ============================================================ */
(function () {
  "use strict";

  const canvas = document.getElementById("estrellas-fondo");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");

  let ancho = 0;
  let alto = 0;
  let estrellas = [];
  let dpr = Math.min(window.devicePixelRatio || 1, 2);

  const reducido = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;

  function redimensionar() {
    ancho = window.innerWidth;
    alto = window.innerHeight;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = ancho * dpr;
    canvas.height = alto * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    crearEstrellas();
  }

  function crearEstrellas() {
    const densidad = Math.round((ancho * alto) / 7000);
    estrellas = [];
    const paleta = ["#ffffff", "#bcd4ff", "#d8c4ff", "#aef0ff"];
    for (let i = 0; i < densidad; i++) {
      estrellas.push({
        x: Math.random() * ancho,
        y: Math.random() * alto,
        r: Math.random() * 1.3 + 0.2,
        base: Math.random() * 0.5 + 0.3,
        vel: Math.random() * 0.9 + 0.2,
        fase: Math.random() * Math.PI * 2,
        deriva: Math.random() * 0.02 + 0.005,
        color: paleta[(Math.random() * paleta.length) | 0],
      });
    }
  }

  function dibujar(t) {
    ctx.clearRect(0, 0, ancho, alto);
    for (const e of estrellas) {
      const brillo = reducido
        ? e.base
        : e.base + 0.5 * Math.sin(t * 0.001 * e.vel + e.fase);
      const a = Math.max(0, Math.min(1, brillo));
      ctx.globalAlpha = a;
      ctx.fillStyle = e.color;
      ctx.beginPath();
      ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2);
      ctx.fill();
      if (e.r > 1.1) {
        ctx.globalAlpha = a * 0.25;
        ctx.beginPath();
        ctx.arc(e.x, e.y, e.r * 2.6, 0, Math.PI * 2);
        ctx.fill();
      }
      // deriva vertical muy lenta
      if (!reducido) {
        e.y += e.deriva;
        if (e.y > alto) e.y = 0;
      }
    }
    ctx.globalAlpha = 1;
    requestAnimationFrame(dibujar);
  }

  window.addEventListener("resize", redimensionar);
  redimensionar();
  requestAnimationFrame(dibujar);
})();

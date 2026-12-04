/* ============================================================
   Comportamiento general de la página:
   - Fondo de la barra de navegación al hacer scroll.
   - Revelado suave de secciones al entrar en pantalla.
   - Pausa de animaciones cuando el lienzo no es visible
     (cada animación expone window.__anim<Nombre>).
   ============================================================ */
(function () {
  "use strict";

  // --- Barra de navegación sólida tras el hero ---
  const nav = document.querySelector(".nav");
  const marca = document.querySelector(".hero");
  if (nav && marca) {
    const obs = new IntersectionObserver(
      ([e]) => nav.classList.toggle("nav--solido", !e.isIntersecting),
      { rootMargin: "-60px 0px 0px 0px" }
    );
    obs.observe(marca);
  }

  // --- Revelado al hacer scroll ---
  const revelables = document.querySelectorAll(
    ".seccion__cabecera, .texto, .lienzo, .cierre__contenido"
  );
  revelables.forEach((el) => el.classList.add("aparece"));
  const obsRevelado = new IntersectionObserver(
    (entradas) => {
      entradas.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("visible");
          obsRevelado.unobserve(e.target);
        }
      });
    },
    { threshold: 0.12 }
  );
  revelables.forEach((el) => obsRevelado.observe(el));

  // --- Pausar animaciones fuera de pantalla (ahorro de batería) ---
  const mapa = [
    ["c-horizonte", "__animHorizonte"],
    ["c-formacion", "__animFormacion"],
    ["c-hawking", "__animHawking"],
  ];
  mapa.forEach(([idCanvas, clave]) => {
    const el = document.getElementById(idCanvas);
    if (!el) return;
    const obs = new IntersectionObserver(
      ([e]) => {
        const anim = window[clave];
        if (anim && typeof anim.visible === "function") {
          anim.visible(e.isIntersecting);
        }
      },
      { threshold: 0.05 }
    );
    obs.observe(el);
  });
})();

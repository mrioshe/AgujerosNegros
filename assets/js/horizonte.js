/* ============================================================
   SECCIÓN 1 — Lente gravitacional y captura de luz
   Porta la simulación original (HorizonteEventos.py):
   geodésica nula de un fotón en la métrica de Schwarzschild.
     Ecuación orbital:  d²u/dφ² + u = (3/2) u²   con u = r_s / r
   Unidades: radios en r_s. Horizonte en r = 1, esfera de
   fotones en r = 1.5.
   ============================================================ */
(function () {
  "use strict";

  const canvas = document.getElementById("c-horizonte");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;

  const R_FUENTE = 18.0;
  const B_CRITICO = (3.0 * Math.sqrt(3.0)) / 2.0; // 2.598...
  const LIM = 19.5;
  const escala = Math.min(W, H) / (2 * LIM);
  const cx = W / 2;
  const cy = H / 2;

  // Mundo (x,y en r_s) -> píxeles. El eje y apunta hacia arriba.
  const PX = (x) => cx + x * escala;
  const PY = (y) => cy - y * escala;

  // ---------- Integración de la trayectoria (RK4) ----------
  function derivada(estado) {
    const u = estado[0];
    const w = estado[1];
    return [w, -u + 1.5 * u * u];
  }

  function calcularTrayectoria(B) {
    const r0 = Math.sqrt(R_FUENTE * R_FUENTE + B * B);
    let phi = Math.atan2(B, -R_FUENTE);
    let u = 1.0 / r0;
    const radicando = 1.0 / (B * B) - u * u + u * u * u;
    let w = -Math.sqrt(Math.max(radicando, 0.0)); // fotón entrante
    const uSalida = 1.0 / R_FUENTE;

    const h = -0.01; // φ decrece
    const maxPasos = 6000;
    const xs = [];
    const ys = [];
    const rs = [];

    let capturado = false;
    let escapa = false;
    let perihelioPasado = false;

    for (let i = 0; i < maxPasos; i++) {
      const r = 1.0 / Math.max(u, 1e-12);
      xs.push(r * Math.cos(phi));
      ys.push(r * Math.sin(phi));
      rs.push(r);

      if (u >= 1.0) { capturado = true; break; }
      if (perihelioPasado && u <= uSalida) { escapa = true; break; }

      // RK4
      const s0 = [u, w];
      const k1 = derivada(s0);
      const k2 = derivada([u + (h / 2) * k1[0], w + (h / 2) * k1[1]]);
      const k3 = derivada([u + (h / 2) * k2[0], w + (h / 2) * k2[1]]);
      const k4 = derivada([u + h * k3[0], w + h * k3[1]]);
      const uNuevo = u + (h / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]);
      const wNuevo = w + (h / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]);
      // perihelio: w pasa de positivo (u creciendo) a negativo
      if (w > 0 && wNuevo <= 0) perihelioPasado = true;
      u = uNuevo;
      w = wNuevo;
      phi += h;
    }

    let radioMin = Infinity;
    for (const r of rs) if (r < radioMin) radioMin = r;

    return { x: xs, y: ys, r: rs, capturado, escapa, radioMin, B };
  }

  // ---------- Estado de la animación ----------
  const estado = {
    tray: null,
    indice: 0,
    pausado: false,
    velocidad: 1,
    B: 2.58,
    modo: "",
    color: "#75e5ff",
    acc: 0,
    enPantalla: true,
  };

  function cargar(B) {
    estado.B = B;
    estado.tray = calcularTrayectoria(B);
    estado.indice = 0;
    if (estado.tray.capturado) {
      estado.modo = "CAPTURA · el fotón cruza el horizonte de eventos";
      estado.color = "#ff8b65";
    } else if (estado.tray.escapa) {
      estado.modo = "ESCAPE · la luz se curva y vuelve a salir";
      estado.color = "#75e5ff";
    } else {
      estado.modo = "CASO CRÍTICO · queda cerca de la esfera de fotones";
      estado.color = "#ffd166";
    }
    actualizarLeyenda();
  }

  const elLeyenda = document.getElementById("hz-estado");
  function actualizarLeyenda() {
    if (!elLeyenda) return;
    elLeyenda.textContent =
      `b/r_s = ${estado.B.toFixed(2)}   ·   b_crít/r_s = ${B_CRITICO.toFixed(3)}   ·   ${estado.modo}`;
    elLeyenda.style.color = estado.color;
  }

  // ---------- Dibujo ----------
  function fondo() {
    ctx.fillStyle = "#050711";
    ctx.fillRect(0, 0, W, H);

    // rejilla tenue
    ctx.strokeStyle = "rgba(38,48,68,0.35)";
    ctx.lineWidth = 1;
    const paso = 5; // r_s
    ctx.beginPath();
    for (let g = -LIM; g <= LIM; g += paso) {
      ctx.moveTo(PX(g), PY(-LIM)); ctx.lineTo(PX(g), PY(LIM));
      ctx.moveTo(PX(-LIM), PY(g)); ctx.lineTo(PX(LIM), PY(g));
    }
    ctx.stroke();
  }

  function discoAcrecion() {
    // Anillo cálido difuso que orbita: ayuda didáctica (no afecta al fotón)
    const t = estado.acc;
    for (let i = 0; i < 2; i++) {
      const rad = (4.2 + i * 1.6) * escala;
      const grad = ctx.createRadialGradient(cx, cy, 1.0 * escala, cx, cy, rad);
      grad.addColorStop(0, "rgba(255,157,69,0)");
      grad.addColorStop(0.55, `rgba(255,140,60,${0.05 - i * 0.015})`);
      grad.addColorStop(0.8, `rgba(255,120,200,${0.04 - i * 0.012})`);
      grad.addColorStop(1, "rgba(255,157,69,0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, rad, 0, Math.PI * 2);
      ctx.fill();
    }
    // Partículas orbitando (disco de acreción)
    ctx.save();
    for (let i = 0; i < 46; i++) {
      const rr = 2.6 + ((i * 2.7) % 4.4);
      const ang = t * (1.2 / Math.sqrt(rr)) + i * 0.8;
      const x = PX(rr * Math.cos(ang));
      const y = PY(rr * Math.sin(ang) * 0.95);
      const brillo = 0.4 + 0.6 * Math.abs(Math.sin(ang + i));
      ctx.fillStyle = `rgba(255,${180 - (i % 40)},120,${0.5 * brillo})`;
      ctx.beginPath();
      ctx.arc(x, y, 1.6, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  function circuloMundo(r, estilo) {
    ctx.beginPath();
    ctx.arc(cx, cy, r * escala, 0, Math.PI * 2);
    Object.assign(ctx, estilo.ctx || {});
    if (estilo.fill) { ctx.fillStyle = estilo.fill; ctx.fill(); }
    if (estilo.stroke) {
      ctx.strokeStyle = estilo.stroke;
      ctx.lineWidth = estilo.lw || 1;
      if (estilo.dash) ctx.setLineDash(estilo.dash); else ctx.setLineDash([]);
      ctx.stroke();
      ctx.setLineDash([]);
    }
  }

  function etiqueta(x, y, texto, color, tam) {
    ctx.fillStyle = color;
    ctx.font = `${tam || 12}px "Sora", sans-serif`;
    ctx.textBaseline = "alphabetic";
    ctx.fillText(texto, PX(x), PY(y));
  }

  function dibujarRayo(fin, factorLuz) {
    const t = estado.tray;
    if (fin < 2) return;
    const capas = [
      { color: `rgba(255,107,33,${0.07 * factorLuz})`, w: 12 },
      { color: `rgba(255,177,59,${0.22 * factorLuz})`, w: 6 },
      { color: `rgba(255,244,194,${0.98 * factorLuz})`, w: 2 },
    ];
    for (const capa of capas) {
      ctx.beginPath();
      ctx.moveTo(PX(t.x[0]), PY(t.y[0]));
      for (let i = 1; i < fin; i++) ctx.lineTo(PX(t.x[i]), PY(t.y[i]));
      ctx.strokeStyle = capa.color;
      ctx.lineWidth = capa.w;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.stroke();
    }
  }

  function dibujar() {
    fondo();
    discoAcrecion();

    // Esfera de fotones (anillo de luz) r = 1.5
    circuloMundo(1.5, {
      stroke: "#5ddcff", lw: 1.6, dash: [6, 6],
    });
    // Horizonte de eventos r = 1
    circuloMundo(1.0, { fill: "#010207", stroke: "#ff9d45", lw: 2.4 });

    // Etiquetas
    etiqueta(1.9, 1.9, "esfera de fotones (1.5 r_s)", "#75e5ff", 12);
    etiqueta(1.25, -1.6, "horizonte (1 r_s)", "#ffbd78", 12);
    etiqueta(5.2, -6.0, "disco de acreción", "rgba(255,160,120,0.8)", 11);

    const t = estado.tray;
    if (t) {
      const i = Math.min(estado.indice, t.x.length - 1);
      const fin = i + 1;

      // Atenuación del haz al ser capturado (ayuda visual)
      let factorLuz = 1.0;
      if (t.capturado) {
        factorLuz = 0.05 + 0.95 * Math.max(0, Math.min(1, (t.r[i] - 1.0) / 0.55));
      }

      dibujarRayo(fin, factorLuz);

      // Emisor
      const ex = PX(-R_FUENTE);
      const ey = PY(estado.B);
      ctx.fillStyle = "#71e5ff";
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 1;
      ctx.fillRect(ex - 6, ey - 6, 12, 12);
      ctx.strokeRect(ex - 6, ey - 6, 12, 12);

      // Fotón (halo + núcleo)
      const px = PX(t.x[i]);
      const py = PY(t.y[i]);
      const g = ctx.createRadialGradient(px, py, 0, px, py, 16);
      g.addColorStop(0, `rgba(255,159,53,${0.55 * factorLuz})`);
      g.addColorStop(1, "rgba(255,159,53,0)");
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(px, py, 16, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = `rgba(255,255,255,${factorLuz})`;
      ctx.beginPath(); ctx.arc(px, py, 3.4, 0, Math.PI * 2); ctx.fill();
    }
  }

  // ---------- Bucle ----------
  let ultimo = 0;
  function bucle(ts) {
    const dt = Math.min((ts - ultimo) / 16.67, 3);
    ultimo = ts;
    estado.acc += dt * 0.02;

    if (!estado.pausado && estado.enPantalla && estado.tray) {
      const avance = Math.max(1, Math.round(estado.velocidad * 2));
      estado.indice = Math.min(estado.indice + avance, estado.tray.x.length - 1);
    }
    dibujar();
    requestAnimationFrame(bucle);
  }

  // ---------- Controles ----------
  const inpB = document.getElementById("hz-impacto");
  const outB = document.getElementById("hz-impacto-val");
  const inpV = document.getElementById("hz-velocidad");
  const outV = document.getElementById("hz-velocidad-val");
  const btnP = document.getElementById("hz-pausa");
  const btnR = document.getElementById("hz-reset");

  inpB.addEventListener("input", () => {
    const v = parseFloat(inpB.value);
    outB.textContent = v.toFixed(2);
    cargar(v);
  });
  inpV.addEventListener("input", () => {
    estado.velocidad = parseFloat(inpV.value);
    outV.textContent = estado.velocidad.toFixed(1) + "×";
  });
  btnP.addEventListener("click", () => {
    estado.pausado = !estado.pausado;
    btnP.textContent = estado.pausado ? "Reanudar" : "Pausar";
  });
  btnR.addEventListener("click", () => cargar(estado.B));

  window.__animHorizonte = {
    visible(v) { estado.enPantalla = v; },
  };

  cargar(2.58);
  requestAnimationFrame(bucle);
})();

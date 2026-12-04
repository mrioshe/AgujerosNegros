/* ============================================================
   SECCIÓN 2 — Formación de un agujero negro estelar
   Porta la animación pedagógica original (AgujeroNegro.py):
   cuatro etapas con cámara que hace zoom.
     1) Agotamiento del combustible nuclear
     2) Colapso gravitatorio y supernova
     3) Superación de las presiones cuánticas
     4) Formación del horizonte de eventos
   NO es una simulación física: tamaños y tiempos son didácticos.
   ============================================================ */
(function () {
  "use strict";

  const canvas = document.getElementById("c-formacion");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;
  const cx = W / 2;
  const cy = H / 2;

  const FRAMES_ETAPA = 150;
  const LIM_INICIAL = 12.0;
  const LIM_ETAPA3 = 3.2;
  const LIM_FINAL = 0.8;
  const R_SCHW = 0.12;
  const M_E = 1.4;
  const M_N = 2.5;

  const CAPAS = [
    { nombre: "hidrógeno", r: 6.5, color: "#7b2a1f" },
    { nombre: "helio", r: 4.6, color: "#b8442b" },
    { nombre: "carbono–oxígeno", r: 3.2, color: "#e08a3c" },
    { nombre: "silicio", r: 2.1, color: "#f7e08c" },
  ];
  const COLOR_FE = "#9fb3c8";
  const COLOR_REMANENTE = "#cfeaff";
  const COLOR_PRES_TERM = "#ff9d45";
  const COLOR_GRAV = "#5ddcff";
  const COLOR_ELECTRONES = "#b388ff";
  const COLOR_NEUTRONES = "#5eead4";

  const ETAPAS = [
    ["ETAPA 1 · Agotamiento del combustible nuclear",
     "El núcleo fusiona elementos hasta llegar al hierro, que ya no",
     "libera energía: la presión térmica se apaga."],
    ["ETAPA 2 · Colapso gravitatorio y supernova",
     "El núcleo se desploma; las capas externas rebotan y salen",
     "despedidas. Queda un remanente densísimo."],
    ["ETAPA 3 · Superación de presiones cuánticas",
     "El remanente supera los límites de degeneración de electrones",
     "y de neutrones: ninguna fuerza conocida frena el colapso."],
    ["ETAPA 4 · Formación del horizonte de eventos",
     "La materia se comprime por debajo del radio de Schwarzschild:",
     "ya ni la luz escapa. Nace el agujero negro."],
  ];
  const NOMBRES_CORTOS = ["1 Agotamiento", "2 Colapso", "3 Presión vencida", "4 Horizonte"];
  const COLORES_ETAPA = ["#ffb36b", "#ffd166", "#c4a8ff", "#ff9d7a"];

  // ---------- utilidades ----------
  const suave = (s) => { s = Math.max(0, Math.min(1, s)); return s * s * (3 - 2 * s); };
  const clip = (v, a, b) => Math.max(a, Math.min(b, v));
  const hexRgb = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  function mezclar(c1, c2, t) {
    const a = hexRgb(c1), b = hexRgb(c2);
    t = clip(t, 0, 1);
    return `rgb(${Math.round(a[0] + (b[0] - a[0]) * t)},${Math.round(a[1] + (b[1] - a[1]) * t)},${Math.round(a[2] + (b[2] - a[2]) * t)})`;
  }
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // partículas pseudoaleatorias (deterministas)
  const rnd = mulberry32(11);
  const N_CH = 90, N_EJ = 140;
  const ch_ang = [], ch_rad = [], ch_fase = [];
  for (let i = 0; i < N_CH; i++) {
    ch_ang.push(rnd() * 2 * Math.PI);
    ch_rad.push(1.8 + rnd() * 4.5);
    ch_fase.push(rnd() * 2 * Math.PI);
  }
  const ej_ang = [], ej_r0 = [], ej_v = [], ej_s = [], ej_col = [];
  const paleta = ["#ff9d45", "#ffd166", "#ff6b21", "#ffe9b0"];
  for (let i = 0; i < N_EJ; i++) {
    ej_ang.push(rnd() * 2 * Math.PI);
    ej_r0.push(0.5 + rnd() * 5.5);
    ej_v.push(0.6 + rnd() * 0.8);
    ej_s.push(2 + rnd() * 5);
    ej_col.push(paleta[(rnd() * paleta.length) | 0]);
  }

  // ---------- estado ----------
  const estado = { f: 0, pausado: false, velocidad: 1, enPantalla: true };

  // transformación mundo->píxel dependiente de lim
  let LIM = LIM_INICIAL;
  let escala = Math.min(W, H) / (2 * LIM);
  const PX = (x) => cx + x * escala;
  const PY = (y) => cy - y * escala;
  const PR = (r) => r * escala;

  // ---------- dibujo de flechas ----------
  function flechas(rNucleo, lp, lg, colorOut) {
    const base = rNucleo + 0.02 * LIM;
    const Lp = lp * LIM, Lg = lg * LIM;
    for (let k = 0; k < 8; k++) {
      const aOut = (k * 45) * Math.PI / 180;
      const aIn = aOut + (22.5 * Math.PI / 180);
      if (lp > 0.004) {
        flecha(base * Math.cos(aOut), base * Math.sin(aOut),
               (base + Lp) * Math.cos(aOut), (base + Lp) * Math.sin(aOut), colorOut, 2);
      }
      if (lg > 0.004) {
        const bx = (base + Lg) * Math.cos(aIn), by = (base + Lg) * Math.sin(aIn);
        flecha(bx, by, base * Math.cos(aIn), base * Math.sin(aIn), COLOR_GRAV, 2);
      }
    }
  }
  function flecha(x0, y0, x1, y1, color, lw) {
    const px0 = PX(x0), py0 = PY(y0), px1 = PX(x1), py1 = PY(y1);
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw;
    ctx.beginPath(); ctx.moveTo(px0, py0); ctx.lineTo(px1, py1); ctx.stroke();
    const ang = Math.atan2(py1 - py0, px1 - px0);
    const s = 7;
    ctx.beginPath();
    ctx.moveTo(px1, py1);
    ctx.lineTo(px1 - s * Math.cos(ang - 0.4), py1 - s * Math.sin(ang - 0.4));
    ctx.lineTo(px1 - s * Math.cos(ang + 0.4), py1 - s * Math.sin(ang + 0.4));
    ctx.closePath(); ctx.fill();
  }

  function circulo(r, { fill, stroke, lw, dash, alpha }) {
    ctx.save();
    if (alpha != null) ctx.globalAlpha = alpha;
    ctx.beginPath();
    ctx.arc(cx, cy, PR(r), 0, Math.PI * 2);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) {
      ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1;
      if (dash) ctx.setLineDash(dash);
      ctx.stroke();
    }
    ctx.restore();
  }

  // ---------- overlays de texto (coordenadas de píxel) ----------
  let overlay = { banner: "", bannerColor: "#ffd166", linea: "", tituloFinal: 0, zoom: "", horiz: null };

  function dibujarOverlays(fase) {
    // caja de estado arriba a la izquierda
    const et = ETAPAS[fase];
    ctx.textBaseline = "top";
    const bx = 14, by = 14, bw = 360;
    ctx.fillStyle = "rgba(11,18,32,0.9)";
    ctx.strokeStyle = "#35445c"; ctx.lineWidth = 1;
    roundRect(bx, by, bw, 70, 8); ctx.fill(); ctx.stroke();
    ctx.fillStyle = COLORES_ETAPA[fase];
    ctx.font = '600 13px "Sora", sans-serif';
    ctx.fillText(et[0], bx + 12, by + 10);
    ctx.fillStyle = "#b9c5d8";
    ctx.font = '11px "Inter", sans-serif';
    ctx.fillText(et[1], bx + 12, by + 30);
    ctx.fillText(et[2], bx + 12, by + 44);
    if (overlay.linea) { ctx.fillStyle = "#8cecff"; ctx.fillText(overlay.linea, bx + 12, by + 58); }

    // zoom arriba a la derecha
    ctx.fillStyle = "#8fa0b8";
    ctx.font = '11px "Inter", sans-serif';
    ctx.textAlign = "right";
    ctx.fillText(overlay.zoom, W - 14, 16);
    ctx.textAlign = "left";

    // banner centrado
    if (overlay.banner) {
      ctx.textAlign = "center";
      ctx.font = '600 14px "Sora", sans-serif';
      ctx.fillStyle = overlay.bannerColor;
      ctx.fillText(overlay.banner, cx, H - 96);
      ctx.textAlign = "left";
    }

    // título final
    if (overlay.tituloFinal > 0.02) {
      ctx.save();
      ctx.globalAlpha = overlay.tituloFinal;
      ctx.textAlign = "center";
      ctx.font = '800 30px "Sora", sans-serif';
      ctx.fillStyle = "#ffbd78";
      ctx.shadowColor = "rgba(255,120,60,0.8)"; ctx.shadowBlur = 25;
      ctx.fillText("AGUJERO NEGRO", cx, cy - H * 0.26);
      ctx.restore();
      ctx.textAlign = "left";
    }

    // indicadores de etapa
    const xs = [0.14, 0.38, 0.63, 0.88];
    ctx.textAlign = "center";
    ctx.font = '600 11px "Sora", sans-serif';
    for (let i = 0; i < 4; i++) {
      const activo = i === fase;
      const tx = xs[i] * W, ty = H - 40;
      const tw = ctx.measureText(NOMBRES_CORTOS[i]).width + 18;
      ctx.fillStyle = "rgba(11,18,32,0.85)";
      ctx.strokeStyle = activo ? "#ffd166" : "#263044";
      ctx.lineWidth = 1;
      roundRect(tx - tw / 2, ty - 8, tw, 22, 11); ctx.fill(); ctx.stroke();
      ctx.fillStyle = activo ? "#ffd166" : "#4b5a73";
      ctx.fillText(NOMBRES_CORTOS[i], tx, ty - 3);
    }
    ctx.textAlign = "left";
  }

  function roundRect(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function leyendaCapas(alpha) {
    if (alpha <= 0.01) return;
    ctx.save(); ctx.globalAlpha = alpha;
    ctx.font = '10px "Inter", sans-serif'; ctx.textAlign = "left";
    const items = [["hierro (núcleo)", COLOR_FE], ...CAPAS.slice().reverse().map(c => [c.nombre, c.color])];
    let y = H - 150;
    for (const [n, c] of items) {
      ctx.fillStyle = c;
      ctx.fillRect(W - 150, y, 9, 9);
      ctx.fillText(n, W - 136, y + 8);
      y += 15;
    }
    ctx.restore();
  }

  function leyendaFlechas(t1, t2) {
    ctx.font = '10px "Inter", sans-serif'; ctx.textAlign = "left";
    if (t1) { ctx.fillStyle = COLOR_PRES_TERM; ctx.fillText(t1, 16, H - 150); }
    if (t2) { ctx.fillStyle = COLOR_GRAV; ctx.fillText(t2, 16, H - 134); }
  }

  function medidorMasa(m, color, visible) {
    if (!visible) return;
    const x0 = 0.14 * W, x1 = 0.86 * W, ancho = x1 - x0, y = H - 118, h = 12;
    const xMasa = (mm) => x0 + ancho * clip((mm - 1.2) / (3.6 - 1.2), 0, 1);
    ctx.fillStyle = "#202a3a"; ctx.fillRect(x0, y, ancho, h);
    ctx.fillStyle = color; ctx.fillRect(x0, y, xMasa(m) - x0, h);
    ctx.strokeStyle = "#35445c"; ctx.lineWidth = 1; ctx.strokeRect(x0, y, ancho, h);
    // marcas
    ctx.strokeStyle = COLOR_ELECTRONES; ctx.lineWidth = 2;
    line(xMasa(M_E), y - 5, xMasa(M_E), y + h + 5);
    ctx.strokeStyle = COLOR_NEUTRONES;
    line(xMasa(M_N), y - 5, xMasa(M_N), y + h + 5);
    ctx.textAlign = "center"; ctx.font = '9px "Inter", sans-serif';
    ctx.fillStyle = COLOR_ELECTRONES; ctx.fillText("e⁻ ≈1,4 M☉", xMasa(M_E), y + h + 16);
    ctx.fillStyle = COLOR_NEUTRONES; ctx.fillText("n ≈2,5 M☉", xMasa(M_N), y + h + 16);
    ctx.fillStyle = "#aab6cc"; ctx.textAlign = "left";
    ctx.fillText("masa del remanente →", x0, y - 8);
  }
  function line(x0, y0, x1, y1) { ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); }

  // ---------- dibujo principal ----------
  function dibujar(f) {
    const total = 4 * FRAMES_ETAPA;
    const local = ((f % total) + total) % total;
    const fase = Math.floor(local / FRAMES_ETAPA);
    const s = (local - fase * FRAMES_ETAPA) / FRAMES_ETAPA;

    // zoom de cámara
    if (fase < 2) LIM = LIM_INICIAL;
    else if (fase === 2) LIM = LIM_INICIAL + (LIM_ETAPA3 - LIM_INICIAL) * suave(s / 0.3);
    else LIM = LIM_ETAPA3 * Math.pow(LIM_FINAL / LIM_ETAPA3, suave(s / 0.5));
    escala = Math.min(W, H) / (2 * LIM);
    overlay.zoom = `zoom ×${(LIM_INICIAL / LIM).toFixed(1)}`;

    // fondo
    ctx.fillStyle = "#050711"; ctx.fillRect(0, 0, W, H);

    overlay.banner = ""; overlay.linea = ""; overlay.tituloFinal = 0;
    overlay.bannerColor = "#ffd166";
    let leyCapasAlpha = 0, leyF1 = "", leyF2 = "";
    let coreR = 0.5, coreColor = COLOR_FE, haloAlfa = 0.25;
    let gaugeVisible = false, gaugeM = 1.2, gaugeColor = COLOR_ELECTRONES;

    // ===== ETAPA 1 =====
    if (fase === 0) {
      coreR = 0.5 + 1.0 * suave(s);
      // resplandor
      resplandor(7.4, 0.08 + 0.025 * Math.sin(2 * Math.PI * f / 50));
      for (const c of CAPAS) circulo(c.r, { fill: c.color, stroke: "#ffffff", lw: 0.8 });
      // chispas
      chispas(0.9, f);
      leyCapasAlpha = 1;
      leyF1 = "→ presión térmica (hacia afuera)";
      leyF2 = "→ gravedad (hacia adentro)";
      const presion = 1.0 - 0.92 * suave((s - 0.6) / 0.35);
      flechas(coreR, 0.075 * presion, 0.075, COLOR_PRES_TERM);
      if (s < 0.6) overlay.banner = "Fusión en capas: la presión térmica equilibra la gravedad";
      else { overlay.banner = "El hierro ya no libera energía: la presión térmica se apaga"; overlay.bannerColor = "#ff9d7a"; }
      overlay.linea = `Presión térmica: ${Math.round(100 * presion)} % de la gravedad · núcleo de hierro creciendo`;

    // ===== ETAPA 2 =====
    } else if (fase === 1) {
      const q = s < 0.35 ? Math.pow(s / 0.35, 2) : 1.0;
      coreR = 1.5 - 1.05 * q;
      coreColor = mezclar(COLOR_FE, COLOR_REMANENTE, q);
      const rebote = s > 0.35;
      const q2 = clip((s - 0.35) / 0.5, 0, 1);
      const rChoque = 0.45 + 11.5 * q2;
      resplandor(7.4, 0.08 * (1 - clip((s - 0.35) / 0.2, 0, 1)));
      const radios = CAPAS.map(c => c.r);
      radios[3] = 2.1 - 0.5 * q;
      for (let i = 0; i < CAPAS.length; i++) {
        let r = radios[i], alfa = 1;
        if (rebote) { alfa = 1 - clip((rChoque - r) / 3, 0, 1); r = r + 0.5 * Math.max(0, rChoque - r); }
        circulo(r, { fill: CAPAS[i].color, stroke: "#ffffff", lw: 0.8, alpha: alfa });
      }
      chispas(0.9 * (1 - clip(s / 0.3, 0, 1)), f);
      leyCapasAlpha = 1 - clip(s / 0.25, 0, 1);
      leyF2 = "→ gravedad: el núcleo se desploma";
      const alfaIn = 1 - clip((s - 0.35) / 0.1, 0, 1);
      if (alfaIn > 0.01) flechas(coreR, 0, (0.075 + 0.06 * q), COLOR_PRES_TERM);
      if (rebote) {
        circulo(rChoque, { stroke: "#ffe9b0", lw: 3, alpha: 0.85 * (1 - q2 * q2) });
        const qf = clip((s - 0.33) / 0.27, 0, 1);
        if (s >= 0.33) circulo(0.5 + 3 * qf, { fill: "#ffffff", alpha: 0.85 * (1 - qf) });
        eyectado(s - 0.35, 0.9);
      }
      if (s < 0.35) { overlay.banner = "El núcleo se desploma hacia adentro"; overlay.bannerColor = "#5ddcff"; }
      else if (s < 0.6) { overlay.banner = "¡Rebote! La onda de choque barre las capas externas"; overlay.bannerColor = "#ffe9b0"; }
      else { overlay.banner = "Supernova: queda un remanente densísimo"; }
      overlay.linea = "Estado: " + (s < 0.35 ? "colapso" : (s < 0.6 ? "rebote y explosión" : "remanente compacto"));

    // ===== ETAPA 3 =====
    } else if (fase === 2) {
      const sl = clip((s - 0.08) / 0.84, 0, 1);
      const m = 1.2 + 2.2 * sl;
      coreR = 0.45 - 0.07 * clip((m - 1.2) / 1.3, 0, 1) - 0.18 * clip((m - M_N) / 0.9, 0, 1);
      coreColor = COLOR_REMANENTE; haloAlfa = 0.3;
      eyectado(0.65 + s * 1.2, 0.9 * (1 - clip(s / 0.35, 0, 1)));
      const colorPres = m < M_E ? COLOR_ELECTRONES : COLOR_NEUTRONES;
      const lp = m < M_N ? 0.12 : 0.12 * (1 - clip((m - M_N) / 0.4, 0, 1));
      const lg = 0.05 + 0.07 * (m - 1.2) / 2.4;
      flechas(coreR, lp, lg, colorPres);
      gaugeVisible = true; gaugeM = m;
      if (m < M_E) { gaugeColor = COLOR_ELECTRONES; overlay.banner = "La presión de los electrones sostiene el remanente"; overlay.bannerColor = COLOR_ELECTRONES; }
      else if (m < M_N) { gaugeColor = COLOR_NEUTRONES; overlay.banner = "¡Electrones vencidos! Ahora lo sostienen los neutrones"; overlay.bannerColor = COLOR_NEUTRONES; }
      else { gaugeColor = "#ff6b6b"; overlay.banner = "¡Neutrones vencidos! Nada detiene el colapso"; overlay.bannerColor = "#ff8b8b"; }
      overlay.linea = `Masa del remanente: ${m.toFixed(2)} M☉`;

    // ===== ETAPA 4 =====
    } else {
      const R0 = 0.2, R1 = 0.03;
      const R = R0 - (R0 - R1) * suave(s / 0.75);
      coreR = R;
      coreColor = mezclar(COLOR_REMANENTE, "#ffffff", 0.5);
      const esc = clip((R - R_SCHW) / 0.05, 0, 1);
      const h = clip((R_SCHW - R) / 0.03, 0, 1);
      const L = 0.45 * LIM;
      // radio de Schwarzschild de referencia
      circulo(R_SCHW, { stroke: "#5ddcff", lw: 1.3, dash: [4, 4], alpha: 0.9 * (1 - h) * suave(s / 0.1) });
      // horizonte + esfera de fotones + brillos
      if (h > 0.01) {
        for (const [f2, a2] of [[1.9, 0.05], [1.5, 0.08], [1.2, 0.11]])
          circulo(R_SCHW * f2, { fill: "#ff9d45", alpha: a2 * h });
        circulo(R_SCHW * 1.5, { stroke: "#5ddcff", lw: 1, dash: [5, 5], alpha: 0.8 * h });
        circulo(R_SCHW, { fill: "#010207", stroke: "#ff9d45", lw: 2.2, alpha: h });
      }
      // rayos de luz
      const frac = (f / 45) % 1.0;
      rayosLuz(R, esc, L, frac);
      // etiqueta
      ctx.textAlign = "center"; ctx.font = '11px "Sora", sans-serif';
      if (h < 0.5) { ctx.fillStyle = "#5ddcff"; ctx.fillText("radio de Schwarzschild", cx, PY(R_SCHW + 0.04 * LIM)); }
      else { ctx.fillStyle = "#ffbd78"; ctx.fillText("horizonte de eventos", cx, PY(1.55 * R_SCHW + 0.04 * LIM)); }
      ctx.textAlign = "left";
      haloAlfa = 0.3 * (1 - h);
      overlay.tituloFinal = suave((s - 0.78) / 0.15);
      if (esc > 0.9) { overlay.banner = "La luz todavía logra escapar de la superficie"; overlay.bannerColor = "#fff4c2"; }
      else if (h < 0.5) { overlay.banner = "Cerca del radio de Schwarzschild la luz casi no sale"; overlay.bannerColor = "#ffb36b"; }
      else { overlay.banner = "¡Ni la luz escapa! Se ha formado el horizonte de eventos"; overlay.bannerColor = "#ff9d7a"; }
      overlay.linea = R > R_SCHW
        ? `R / r_s = ${(R / R_SCHW).toFixed(2)}  (la luz aún sale)`
        : `R / r_s = ${(R / R_SCHW).toFixed(2)}  (luz atrapada)`;
    }

    // núcleo / remanente
    if (haloAlfa > 0.01) circulo(coreR * 2.2, { fill: coreColor, alpha: haloAlfa });
    circulo(coreR, { fill: coreColor, stroke: "#ffffff", lw: 0.8 });

    // overlays
    leyendaCapas(leyCapasAlpha);
    leyendaFlechas(leyF1, leyF2);
    medidorMasa(gaugeM, gaugeColor, gaugeVisible);
    dibujarOverlays(fase);
  }

  function resplandor(r, alpha) {
    const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, PR(r));
    grad.addColorStop(0, `rgba(255,107,33,${clip(alpha, 0, 1)})`);
    grad.addColorStop(1, "rgba(255,107,33,0)");
    ctx.fillStyle = grad;
    ctx.beginPath(); ctx.arc(cx, cy, PR(r), 0, Math.PI * 2); ctx.fill();
  }

  function chispas(alpha, f) {
    if (alpha <= 0.01) return;
    ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = "#fff1b8";
    for (let i = 0; i < N_CH; i++) {
      const b = Math.pow(0.5 + 0.5 * Math.sin(2 * Math.PI * f / 30 + ch_fase[i]), 3);
      const x = PX(ch_rad[i] * Math.cos(ch_ang[i]));
      const y = PY(ch_rad[i] * Math.sin(ch_ang[i]));
      ctx.beginPath(); ctx.arc(x, y, 1 + 2.4 * b, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
  }

  function eyectado(te, alpha) {
    if (alpha <= 0.01) return;
    ctx.save(); ctx.globalAlpha = alpha;
    for (let i = 0; i < N_EJ; i++) {
      const r = ej_r0[i] + ej_v[i] * te * 9;
      const x = PX(r * Math.cos(ej_ang[i])), y = PY(r * Math.sin(ej_ang[i]));
      ctx.fillStyle = ej_col[i];
      ctx.beginPath(); ctx.arc(x, y, ej_s[i] * 0.6, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
  }

  function rayosLuz(R, esc, L, frac) {
    const N = 12;
    for (let i = 0; i < N; i++) {
      const ang = (i * 30 + 7) * Math.PI / 180;
      const faseFot = (i * 0.37) % 1.0;
      const fr = (frac + faseFot) % 1.0;
      let pr, color;
      if (esc > 0.02) {
        const rIni = R, rFin = R + L * esc;
        color = mezclar("#ff6b3a", "#fff4c2", esc);
        ctx.strokeStyle = `rgba(255,180,120,${0.35 * esc})`;
        ctx.lineWidth = 1.4;
        line(PX(rIni * Math.cos(ang)), PY(rIni * Math.sin(ang)),
             PX(rFin * Math.cos(ang)), PY(rFin * Math.sin(ang)));
        pr = R + L * esc * fr;
      } else {
        pr = R + (0.95 * R_SCHW - R) * Math.sin(Math.PI * fr);
        color = "#ff9d45";
      }
      ctx.fillStyle = color;
      ctx.beginPath(); ctx.arc(PX(pr * Math.cos(ang)), PY(pr * Math.sin(ang)), 2.8, 0, Math.PI * 2); ctx.fill();
    }
  }

  // ---------- bucle ----------
  let ultimo = 0;
  function bucle(ts) {
    const dt = Math.min((ts - ultimo) / 16.67, 3);
    ultimo = ts;
    if (!estado.pausado && estado.enPantalla) estado.f += estado.velocidad * dt;
    dibujar(estado.f);
    requestAnimationFrame(bucle);
  }

  // ---------- controles ----------
  const inpV = document.getElementById("fm-velocidad");
  const outV = document.getElementById("fm-velocidad-val");
  const btnP = document.getElementById("fm-pausa");
  const btnS = document.getElementById("fm-siguiente");
  const btnR = document.getElementById("fm-reset");

  inpV.addEventListener("input", () => {
    estado.velocidad = parseFloat(inpV.value);
    outV.textContent = estado.velocidad.toFixed(1) + "×";
  });
  btnP.addEventListener("click", () => {
    estado.pausado = !estado.pausado;
    btnP.textContent = estado.pausado ? "Reanudar" : "Pausar";
  });
  btnS.addEventListener("click", () => {
    estado.f = (Math.floor(estado.f / FRAMES_ETAPA) + 1) * FRAMES_ETAPA;
  });
  btnR.addEventListener("click", () => { estado.f = 0; });

  window.__animFormacion = { visible(v) { estado.enPantalla = v; } };

  requestAnimationFrame(bucle);
})();

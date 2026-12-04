/* ============================================================
   SECCIÓN 3 — Radiación de Hawking
   Porta la animación pedagógica original (RadiacionHawking.py):
   tres etapas que se repiten, cada ciclo en un ángulo distinto.
     1) Fluctuación cuántica en el borde del horizonte
     2) Separación del par en el horizonte
     3) Escape de la partícula y pérdida de masa
   La pérdida de masa está enormemente exagerada (didáctica).
   ============================================================ */
(function () {
  "use strict";

  const canvas = document.getElementById("c-hawking");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  const cx = W / 2, cy = H / 2;

  const FRAMES_ETAPA = 140;
  const N_CICLOS = 6;
  const DM = 0.10;
  const ANGULOS = [35, 150, -60, -120, 215, 10].map(d => d * Math.PI / 180);

  const R_ONDA0 = 2.0, R_MAX = 8.4, LAMBDA0 = 0.6, K_ESTIRA = 0.18, AMP = 0.20;
  const LIM = 9.5;
  const escala = Math.min(W, H) / (2 * LIM);
  const PX = (x) => cx + x * escala;
  const PY = (y) => cy - y * escala;
  const PR = (r) => r * escala;

  const C_ALTA = "#71e5ff";   // cian: alta energía cerca del horizonte
  const C_BAJA = "#ff4d3a";   // rojo: baja energía, lejos
  const C_PAREJA = "#ff7ad9";
  const C_NEG = "#ffb347";

  const ETAPAS = [
    ["ETAPA 1 · Fluctuación cuántica en el borde",
     "El campo cuántico nunca está 'quieto': junto al horizonte",
     "surge un par de partículas correlacionadas."],
    ["ETAPA 2 · Separación en el horizonte",
     "La marea gravitacional extrema separa el par antes de que",
     "se aniquile: una parte cae y la otra se aleja."],
    ["ETAPA 3 · Escape y pérdida de masa",
     "La que escapa viaja lejos como radiación de Hawking; la que",
     "cayó aporta energía negativa y la masa M disminuye."],
  ];
  const NOMBRES_CORTOS = ["1 Fluctuación", "2 Separación", "3 Escape y pérdida"];
  const COL_ETAPA = ["#8cecff", "#ffd166", "#ff9d7a"];

  const suave = (s) => { s = Math.max(0, Math.min(1, s)); return s * s * (3 - 2 * s); };
  const clip = (v, a, b) => Math.max(a, Math.min(b, v));
  const hexRgb = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  function mezclar(c1, c2, t) {
    const a = hexRgb(c1), b = hexRgb(c2); t = clip(t, 0, 1);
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
  function punto(r, theta, desvio) {
    desvio = desvio || 0;
    return [r * Math.cos(theta) - desvio * Math.sin(theta),
            r * Math.sin(theta) + desvio * Math.cos(theta)];
  }

  // vacío cuántico
  const rnd = mulberry32(7);
  const N_VAC = 70;
  const vac_ang = [], vac_rad = [], vac_fase = [];
  for (let i = 0; i < N_VAC; i++) {
    vac_ang.push(rnd() * 2 * Math.PI);
    vac_rad.push(1.08 + rnd() * 0.62);
    vac_fase.push(rnd() * 2 * Math.PI);
  }

  const estado = { f: 0, pausado: false, velocidad: 1, enPantalla: true };

  // ---------- onda del fotón ----------
  function ondaFoton(theta, rFin) {
    if (rFin <= R_ONDA0 + 0.05) return { pts: [], cabeza: punto(R_ONDA0, theta) };
    const N = 220;
    const pts = [];
    for (let i = 0; i < N; i++) {
      const r = R_ONDA0 + (rFin - R_ONDA0) * (i / (N - 1));
      const fase = (2 * Math.PI / LAMBDA0) / K_ESTIRA * Math.log(1 + K_ESTIRA * (r - R_ONDA0));
      const env = clip((r - R_ONDA0) / 0.5, 0, 1);
      const desvio = AMP * env * Math.sin(fase);
      pts.push(punto(r, theta, desvio));
    }
    return { pts, cabeza: pts[pts.length - 1] };
  }

  function dibujarOnda(onda, alpha) {
    const pts = onda.pts;
    if (pts.length < 2) return;
    // resplandor
    ctx.save();
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.strokeStyle = `rgba(255,170,140,${0.16 * alpha})`;
    ctx.lineWidth = 9;
    ctx.beginPath(); ctx.moveTo(PX(pts[0][0]), PY(pts[0][1]));
    for (let i = 1; i < pts.length; i++) ctx.lineTo(PX(pts[i][0]), PY(pts[i][1]));
    ctx.stroke();
    // núcleo con color variable (cian -> rojo)
    ctx.lineWidth = 2;
    for (let i = 1; i < pts.length; i++) {
      const t = i / (pts.length - 1);
      ctx.strokeStyle = mezclarA(C_ALTA, C_BAJA, t, 0.95 * alpha);
      ctx.beginPath();
      ctx.moveTo(PX(pts[i - 1][0]), PY(pts[i - 1][1]));
      ctx.lineTo(PX(pts[i][0]), PY(pts[i][1]));
      ctx.stroke();
    }
    ctx.restore();
  }
  function mezclarA(c1, c2, t, a) {
    const x = hexRgb(c1), y = hexRgb(c2); t = clip(t, 0, 1);
    return `rgba(${Math.round(x[0] + (y[0] - x[0]) * t)},${Math.round(x[1] + (y[1] - x[1]) * t)},${Math.round(x[2] + (y[2] - x[2]) * t)},${a})`;
  }

  function particula(pos, alfa, tam, color) {
    if (alfa <= 0.01) return;
    const px = PX(pos[0]), py = PY(pos[1]);
    ctx.save();
    // halo (color puede ser hex o "rgb(...)"): el alfa lo aporta globalAlpha
    ctx.globalAlpha = 0.28 * alfa;
    const g = ctx.createRadialGradient(px, py, 0, px, py, 18 * tam);
    g.addColorStop(0, color);
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(px, py, 18 * tam, 0, Math.PI * 2); ctx.fill();
    // núcleo
    ctx.globalAlpha = 1;
    ctx.fillStyle = `rgba(255,255,255,${alfa})`;
    ctx.beginPath(); ctx.arc(px, py, 5 * Math.max(tam, 0.2), 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = 1.3; ctx.strokeStyle = color; ctx.stroke();
    ctx.restore();
  }

  function flecha(p0, p1, color, lw) {
    const px0 = PX(p0[0]), py0 = PY(p0[1]), px1 = PX(p1[0]), py1 = PY(p1[1]);
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw;
    ctx.beginPath(); ctx.moveTo(px0, py0); ctx.lineTo(px1, py1); ctx.stroke();
    const ang = Math.atan2(py1 - py0, px1 - px0), s = 8;
    ctx.beginPath(); ctx.moveTo(px1, py1);
    ctx.lineTo(px1 - s * Math.cos(ang - 0.4), py1 - s * Math.sin(ang - 0.4));
    ctx.lineTo(px1 - s * Math.cos(ang + 0.4), py1 - s * Math.sin(ang + 0.4));
    ctx.closePath(); ctx.fill();
  }

  function correlacion(pA, pB, alfa, f) {
    if (alfa <= 0.01) return;
    const n = 50;
    const d = [pB[0] - pA[0], pB[1] - pA[1]];
    const largo = Math.hypot(d[0], d[1]);
    if (largo < 1e-6) return;
    const normal = [-d[1] / largo, d[0] / largo];
    ctx.strokeStyle = `rgba(217,168,255,${alfa})`;
    ctx.lineWidth = 1.4; ctx.setLineDash([3, 3]);
    ctx.beginPath();
    for (let i = 0; i <= n; i++) {
      const t = i / n;
      const ond = 0.07 * Math.sin(2 * Math.PI * (t * Math.max(largo, 0.4) * 3 - f / 25)) * Math.sin(Math.PI * t);
      const x = pA[0] + t * d[0] + ond * normal[0];
      const y = pA[1] + t * d[1] + ond * normal[1];
      if (i === 0) ctx.moveTo(PX(x), PY(y)); else ctx.lineTo(PX(x), PY(y));
    }
    ctx.stroke(); ctx.setLineDash([]);
  }

  function texto(pos, txt, color, tam, align) {
    ctx.fillStyle = color; ctx.font = `600 ${tam || 12}px "Sora", sans-serif`;
    ctx.textAlign = align || "center";
    ctx.fillText(txt, PX(pos[0]), PY(pos[1]));
    ctx.textAlign = "left";
  }

  // ---------- overlays ----------
  function overlays(fase, M, c, linea) {
    ctx.textBaseline = "top";
    const bx = 14, by = 14, bw = 370;
    ctx.fillStyle = "rgba(11,18,32,0.9)";
    ctx.strokeStyle = "#35445c"; ctx.lineWidth = 1;
    roundRect(bx, by, bw, 72, 8); ctx.fill(); ctx.stroke();
    const et = ETAPAS[fase];
    ctx.fillStyle = COL_ETAPA[fase]; ctx.font = '600 13px "Sora", sans-serif';
    ctx.fillText(et[0], bx + 12, by + 10);
    ctx.fillStyle = "#b9c5d8"; ctx.font = '11px "Inter", sans-serif';
    ctx.fillText(et[1], bx + 12, by + 30);
    ctx.fillText(et[2], bx + 12, by + 44);
    ctx.fillStyle = "#8cecff";
    ctx.fillText(linea, bx + 12, by + 58);

    const xs = [0.18, 0.50, 0.83];
    ctx.textAlign = "center"; ctx.font = '600 11px "Sora", sans-serif';
    for (let i = 0; i < 3; i++) {
      const activo = i === fase, tx = xs[i] * W, ty = H - 40;
      const tw = ctx.measureText(NOMBRES_CORTOS[i]).width + 18;
      ctx.fillStyle = "rgba(11,18,32,0.85)";
      ctx.strokeStyle = activo ? "#ffd166" : "#263044"; ctx.lineWidth = 1;
      roundRect(tx - tw / 2, ty - 8, tw, 22, 11); ctx.fill(); ctx.stroke();
      ctx.fillStyle = activo ? "#ffd166" : "#4b5a73";
      ctx.fillText(NOMBRES_CORTOS[i], tx, ty - 3);
    }
    ctx.textAlign = "left";
  }
  function roundRect(x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }

  function circulo(r, { fill, stroke, lw, dash, alpha }) {
    ctx.save();
    if (alpha != null) ctx.globalAlpha = alpha;
    ctx.beginPath(); ctx.arc(cx, cy, PR(r), 0, Math.PI * 2);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1; if (dash) ctx.setLineDash(dash); ctx.stroke(); }
    ctx.restore();
  }

  // ---------- dibujo principal ----------
  function dibujar(f) {
    const total = 3 * FRAMES_ETAPA;
    const ciclo = Math.floor(f / total);
    const local = f - ciclo * total;
    const fase = Math.floor(local / FRAMES_ETAPA);
    const s = (local - fase * FRAMES_ETAPA) / FRAMES_ETAPA;

    const c = ciclo % N_CICLOS;
    const theta = ANGULOS[c % ANGULOS.length];
    const M0 = 1.0 - DM * c;
    const M1 = M0 - DM;
    const M = fase === 2 ? M0 + (M1 - M0) * suave((s - 0.1) / 0.6) : M0;

    // fondo + rejilla
    ctx.fillStyle = "#050711"; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = "rgba(38,48,68,0.3)"; ctx.lineWidth = 1;
    ctx.beginPath();
    for (let g = -LIM; g <= LIM; g += 2.5) {
      ctx.moveTo(PX(g), PY(-LIM)); ctx.lineTo(PX(g), PY(LIM));
      ctx.moveTo(PX(-LIM), PY(g)); ctx.lineTo(PX(LIM), PY(g));
    }
    ctx.stroke();

    // resplandor del horizonte
    for (const [factor, a] of [[1.9, 0.04], [1.5, 0.06], [1.2, 0.09]])
      circulo(factor * M, { fill: "#ff9d45", alpha: a });

    // zona de fluctuaciones
    circulo(1.7 * M, { stroke: "#6f8fff", lw: 1, dash: [3, 5], alpha: 0.6 });
    texto([0, 1.7 * M + 0.1], "zona de fluctuaciones cuánticas", "#8fa8ff", 10, "center");

    // vacío cuántico titilando
    const intensidad = fase === 0 ? 1.0 : 0.45;
    for (let i = 0; i < N_VAC; i++) {
      const b = Math.pow(0.5 + 0.5 * Math.sin(2 * Math.PI * f / 40 + vac_fase[i]), 3);
      const p = punto(vac_rad[i] * M, vac_ang[i]);
      ctx.fillStyle = `rgba(140,180,255,${0.55 * (0.4 + 0.6 * b)})`;
      ctx.beginPath(); ctx.arc(PX(p[0]), PY(p[1]), 1 + 2.2 * intensidad * b, 0, Math.PI * 2); ctx.fill();
    }

    // estelas de ciclos previos
    for (let k = 0; k < c; k++) {
      const onda = ondaFoton(ANGULOS[k % ANGULOS.length], R_MAX);
      dibujarOnda(onda, 0.22);
    }

    // horizonte
    circulo(M, { fill: "#010207", stroke: "#ff9d45", lw: 2.2 });
    texto([0, 0], "Horizonte", "#ffbd78", M > 0.6 ? 11 : 9, "center");

    const r0 = 1.3 * M0;
    let linea = `M = ${M.toFixed(2)} M₀   ·   par ${c + 1}/${N_CICLOS}`;

    // ===== ETAPA 1 =====
    if (fase === 0) {
      const g = suave(s / 0.4);
      const sep = 0.20 * suave((s - 0.4) / 0.6);
      const pA = punto(r0, theta, -sep);
      const pB = punto(r0, theta, +sep);
      particula(pA, g, g, C_PAREJA);
      particula(pB, g, g, C_ALTA);
      correlacion(pA, pB, 0.9 * suave((s - 0.4) / 0.6), f);
      if (s > 0.15) {
        ctx.save(); ctx.globalAlpha = Math.min(1, (s - 0.15) / 0.2);
        texto([pB[0], pB[1] + 0.4], "¡par correlacionado!", "#9deaff", 11, "center");
        ctx.restore();
      }

    // ===== ETAPA 2 =====
    } else if (fase === 1) {
      const t = suave(s);
      const rA = r0 + (0.45 * M0 - r0) * t;
      const rB = r0 + (R_ONDA0 - r0) * t;
      const pA = punto(rA, theta, -0.20 * (1 - t));
      const pB = punto(rB, theta, +0.20 * (1 - t));
      const adentro = rA < M0;
      const colA = adentro ? C_NEG : C_PAREJA;
      particula(pA, 1, 1, colA);
      particula(pB, 1, 1, C_ALTA);
      correlacion(pA, pB, 0.9 * (1 - 0.65 * t), f);
      if (s > 0.05 && s < 0.92) {
        flecha(pA, punto(Math.max(rA - 0.7, 0.05), theta, 0), "#ff8b65", 2.4);
        flecha(pB, punto(rB + 0.45, theta, 0), "#75e5ff", 1.6);
      }
      texto([pA[0] + 0.3, pA[1] + 0.25], adentro ? "E < 0 (cae)" : "compañera: cae", colA, 11, "left");
      texto([pB[0], pB[1] + 0.4], "escapa", "#9deaff", 11, "center");

    // ===== ETAPA 3 =====
    } else {
      const pA = punto(0.45 * M0, theta, 0);
      const alfaA = 1 - suave((s - 0.05) / 0.45);
      particula(pA, alfaA, Math.max(alfaA, 0.2), C_NEG);
      if (alfaA > 0.05) texto([pA[0] + 0.3, pA[1] + 0.25], "E < 0", C_NEG, 11, "left");

      const rFin = R_ONDA0 + (R_MAX - R_ONDA0) * s;
      const onda = ondaFoton(theta, rFin);
      dibujarOnda(onda, 1.0);
      const colB = mezclar(C_ALTA, C_BAJA, s);
      particula(onda.cabeza, 1, 1, colB);
      correlacion(pA, onda.cabeza, 0.25 * (1 - clip(s / 0.3, 0, 1)), f);
      const etq = "Radiación de Hawking (E > 0)" + (s > 0.55 ? " · se estira λ" : "");
      texto([onda.cabeza[0], onda.cabeza[1] + 0.45], etq, mezclar("#9deaff", "#ff8b7a", s), 11, "center");

      // pulso cuando la energía negativa cae
      if (s < 0.35) {
        const q = s / 0.35;
        circulo(M + 1.0 * q, { stroke: C_NEG, lw: 2, alpha: 0.65 * (1 - q) });
      }
    }

    overlays(fase, M, c, linea);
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
  const inpV = document.getElementById("hw-velocidad");
  const outV = document.getElementById("hw-velocidad-val");
  const btnP = document.getElementById("hw-pausa");
  const btnS = document.getElementById("hw-siguiente");
  const btnR = document.getElementById("hw-reset");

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

  window.__animHawking = { visible(v) { estado.enPantalla = v; } };

  requestAnimationFrame(bucle);
})();

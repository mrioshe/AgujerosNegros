%matplotlib widget
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.widgets import Slider, Button
from matplotlib.animation import FuncAnimation
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgb

# ============================================================
# ANIMACION PEDAGOGICA: radiacion de Hawking
# Tres etapas que se repiten, cada vez con un angulo distinto:
#   1) Fluctuacion cuantica en el borde del horizonte
#   2) Separacion del par en el horizonte
#   3) Escape de la particula y perdida de masa del agujero negro
#
# NO es una simulacion fisica: las posiciones, los tiempos y, sobre
# todo, la perdida de masa (enormemente exagerada) son didacticos.
# Unidades: radios en r_s del agujero negro inicial.
# ============================================================

FRAMES_ETAPA = 140          # cuadros por etapa (a velocidad 1.0)
N_CICLOS = 6                # cuantos pares se muestran antes de reiniciar
DM = 0.10                   # perdida de masa por ciclo (exagerada a proposito)
ANGULOS = np.deg2rad([35, 150, -60, -120, 215, 10])

R_ONDA0 = 2.0               # radio donde el foton ya viaja "libre"
R_MAX = 8.4                 # radio final del foton en la animacion
LAMBDA0 = 0.6               # longitud de onda inicial (didactica)
K_ESTIRA = 0.18             # que tan rapido se estira la onda (corrimiento al rojo)
AMP_ONDA = 0.20

COLOR_FOTON_ALTA = "#71e5ff"    # cian: energia "alta" cerca del horizonte
COLOR_FOTON_BAJA = "#ff4d3a"    # rojo: baja energia, lejos del agujero
COLOR_PAREJA = "#ff7ad9"        # la companera que caera
COLOR_NEGATIVA = "#ffb347"      # la companera dentro del horizonte (E < 0)

ETAPAS = [
    ("ETAPA 1 · Fluctuación cuántica en el borde",
     "El campo cuántico nunca está 'quieto': junto al horizonte\n"
     "surge un par de partículas correlacionadas."),
    ("ETAPA 2 · Separación en el horizonte",
     "La marea gravitacional extrema separa el par antes de que\n"
     "se aniquile: una parte cae y la otra se aleja."),
    ("ETAPA 3 · Escape y pérdida de masa",
     "La que escapa viaja lejos como radiación de Hawking; la que\n"
     "cayó aporta energía negativa y la masa M disminuye."),
]
NOMBRES_CORTOS = ["1  Fluctuación", "2  Separación", "3  Escape y pérdida de masa"]


# -----------------------------
# Utilidades
# -----------------------------
def suave(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3.0 - 2.0 * s)


def mezclar(c1, c2, t):
    a, b = np.array(to_rgb(c1)), np.array(to_rgb(c2))
    return tuple(a + (b - a) * np.clip(t, 0.0, 1.0))


def punto(r, theta, desvio=0.0):
    """Punto a distancia r en direccion theta, con un desvio tangencial."""
    return (r * np.cos(theta) - desvio * np.sin(theta),
            r * np.sin(theta) + desvio * np.cos(theta))


def onda_foton(theta, r_fin):
    """Onda del foton escapando. La longitud de onda crece con r (corrimiento al rojo).

    Devuelve segmentos, colores (cian -> rojo) y el ultimo punto (la 'cabeza').
    """
    if r_fin <= R_ONDA0 + 0.05:
        return np.empty((0, 2, 2)), np.empty((0, 4)), punto(R_ONDA0, theta)
    r = np.linspace(R_ONDA0, r_fin, 500)
    fase = (2 * np.pi / LAMBDA0) / K_ESTIRA * np.log(1 + K_ESTIRA * (r - R_ONDA0))
    envolvente = np.clip((r - R_ONDA0) / 0.5, 0.0, 1.0)
    desvio = AMP_ONDA * envolvente * np.sin(fase)
    pts = np.column_stack(punto(r, theta, desvio))
    segmentos = np.stack([pts[:-1], pts[1:]], axis=1)
    t = (r[:-1] - R_ONDA0) / (R_MAX - R_ONDA0)
    colores = np.array([(*mezclar(COLOR_FOTON_ALTA, COLOR_FOTON_BAJA, ti), 1.0) for ti in t])
    return segmentos, colores, tuple(pts[-1])


# -----------------------------
# Preparacion de la figura
# -----------------------------
plt.style.use("dark_background")
fig, ax = plt.subplots(figsize=(9.2, 8.2))
fig.subplots_adjust(left=0.08, right=0.96, top=0.88, bottom=0.25)

LIMITE = 9.5
ax.set_xlim(-LIMITE, LIMITE)
ax.set_ylim(-LIMITE, LIMITE)
ax.set_aspect("equal", adjustable="box")
ax.set_facecolor("#050711")
ax.grid(color="#263044", alpha=0.25, linewidth=0.6)
ax.set_xlabel("x / r_s", color="#aab6cc")
ax.set_ylabel("y / r_s", color="#aab6cc")
ax.tick_params(colors="#aab6cc", labelsize=8)

fig.suptitle("RADIACIÓN DE HAWKING", color="white", fontsize=15,
             fontweight="bold", y=0.96)
ax.set_title("Ilustración pedagógica (la pérdida de masa está muy exagerada)",
             color="#b9c5d8", fontsize=9, pad=10)

# Resplandor alrededor del horizonte
brillos = []
for factor, alfa in ((1.9, 0.04), (1.5, 0.06), (1.2, 0.09)):
    c = Circle((0, 0), radius=factor, facecolor="#ff9d45", edgecolor="none",
               alpha=alfa, zorder=2)
    ax.add_patch(c)
    brillos.append((c, factor))

# Zona de fluctuaciones cuanticas
zona = Circle((0, 0), radius=1.7, facecolor="none", edgecolor="#6f8fff",
              linestyle=(0, (3, 5)), linewidth=1.0, alpha=0.6, zorder=3)
ax.add_patch(zona)

# Horizonte de eventos
horizonte = Circle((0, 0), radius=1.0, facecolor="#010207", edgecolor="#ff9d45",
                   linewidth=2.2, zorder=5)
ax.add_patch(horizonte)

# Onda expansiva cuando cae la companera
anillo = Circle((0, 0), radius=1.0, facecolor="none", edgecolor="#ffb347",
                linewidth=2.0, alpha=0.0, zorder=4)
ax.add_patch(anillo)

txt_horizonte = ax.text(0, 0, "Horizonte", color="#ffbd78", fontsize=8,
                        ha="center", va="center", zorder=6)
txt_zona = ax.text(0, 0, "zona de fluctuaciones cuánticas", color="#8fa8ff",
                   fontsize=7.5, ha="center", va="bottom", alpha=0.85, zorder=6)

# Puntos de "vacio cuantico" que titilan cerca del horizonte
rng = np.random.default_rng(7)
N_VAC = 70
ang_vac = rng.uniform(0, 2 * np.pi, N_VAC)
rad_vac = rng.uniform(1.08, 1.7, N_VAC)
fase_vac = rng.uniform(0, 2 * np.pi, N_VAC)
vacio = ax.scatter(*punto(rad_vac, ang_vac), s=8, c="#8cb4ff", alpha=0.55,
                   edgecolors="none", zorder=4)

# Ondas de fotones ya emitidos (ciclos anteriores)
estelas_previas = LineCollection([], linewidths=1.3, zorder=5)
ax.add_collection(estelas_previas)

# Onda del foton actual (tres trazos para el efecto luminoso)
onda_g1 = LineCollection([], linewidths=12, zorder=6)
onda_g2 = LineCollection([], linewidths=6, zorder=7)
onda_nucleo = LineCollection([], linewidths=2.0, zorder=8)
for lc in (onda_g1, onda_g2, onda_nucleo):
    ax.add_collection(lc)

# Linea de correlacion (entrelazamiento) entre las dos particulas
correlacion, = ax.plot([], [], color="#d9a8ff", linewidth=1.4,
                       linestyle=(0, (2, 2)), zorder=7, alpha=0.0)

# Particulas: halo + nucleo
halo_A, = ax.plot([], [], "o", ms=22, color=COLOR_PAREJA, alpha=0.0,
                  markeredgewidth=0, zorder=9)
nucleo_A, = ax.plot([], [], "o", ms=8, color="white", markeredgecolor=COLOR_PAREJA,
                    markeredgewidth=1.2, alpha=0.0, zorder=10)
halo_B, = ax.plot([], [], "o", ms=22, color=COLOR_FOTON_ALTA, alpha=0.0,
                  markeredgewidth=0, zorder=9)
nucleo_B, = ax.plot([], [], "o", ms=8, color="white", markeredgecolor=COLOR_FOTON_ALTA,
                    markeredgewidth=1.2, alpha=0.0, zorder=10)

# Flechas de marea gravitacional (etapa 2)
flecha_A = ax.annotate("", xy=(0, 0), xytext=(0, 0), zorder=11,
                       arrowprops=dict(arrowstyle="-|>", color="#ff8b65", lw=2.4))
flecha_B = ax.annotate("", xy=(0, 0), xytext=(0, 0), zorder=11,
                       arrowprops=dict(arrowstyle="-|>", color="#75e5ff", lw=1.6))
flecha_A.set_visible(False)
flecha_B.set_visible(False)

etiqueta_A = ax.text(0, 0, "", color=COLOR_NEGATIVA, fontsize=9,
                     fontweight="bold", ha="left", va="bottom", zorder=12)
etiqueta_B = ax.text(0, 0, "", color="#9deaff", fontsize=9,
                     fontweight="bold", ha="center", va="bottom", zorder=12)

# Cuadro de texto con la etapa actual
estado_texto = ax.text(
    0.02, 0.98, "", transform=ax.transAxes, ha="left", va="top",
    fontsize=8.5, family="monospace", color="#8cecff",
    bbox=dict(boxstyle="round,pad=0.45", facecolor="#0b1220",
              edgecolor="#35445c", alpha=0.90), zorder=20
)

# Indicador de las tres etapas (parte baja del grafico)
indicadores = []
for x_rel, nombre in zip((0.17, 0.50, 0.84), NOMBRES_CORTOS):
    t = ax.text(x_rel, 0.025, nombre, transform=ax.transAxes, ha="center",
                va="bottom", fontsize=8.5, color="#4b5a73", zorder=20,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="#0b1220",
                          edgecolor="#263044", alpha=0.85))
    indicadores.append(t)

# -----------------------------
# Controles interactivos
# -----------------------------
ax_vel = fig.add_axes([0.20, 0.155, 0.68, 0.028], facecolor="#202a3a")
ax_pausa = fig.add_axes([0.10, 0.045, 0.22, 0.05])
ax_sig = fig.add_axes([0.39, 0.045, 0.22, 0.05])
ax_reset = fig.add_axes([0.68, 0.045, 0.22, 0.05])

s_velocidad = Slider(ax_vel, "Velocidad de reproducción", 0.2, 3.0,
                     valinit=1.0, color="#38bdf8")
s_velocidad.label.set_color("#dbeafe")
s_velocidad.valtext.set_color("white")

btn_pausa = Button(ax_pausa, "Pausar", color="#263449", hovercolor="#3b526d")
btn_siguiente = Button(ax_sig, "Siguiente etapa", color="#263449", hovercolor="#3b526d")
btn_reiniciar = Button(ax_reset, "Reiniciar", color="#263449", hovercolor="#3b526d")

estado = {"f": 0.0, "pausado": False, "ciclo_dibujado": None}
animacion = None


def actualizar_estelas_previas(c):
    """Dibuja los fotones de ciclos anteriores como ondas tenues."""
    if estado["ciclo_dibujado"] == c:
        return
    estado["ciclo_dibujado"] = c
    segs, cols = [], []
    for k in range(c):
        s, col, _ = onda_foton(ANGULOS[k % len(ANGULOS)], R_MAX)
        col = col.copy()
        col[:, 3] = 0.22
        segs.append(s)
        cols.append(col)
    if segs:
        estelas_previas.set_segments(np.concatenate(segs))
        estelas_previas.set_color(np.concatenate(cols))
    else:
        estelas_previas.set_segments([])


def poner_onda(segmentos, colores):
    for lc, alfa in ((onda_g1, 0.07), (onda_g2, 0.20), (onda_nucleo, 0.95)):
        lc.set_segments(segmentos)
        if len(colores):
            c = colores.copy()
            c[:, 3] = alfa
            lc.set_color(c)


def poner_particula(halo, nucleo, pos, alfa, tam, color):
    halo.set_data([pos[0]], [pos[1]])
    nucleo.set_data([pos[0]], [pos[1]])
    halo.set_color(color)
    halo.set_alpha(0.28 * alfa)
    halo.set_markersize(22 * tam)
    nucleo.set_markeredgecolor(color)
    nucleo.set_alpha(alfa)
    nucleo.set_markersize(8 * max(tam, 0.01))


def linea_correlacion(pA, pB, alfa, f):
    n = 60
    t = np.linspace(0, 1, n)
    p0, p1 = np.array(pA), np.array(pB)
    d = p1 - p0
    largo = np.hypot(*d)
    if largo < 1e-6:
        correlacion.set_data([], [])
        correlacion.set_alpha(0.0)
        return
    normal = np.array([-d[1], d[0]]) / largo
    ondulacion = 0.07 * np.sin(2 * np.pi * (t * max(largo, 0.4) * 3 - f / 25.0)) * np.sin(np.pi * t)
    xy = p0[None, :] + t[:, None] * d[None, :] + ondulacion[:, None] * normal[None, :]
    correlacion.set_data(xy[:, 0], xy[:, 1])
    correlacion.set_alpha(alfa)


def dibujar(f):
    total = 3 * FRAMES_ETAPA
    ciclo = int(f // total)
    local = f - ciclo * total
    fase = int(local // FRAMES_ETAPA)
    s = (local - fase * FRAMES_ETAPA) / FRAMES_ETAPA

    c = ciclo % N_CICLOS
    theta = ANGULOS[c % len(ANGULOS)]
    M0 = 1.0 - DM * c
    M1 = M0 - DM
    M = M0 + (M1 - M0) * suave((s - 0.10) / 0.60) if fase == 2 else M0

    # --- Agujero negro (su tamano refleja la masa) ---
    horizonte.set_radius(M)
    zona.set_radius(1.7 * M)
    for circ, factor in brillos:
        circ.set_radius(factor * M)
    txt_horizonte.set_position((0, 0))
    txt_horizonte.set_fontsize(8 if M > 0.6 else 6.5)
    txt_zona.set_position((0, 1.7 * M + 0.1))

    # --- Vacio cuantico titilando (mas intenso en la etapa 1) ---
    intensidad = 1.0 if fase == 0 else 0.45
    brillo = (0.5 + 0.5 * np.sin(2 * np.pi * f / 40.0 + fase_vac)) ** 3
    vacio.set_offsets(np.column_stack(punto(rad_vac * M, ang_vac)))
    vacio.set_sizes(4 + 26 * intensidad * brillo)

    actualizar_estelas_previas(c)

    # --- Posiciones del par segun la etapa ---
    r0 = 1.3 * M0
    poner_onda(np.empty((0, 2, 2)), np.empty((0, 4)))
    anillo.set_alpha(0.0)
    flecha_A.set_visible(False)
    flecha_B.set_visible(False)
    etiqueta_A.set_text("")
    etiqueta_B.set_text("")
    colorB = COLOR_FOTON_ALTA

    if fase == 0:
        g = suave(s / 0.4)
        sep = 0.20 * suave((s - 0.4) / 0.6)
        pA = punto(r0, theta, -sep)
        pB = punto(r0, theta, +sep)
        poner_particula(halo_A, nucleo_A, pA, g, g, COLOR_PAREJA)
        poner_particula(halo_B, nucleo_B, pB, g, g, colorB)
        linea_correlacion(pA, pB, 0.9 * suave((s - 0.4) / 0.6), f)
        if s > 0.5:
            etiqueta_A.set_text("")
        etiqueta_B.set_position((pB[0], pB[1] + 0.35))
        if s > 0.15:
            etiqueta_B.set_text("¡par correlacionado!")
            etiqueta_B.set_alpha(min(1.0, (s - 0.15) / 0.2))

    elif fase == 1:
        t = suave(s)
        rA = r0 + (0.45 * M0 - r0) * t
        rB = r0 + (R_ONDA0 - r0) * t
        pA = punto(rA, theta, -0.20 * (1 - t))
        pB = punto(rB, theta, +0.20 * (1 - t))
        adentro = rA < M0
        colA = COLOR_NEGATIVA if adentro else COLOR_PAREJA
        poner_particula(halo_A, nucleo_A, pA, 1.0, 1.0, colA)
        poner_particula(halo_B, nucleo_B, pB, 1.0, 1.0, colorB)
        linea_correlacion(pA, pB, 0.9 * (1 - 0.65 * t), f)

        # Flechas de marea: jalon fuerte hacia adentro, debil hacia afuera
        if 0.05 < s < 0.92:
            iA = punto(max(rA - 0.7, 0.05), theta, 0)
            flecha_A.set_position(pA)
            flecha_A.xy = iA
            flecha_A.set_visible(True)
            oB = punto(rB + 0.45, theta, 0)
            flecha_B.set_position(pB)
            flecha_B.xy = oB
            flecha_B.set_visible(True)

        etiqueta_A.set_position((pA[0] + 0.25, pA[1] + 0.2))
        etiqueta_A.set_color(colA)
        etiqueta_A.set_text("E < 0  (cae)" if adentro else "compañera: cae")
        etiqueta_B.set_position((pB[0], pB[1] + 0.35))
        etiqueta_B.set_text("escapa")
        etiqueta_B.set_alpha(1.0)

    else:
        # La companera ya esta dentro: desaparece tras aportar energia negativa
        pA = punto(0.45 * M0, theta, 0)
        alfaA = 1.0 - suave((s - 0.05) / 0.45)
        poner_particula(halo_A, nucleo_A, pA, alfaA, max(alfaA, 0.01), COLOR_NEGATIVA)
        if alfaA > 0.05:
            etiqueta_A.set_position((pA[0] + 0.25, pA[1] + 0.2))
            etiqueta_A.set_color(COLOR_NEGATIVA)
            etiqueta_A.set_text("E < 0")
            etiqueta_A.set_alpha(alfaA)

        # Onda del foton que escapa
        r_fin = R_ONDA0 + (R_MAX - R_ONDA0) * s
        segmentos, colores, cabeza = onda_foton(theta, r_fin)
        poner_onda(segmentos, colores)
        colorB = mezclar(COLOR_FOTON_ALTA, COLOR_FOTON_BAJA, s)
        poner_particula(halo_B, nucleo_B, cabeza, 1.0, 1.0, colorB)
        linea_correlacion(pA, cabeza, 0.25 * (1 - np.clip(s / 0.3, 0, 1)), f)

        etiqueta_B.set_position((cabeza[0], cabeza[1] + 0.4))
        etiqueta_B.set_color(mezclar("#9deaff", "#ff8b7a", s))
        etiqueta_B.set_text("Radiación de Hawking  (E > 0)"
                            + ("\nla longitud de onda se estira" if s > 0.55 else ""))
        etiqueta_B.set_alpha(1.0)

        # Pulso cuando la energia negativa llega al agujero
        if s < 0.35:
            q = s / 0.35
            anillo.set_radius(M + 1.0 * q)
            anillo.set_alpha(0.65 * (1 - q))

    # --- Textos de estado ---
    titulo, descripcion = ETAPAS[fase]
    estado_texto.set_text(
        f"{titulo}\n{descripcion}\n"
        f"M = {M:4.2f} M₀   ·   par {c + 1}/{N_CICLOS}"
    )
    estado_texto.set_color(("#8cecff", "#ffd166", "#ff9d7a")[fase])
    for i, ind in enumerate(indicadores):
        activo = i == fase
        ind.set_color("#ffd166" if activo else "#4b5a73")
        ind.get_bbox_patch().set_edgecolor("#ffd166" if activo else "#263044")

    fig.canvas.draw_idle()


def actualizar(_frame):
    if not estado["pausado"]:
        estado["f"] += s_velocidad.val
        dibujar(estado["f"])
    return ()


def alternar_pausa(_event):
    estado["pausado"] = not estado["pausado"]
    btn_pausa.label.set_text("Reanudar" if estado["pausado"] else "Pausar")


def siguiente_etapa(_event):
    estado["f"] = (np.floor(estado["f"] / FRAMES_ETAPA) + 1) * FRAMES_ETAPA
    dibujar(estado["f"])


def reiniciar(_event=None):
    estado["f"] = 0.0
    estado["ciclo_dibujado"] = None
    dibujar(0.0)


btn_pausa.on_clicked(alternar_pausa)
btn_siguiente.on_clicked(siguiente_etapa)
btn_reiniciar.on_clicked(reiniciar)

dibujar(0.0)
animacion = FuncAnimation(
    fig, actualizar, interval=30, blit=False,
    repeat=False, cache_frame_data=False
)

plt.show()
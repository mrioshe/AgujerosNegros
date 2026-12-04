%matplotlib widget
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib.widgets import Slider, Button
from matplotlib.animation import FuncAnimation
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgb

# ============================================================
# ANIMACION PEDAGOGICA: formacion de un agujero negro estelar
# Cuatro etapas:
#   1) Agotamiento del combustible nuclear (el nucleo llega al hierro)
#   2) Colapso gravitatorio y supernova
#   3) Superacion de las presiones cuanticas (electrones y neutrones)
#   4) Formacion del horizonte de eventos
#
# NO es una simulacion fisica: tamanos, tiempos y escalas son didacticos.
# La "camara" hace zoom a medida que la estrella se vuelve mas compacta.
# ============================================================

FRAMES_ETAPA = 150          # cuadros por etapa (a velocidad 1.0)
LIM_INICIAL = 12.0          # semiancho de la vista al inicio
LIM_ETAPA3 = 3.2            # semiancho de la vista durante la etapa 3
LIM_FINAL = 0.8             # semiancho de la vista al final
R_SCHW = 0.12               # radio de Schwarzschild (en unidades de la vista final)
M_ELECTRONES = 1.4          # limite de degeneracion de electrones (didactico, M_sol)
M_NEUTRONES = 2.5           # limite de degeneracion de neutrones (didactico, M_sol)

# (nombre, radio, color) de las capas de la estrella, de afuera hacia adentro
CAPAS = [
    ("hidrógeno", 6.5, "#7b2a1f"),
    ("helio", 4.6, "#b8442b"),
    ("carbono–oxígeno", 3.2, "#e08a3c"),
    ("silicio", 2.1, "#f7e08c"),
]
COLOR_FE = "#9fb3c8"
COLOR_REMANENTE = "#cfeaff"
COLOR_PRESION_TERMICA = "#ff9d45"
COLOR_GRAVEDAD = "#5ddcff"
COLOR_ELECTRONES = "#b388ff"
COLOR_NEUTRONES = "#5eead4"

ETAPAS = [
    ("ETAPA 1 · Agotamiento del combustible nuclear",
     "El núcleo de la estrella fusiona elementos hasta llegar al\n"
     "hierro, que ya no libera energía: la presión térmica se apaga."),
    ("ETAPA 2 · Colapso gravitatorio y supernova",
     "El núcleo se desploma hacia adentro; las capas externas rebotan\n"
     "y salen despedidas. Queda un remanente densísimo."),
    ("ETAPA 3 · Superación de presiones cuánticas",
     "El remanente supera los límites de la degeneración de electrones\n"
     "y de neutrones: ninguna fuerza conocida frena el colapso."),
    ("ETAPA 4 · Formación del horizonte de eventos",
     "La materia se comprime por debajo del radio de Schwarzschild:\n"
     "ya ni la luz escapa. Nace el agujero negro."),
]
NOMBRES_CORTOS = ["1  Agotamiento", "2  Colapso y supernova",
                  "3  Presión cuántica vencida", "4  Horizonte"]
COLORES_ETAPA = ("#ffb36b", "#ffd166", "#c4a8ff", "#ff9d7a")


# -----------------------------
# Utilidades
# -----------------------------
def suave(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3.0 - 2.0 * s)


def mezclar(c1, c2, t):
    a, b = np.array(to_rgb(c1)), np.array(to_rgb(c2))
    return tuple(a + (b - a) * np.clip(t, 0.0, 1.0))


# -----------------------------
# Preparacion de la figura
# -----------------------------
plt.style.use("dark_background")
fig, ax = plt.subplots(figsize=(9.2, 8.2))
fig.subplots_adjust(left=0.08, right=0.96, top=0.88, bottom=0.25)

ax.set_xlim(-LIM_INICIAL, LIM_INICIAL)
ax.set_ylim(-LIM_INICIAL, LIM_INICIAL)
ax.set_autoscale_on(False)
ax.set_aspect("equal", adjustable="box")
ax.set_facecolor("#050711")
ax.set_xticks([])
ax.set_yticks([])
for borde in ax.spines.values():
    borde.set_color("#35445c")

fig.suptitle("FORMACIÓN DE UN AGUJERO NEGRO ESTELAR", color="white",
             fontsize=15, fontweight="bold", y=0.96)
ax.set_title("Ilustración pedagógica (no está a escala: la cámara hace zoom)",
             color="#b9c5d8", fontsize=9, pad=10)

# Resplandor general de la estrella
resplandor_estrella = Circle((0, 0), radius=7.4, facecolor="#ff6b21",
                             edgecolor="none", alpha=0.08, zorder=1)
ax.add_patch(resplandor_estrella)

# Capas de la estrella ("cebolla")
capas_patch = []
for i, (_, radio, color) in enumerate(CAPAS):
    c = Circle((0, 0), radius=radio, facecolor=color, edgecolor="#ffffff",
               linewidth=0.8, alpha=1.0, zorder=2 + i)
    ax.add_patch(c)
    capas_patch.append(c)

# Nucleo / remanente / materia
halo_nucleo = Circle((0, 0), radius=1.0, facecolor=COLOR_FE, edgecolor="none",
                     alpha=0.25, zorder=5)
ax.add_patch(halo_nucleo)
nucleo = Circle((0, 0), radius=0.5, facecolor=COLOR_FE, edgecolor="white",
                linewidth=0.8, zorder=6)
ax.add_patch(nucleo)

# Onda de choque y destello de la supernova
onda_choque = Circle((0, 0), radius=1.0, facecolor="none", edgecolor="#ffe9b0",
                     linewidth=3.0, alpha=0.0, zorder=7)
ax.add_patch(onda_choque)
destello = Circle((0, 0), radius=1.0, facecolor="white", edgecolor="none",
                  alpha=0.0, zorder=8)
ax.add_patch(destello)

# Chispas de fusion nuclear en las capas
rng = np.random.default_rng(11)
N_CHISPAS = 90
ang_ch = rng.uniform(0, 2 * np.pi, N_CHISPAS)
rad_ch = rng.uniform(1.8, 6.3, N_CHISPAS)
fase_ch = rng.uniform(0, 2 * np.pi, N_CHISPAS)
chispas = ax.scatter(rad_ch * np.cos(ang_ch), rad_ch * np.sin(ang_ch), s=8,
                     c="#fff1b8", alpha=0.0, edgecolors="none", zorder=9)

# Material expulsado en la supernova
N_EJ = 140
ang_ej = rng.uniform(0, 2 * np.pi, N_EJ)
r0_ej = rng.uniform(0.5, 6.0, N_EJ)
v_ej = rng.uniform(0.6, 1.4, N_EJ)
paleta = ["#ff9d45", "#ffd166", "#ff6b21", "#ffe9b0"]
col_ej = [paleta[i] for i in rng.integers(0, len(paleta), N_EJ)]
eyectado = ax.scatter(r0_ej * np.cos(ang_ej), r0_ej * np.sin(ang_ej),
                      s=rng.uniform(6, 22, N_EJ), c=col_ej, alpha=0.0,
                      edgecolors="none", zorder=7)

# Flechas: presion hacia afuera (naranja / violeta / verde) y gravedad hacia adentro
ANG_OUT = np.deg2rad(np.arange(8) * 45.0)
ANG_IN = ANG_OUT + np.deg2rad(22.5)
q_out = ax.quiver(np.zeros(8), np.zeros(8), np.ones(8), np.zeros(8),
                  angles="xy", scale_units="xy", scale=1, color=COLOR_PRESION_TERMICA,
                  width=0.006, headwidth=4, headlength=4.5, pivot="tail", zorder=12)
q_in = ax.quiver(np.zeros(8), np.zeros(8), -np.ones(8), np.zeros(8),
                 angles="xy", scale_units="xy", scale=1, color=COLOR_GRAVEDAD,
                 width=0.006, headwidth=4, headlength=4.5, pivot="tail", zorder=12)

# Elementos de la etapa 4: radio de Schwarzschild, horizonte y rayos de luz
brillos = []
for factor, alfa in ((1.9, 0.05), (1.5, 0.08), (1.2, 0.11)):
    c = Circle((0, 0), radius=R_SCHW * factor, facecolor="#ff9d45",
               edgecolor="none", alpha=0.0, zorder=3)
    ax.add_patch(c)
    brillos.append((c, factor, alfa))

ref_schw = Circle((0, 0), radius=R_SCHW, facecolor="none", edgecolor="#5ddcff",
                  linestyle=(0, (3, 3)), linewidth=1.3, alpha=0.0, zorder=10)
ax.add_patch(ref_schw)
esfera_fotones = Circle((0, 0), radius=R_SCHW * 1.5, facecolor="none",
                        edgecolor="#5ddcff", linestyle=(0, (4, 4)), linewidth=1.0,
                        alpha=0.0, zorder=10)
ax.add_patch(esfera_fotones)
horizonte = Circle((0, 0), radius=R_SCHW, facecolor="#010207", edgecolor="#ff9d45",
                   linewidth=2.2, alpha=0.0, zorder=11)
ax.add_patch(horizonte)

N_RAYOS = 12
ang_rayo = np.deg2rad(np.arange(N_RAYOS) * 30.0 + 7.0)
fase_fot = (np.arange(N_RAYOS) * 0.37) % 1.0
rayos = LineCollection([], linewidths=1.4, zorder=9)
ax.add_collection(rayos)
fotones = ax.scatter(np.zeros(N_RAYOS), np.zeros(N_RAYOS), s=34, c="#fff4c2",
                     alpha=0.0, edgecolors="none", zorder=12)

# Textos sobre el grafico
texto_horizonte = ax.text(0, 0, "", color="#5ddcff", fontsize=8, ha="center",
                          va="bottom", zorder=13)
titulo_final = ax.text(0.5, 0.76, "AGUJERO NEGRO", transform=ax.transAxes,
                       ha="center", va="center", fontsize=17, fontweight="bold",
                       color="#ffbd78", alpha=0.0, zorder=25)
banner = ax.text(0.5, 0.215, "", transform=ax.transAxes, ha="center", va="bottom",
                 fontsize=10, fontweight="bold", color="#ffd166", zorder=25)
texto_zoom = ax.text(0.98, 0.975, "", transform=ax.transAxes, ha="right", va="top",
                     fontsize=8, color="#8fa0b8", zorder=25)

# Leyenda de capas (esquina inferior derecha)
leyenda_capas = []
nombres_leyenda = [(n, c) for n, _, c in CAPAS] + [("hierro (núcleo)", COLOR_FE)]
for k, (nombre, color) in enumerate(reversed(nombres_leyenda)):
    t = ax.text(0.73, 0.075 + 0.024 * k, "■ " + nombre, transform=ax.transAxes,
                ha="left", va="bottom", fontsize=7.5, color=color, zorder=25)
    leyenda_capas.append(t)

# Leyenda de flechas (esquina inferior izquierda)
leyenda_flecha1 = ax.text(0.03, 0.11, "", transform=ax.transAxes, ha="left",
                          va="bottom", fontsize=7.5, color=COLOR_PRESION_TERMICA, zorder=25)
leyenda_flecha2 = ax.text(0.03, 0.08, "", transform=ax.transAxes, ha="left",
                          va="bottom", fontsize=7.5, color=COLOR_GRAVEDAD, zorder=25)

# Medidor de masa del remanente (etapa 3), en coordenadas del eje
MASA_MIN, MASA_MAX = 1.2, 3.6


def x_masa(m):
    return 0.12 + 0.76 * (m - MASA_MIN) / (MASA_MAX - MASA_MIN)


g_fondo = Rectangle((0.12, 0.115), 0.76, 0.028, transform=ax.transAxes,
                    facecolor="#202a3a", edgecolor="#35445c", zorder=20)
g_relleno = Rectangle((0.12, 0.115), 0.0, 0.028, transform=ax.transAxes,
                      facecolor=COLOR_ELECTRONES, edgecolor="none", zorder=21)
ax.add_patch(g_fondo)
ax.add_patch(g_relleno)
g_marca_e, = ax.plot([x_masa(M_ELECTRONES)] * 2, [0.105, 0.155], transform=ax.transAxes,
                     color=COLOR_ELECTRONES, linewidth=1.8, zorder=22)
g_marca_n, = ax.plot([x_masa(M_NEUTRONES)] * 2, [0.105, 0.155], transform=ax.transAxes,
                     color=COLOR_NEUTRONES, linewidth=1.8, zorder=22)
g_txt_e = ax.text(x_masa(M_ELECTRONES), 0.072, "límite de electrones\n(≈1,4 M☉)",
                  transform=ax.transAxes, ha="center", va="bottom", fontsize=7,
                  color=COLOR_ELECTRONES, zorder=25)
g_txt_n = ax.text(x_masa(M_NEUTRONES), 0.072, "límite de neutrones\n(≈2,5 M☉)",
                  transform=ax.transAxes, ha="center", va="bottom", fontsize=7,
                  color=COLOR_NEUTRONES, zorder=25)
g_txt_m = ax.text(0.12, 0.148, "masa del remanente →", transform=ax.transAxes,
                  ha="left", va="bottom", fontsize=7.5, color="#aab6cc", zorder=25)
elementos_gauge = [g_fondo, g_relleno, g_marca_e, g_marca_n, g_txt_e, g_txt_n, g_txt_m]

# Cuadro de texto con la etapa actual
estado_texto = ax.text(
    0.02, 0.98, "", transform=ax.transAxes, ha="left", va="top",
    fontsize=8.5, family="monospace", color="#8cecff",
    bbox=dict(boxstyle="round,pad=0.45", facecolor="#0b1220",
              edgecolor="#35445c", alpha=0.90), zorder=30
)

# Indicador de las cuatro etapas
indicadores = []
for x_rel, nombre in zip((0.12, 0.37, 0.64, 0.89), NOMBRES_CORTOS):
    t = ax.text(x_rel, 0.025, nombre, transform=ax.transAxes, ha="center",
                va="bottom", fontsize=8, color="#4b5a73", zorder=30,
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

estado = {"f": 0.0, "pausado": False}
animacion = None


def poner_flechas(r_nucleo, lp, lg, color_out, lim):
    """lp y lg son longitudes como fraccion del semiancho de la vista."""
    base = r_nucleo + 0.02 * lim
    Lp, Lg = lp * lim, lg * lim
    co, so = np.cos(ANG_OUT), np.sin(ANG_OUT)
    q_out.set_offsets(np.column_stack([base * co, base * so]))
    q_out.set_UVC(Lp * co, Lp * so)
    q_out.set_color(color_out)
    q_out.set_alpha(1.0 if lp > 0.004 else 0.0)
    ci, si = np.cos(ANG_IN), np.sin(ANG_IN)
    q_in.set_offsets(np.column_stack([(base + Lg) * ci, (base + Lg) * si]))
    q_in.set_UVC(-Lg * ci, -Lg * si)
    q_in.set_alpha(1.0 if lg > 0.004 else 0.0)


def dibujar(f):
    total = 4 * FRAMES_ETAPA
    local = f % total
    fase = int(local // FRAMES_ETAPA)
    s = (local - fase * FRAMES_ETAPA) / FRAMES_ETAPA

    # --- Zoom de la camara ---
    if fase < 2:
        lim = LIM_INICIAL
    elif fase == 2:
        lim = LIM_INICIAL + (LIM_ETAPA3 - LIM_INICIAL) * suave(s / 0.3)
    else:
        lim = LIM_ETAPA3 * (LIM_FINAL / LIM_ETAPA3) ** suave(s / 0.5)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    texto_zoom.set_text(f"zoom ×{LIM_INICIAL / lim:4.1f}")

    # --- Valores por defecto (se ocultan los elementos que cada etapa no usa) ---
    for c in capas_patch:
        c.set_alpha(0.0)
    resplandor_estrella.set_alpha(0.0)
    chispas.set_alpha(0.0)
    eyectado.set_alpha(0.0)
    onda_choque.set_alpha(0.0)
    destello.set_alpha(0.0)
    for el in elementos_gauge:
        el.set_visible(False)
    for t in leyenda_capas:
        t.set_alpha(0.0)
    leyenda_flecha1.set_text("")
    leyenda_flecha2.set_text("")
    q_out.set_alpha(0.0)
    q_in.set_alpha(0.0)
    banner.set_text("")
    titulo_final.set_alpha(0.0)
    texto_horizonte.set_text("")
    rayos.set_segments([])
    fotones.set_alpha(0.0)
    horizonte.set_alpha(0.0)
    ref_schw.set_alpha(0.0)
    esfera_fotones.set_alpha(0.0)
    for c, _, _ in brillos:
        c.set_alpha(0.0)

    radios_capas = [r for _, r, _ in CAPAS]
    core_r = 0.5
    core_color = COLOR_FE
    halo_alfa = 0.25
    banner_color = "#ffd166"
    linea_estado = ""

    # ============ ETAPA 1: agotamiento del combustible ============
    if fase == 0:
        core_r = 0.5 + 1.0 * suave(s)
        resplandor_estrella.set_alpha(0.08 + 0.025 * np.sin(2 * np.pi * f / 50.0))
        for c, r in zip(capas_patch, radios_capas):
            c.set_alpha(1.0)
            c.set_radius(r)
        brillo = (0.5 + 0.5 * np.sin(2 * np.pi * f / 30.0 + fase_ch)) ** 3
        chispas.set_alpha(0.9)
        chispas.set_sizes(4 + 26 * brillo)
        for t in leyenda_capas:
            t.set_alpha(1.0)
        leyenda_flecha1.set_text("→ presión térmica (hacia afuera)")
        leyenda_flecha2.set_text("→ gravedad (hacia adentro)")

        presion = 1.0 - 0.92 * suave((s - 0.6) / 0.35)
        poner_flechas(core_r, 0.075 * presion, 0.075, COLOR_PRESION_TERMICA, lim)

        if s < 0.6:
            banner.set_text("Fusión en capas: la presión térmica equilibra la gravedad")
        else:
            banner.set_text("El hierro ya no libera energía: la presión térmica se apaga")
            banner_color = "#ff9d7a"
        linea_estado = (f"Presión térmica: {100 * presion:3.0f} % de la gravedad\n"
                        f"Núcleo de hierro creciendo")

    # ============ ETAPA 2: colapso y supernova ============
    elif fase == 1:
        q = (s / 0.35) ** 2 if s < 0.35 else 1.0
        core_r = 1.5 - 1.05 * q
        core_color = mezclar(COLOR_FE, COLOR_REMANENTE, q)
        radios_capas = list(radios_capas)
        radios_capas[3] = 2.1 - 0.5 * q          # la capa de silicio cae un poco

        rebote = s > 0.35
        q2 = float(np.clip((s - 0.35) / 0.5, 0.0, 1.0))
        r_choque = 0.45 + 11.5 * q2
        resplandor_estrella.set_alpha(0.08 * (1 - np.clip((s - 0.35) / 0.2, 0, 1)))

        for c, r in zip(capas_patch, radios_capas):
            if rebote:
                alfa = 1.0 - np.clip((r_choque - r) / 3.0, 0, 1)
                c.set_radius(r + 0.5 * max(0.0, r_choque - r))
            else:
                alfa = 1.0
                c.set_radius(r)
            c.set_alpha(alfa)

        chispas.set_alpha(0.9 * (1 - np.clip(s / 0.3, 0, 1)))
        brillo = (0.5 + 0.5 * np.sin(2 * np.pi * f / 30.0 + fase_ch)) ** 3
        chispas.set_sizes(4 + 26 * brillo)
        for t in leyenda_capas:
            t.set_alpha(1.0 - np.clip(s / 0.25, 0, 1))
        leyenda_flecha2.set_text("→ gravedad: el núcleo se desploma")
        alfa_in = 1.0 - np.clip((s - 0.35) / 0.1, 0, 1)
        poner_flechas(core_r, 0.0, (0.075 + 0.06 * q) * (alfa_in > 0.01), COLOR_PRESION_TERMICA, lim)
        q_in.set_alpha(alfa_in if alfa_in > 0.01 else 0.0)

        if rebote:
            onda_choque.set_radius(r_choque)
            onda_choque.set_alpha(0.85 * (1 - q2 ** 2))
            qf = np.clip((s - 0.33) / 0.27, 0, 1)
            destello.set_radius(0.5 + 3.0 * qf)
            destello.set_alpha(0.85 * (1 - qf) * (s >= 0.33))
            te = s - 0.35
            r = r0_ej + v_ej * te * 9.0
            eyectado.set_offsets(np.column_stack([r * np.cos(ang_ej), r * np.sin(ang_ej)]))
            eyectado.set_alpha(0.9)

        if s < 0.35:
            banner.set_text("El núcleo se desploma hacia adentro")
            banner_color = "#5ddcff"
        elif s < 0.6:
            banner.set_text("¡Rebote! La onda de choque barre las capas externas")
            banner_color = "#ffe9b0"
        else:
            banner.set_text("Supernova: queda un remanente densísimo")
            banner_color = "#ffd166"
        estado_txt = "colapso" if s < 0.35 else ("rebote y explosión" if s < 0.6 else "remanente compacto")
        linea_estado = f"Estado: {estado_txt}"

    # ============ ETAPA 3: presiones cuanticas superadas ============
    elif fase == 2:
        sl = float(np.clip((s - 0.08) / 0.84, 0.0, 1.0))
        m = 1.2 + 2.2 * sl
        core_r = (0.45 - 0.07 * np.clip((m - 1.2) / 1.3, 0, 1)
                  - 0.18 * np.clip((m - M_NEUTRONES) / 0.9, 0, 1))
        core_color = COLOR_REMANENTE
        halo_alfa = 0.3

        # Restos de la supernova que se alejan y se desvanecen
        te = 0.65 + s * 1.2
        r = r0_ej + v_ej * te * 9.0
        eyectado.set_offsets(np.column_stack([r * np.cos(ang_ej), r * np.sin(ang_ej)]))
        eyectado.set_alpha(0.9 * (1 - np.clip(s / 0.35, 0, 1)))

        # Flechas: presion de degeneracion (afuera) vs gravedad (adentro)
        color_pres = COLOR_ELECTRONES if m < M_ELECTRONES else COLOR_NEUTRONES
        lp = 0.12 if m < M_NEUTRONES else 0.12 * (1 - np.clip((m - M_NEUTRONES) / 0.4, 0, 1))
        lg = 0.05 + 0.07 * (m - 1.2) / 2.4
        poner_flechas(core_r, lp, lg, color_pres, lim)

        # Medidor de masa
        for el in elementos_gauge:
            el.set_visible(True)
        g_relleno.set_width(x_masa(m) - 0.12)
        if m < M_ELECTRONES:
            g_relleno.set_facecolor(COLOR_ELECTRONES)
            banner.set_text("La presión de los electrones sostiene el remanente")
            banner_color = COLOR_ELECTRONES
        elif m < M_NEUTRONES:
            g_relleno.set_facecolor(COLOR_NEUTRONES)
            banner.set_text("¡Electrones vencidos! Ahora lo sostienen los neutrones")
            banner_color = COLOR_NEUTRONES
        else:
            g_relleno.set_facecolor("#ff6b6b")
            banner.set_text("¡Neutrones vencidos! Nada detiene el colapso")
            banner_color = "#ff8b8b"
        linea_estado = f"Masa del remanente: {m:4.2f} M☉"

    # ============ ETAPA 4: horizonte de eventos ============
    else:
        R0, R1 = 0.2, 0.03
        R = R0 - (R0 - R1) * suave(s / 0.75)
        core_r = R
        core_color = mezclar(COLOR_REMANENTE, "#ffffff", 0.5)
        halo_alfa = 0.3

        esc = float(np.clip((R - R_SCHW) / 0.05, 0.0, 1.0))
        h = float(np.clip((R_SCHW - R) / 0.03, 0.0, 1.0))     # aparicion del horizonte
        L = 0.45 * lim

        # Radio de Schwarzschild de referencia (antes de cruzarlo)
        ref_schw.set_alpha(0.9 * (1 - h) * suave(s / 0.1))
        horizonte.set_alpha(h)
        esfera_fotones.set_alpha(0.8 * h)
        for c, factor, alfa in brillos:
            c.set_alpha(alfa * h)

        # Rayos de luz y fotones
        frac = (f / 45.0 + fase_fot) % 1.0
        if esc > 0.02:
            r_ini = R
            r_fin = R + L * esc
            seg = np.empty((N_RAYOS, 2, 2))
            seg[:, 0, 0] = r_ini * np.cos(ang_rayo)
            seg[:, 0, 1] = r_ini * np.sin(ang_rayo)
            seg[:, 1, 0] = r_fin * np.cos(ang_rayo)
            seg[:, 1, 1] = r_fin * np.sin(ang_rayo)
            rayos.set_segments(seg)
            col = mezclar("#ff6b3a", "#fff4c2", esc)
            rayos.set_color((*col, 0.35 * esc))
            pr = R + L * esc * frac
            fotones.set_color(col)
            fotones.set_alpha(0.95 * esc)
        else:
            # Luz atrapada: sube un poco y vuelve a caer
            pr = R + (0.95 * R_SCHW - R) * np.sin(np.pi * frac)
            fotones.set_color("#ff9d45")
            fotones.set_alpha(0.9)
        fotones.set_offsets(np.column_stack([pr * np.cos(ang_rayo), pr * np.sin(ang_rayo)]))

        # Etiqueta del radio / horizonte
        if h < 0.5:
            texto_horizonte.set_text("radio de Schwarzschild")
            texto_horizonte.set_color("#5ddcff")
            texto_horizonte.set_position((0, R_SCHW + 0.03 * lim))
        else:
            texto_horizonte.set_text("horizonte de eventos")
            texto_horizonte.set_color("#ffbd78")
            texto_horizonte.set_position((0, 1.55 * R_SCHW + 0.03 * lim))

        halo_alfa = 0.3 * (1 - h)
        titulo_final.set_alpha(suave((s - 0.78) / 0.15))

        if esc > 0.9:
            banner.set_text("La luz todavía logra escapar de la superficie")
            banner_color = "#fff4c2"
        elif h < 0.5:
            banner.set_text("Cerca del radio de Schwarzschild la luz casi no sale")
            banner_color = "#ffb36b"
        else:
            banner.set_text("¡Ni la luz escapa! Se ha formado el horizonte de eventos")
            banner_color = "#ff9d7a"
        if R > R_SCHW:
            linea_estado = f"R / r_s = {R / R_SCHW:4.2f}   (R > r_s: la luz aún sale)"
        else:
            linea_estado = f"R / r_s = {R / R_SCHW:4.2f}   (R < r_s: luz atrapada)"

    # --- Nucleo / remanente / materia ---
    nucleo.set_radius(core_r)
    nucleo.set_facecolor(core_color)
    halo_nucleo.set_radius(core_r * 2.2)
    halo_nucleo.set_facecolor(core_color)
    halo_nucleo.set_alpha(halo_alfa)

    banner.set_color(banner_color)

    # --- Textos de estado ---
    titulo, descripcion = ETAPAS[fase]
    estado_texto.set_text(f"{titulo}\n{descripcion}\n{linea_estado}")
    estado_texto.set_color(COLORES_ETAPA[fase])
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
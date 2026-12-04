%matplotlib widget
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.widgets import Slider, Button
from matplotlib.animation import FuncAnimation
from scipy.integrate import solve_ivp

# ============================================================
# SIMULACION: trayectoria de un foton cerca de un agujero negro
# Modelo: geodesicas nulas en la metrica de Schwarzschild.
# Unidades: radios expresados en radios de Schwarzschild (r_s).
# ============================================================

R_FUENTE = 18.0                 # distancia radial aproximada de la fuente, en r_s
B_CRITICO = 3.0 * np.sqrt(3.0) / 2.0  # b_critico / r_s = 2.598...
B_INICIAL = 2.58                # ligeramente por debajo del umbral: captura


def calcular_trayectoria(parametro_impacto, radio_fuente=R_FUENTE):
    """Calcula la trayectoria de un foton entrante en coordenadas Schwarzschild.

    u = r_s/r y phi es el angulo polar.
    La ecuacion orbital para un foton es:
        d2u/dphi2 + u = (3/2) u^2

    El parametro de impacto se entrega como b/r_s.
    """
    B = float(parametro_impacto)
    r0 = np.sqrt(radio_fuente**2 + B**2)
    phi0 = np.arctan2(B, -radio_fuente)
    u0 = 1.0 / r0

    # Primera integral de la geodesica nula:
    # (du/dphi)^2 = 1/B^2 - u^2 + u^3
    radicando = 1.0 / B**2 - u0**2 + u0**3
    du_dphi_0 = -np.sqrt(max(radicando, 0.0))  # foton inicialmente entrante

    def ecuacion(phi, estado):
        u, du_dphi = estado
        return [du_dphi, -u + 1.5 * u**2]

    def alcanza_horizonte(phi, estado):
        return estado[0] - 1.0  # r = r_s  <=>  u = 1

    alcanza_horizonte.terminal = True
    alcanza_horizonte.direction = 1

    u_salida = 1.0 / radio_fuente

    def vuelve_a_salir(phi, estado):
        return estado[0] - u_salida

    vuelve_a_salir.terminal = True
    vuelve_a_salir.direction = -1

    solucion = solve_ivp(
        ecuacion,
        (phi0, phi0 - 55.0),
        [u0, du_dphi_0],
        events=(alcanza_horizonte, vuelve_a_salir),
        rtol=1e-8,
        atol=1e-10,
        max_step=0.03,
    )

    u = np.maximum(solucion.y[0], 1e-12)
    radio = 1.0 / u
    phi = solucion.t
    x = radio * np.cos(phi)
    y = radio * np.sin(phi)

    capturado = len(solucion.t_events[0]) > 0
    escapa = len(solucion.t_events[1]) > 0

    return {
        "x": x,
        "y": y,
        "r": radio,
        "capturado": capturado,
        "escapa": escapa,
        "radio_minimo": float(np.min(radio)),
        "B": B,
    }


# -----------------------------
# Preparacion de la figura
# -----------------------------
plt.style.use("dark_background")
fig, ax = plt.subplots(figsize=(9.2, 8.2))
fig.subplots_adjust(left=0.08, right=0.96, top=0.88, bottom=0.25)

LIMITE = 19.5
ax.set_xlim(-LIMITE, LIMITE)
ax.set_ylim(-LIMITE, LIMITE)
ax.set_aspect("equal", adjustable="box")
ax.set_facecolor("#050711")
ax.grid(color="#263044", alpha=0.28, linewidth=0.6)
ax.set_xlabel("x / r_s", color="#aab6cc")
ax.set_ylabel("y / r_s", color="#aab6cc")
ax.tick_params(colors="#aab6cc", labelsize=8)

fig.suptitle(
    "LENTE GRAVITACIONAL Y CAPTURA DE LUZ",
    color="white", fontsize=15, fontweight="bold", y=0.96
)
ax.set_title(
    "Geodesica de un foton alrededor de un agujero negro de Schwarzschild",
    color="#b9c5d8", fontsize=9, pad=10
)

# Esfera de fotones: r = 1.5 r_s (orbita circular inestable)
esfera_fotones = Circle(
    (0, 0), radius=1.5, facecolor="none", edgecolor="#5ddcff",
    linestyle=(0, (4, 4)), linewidth=1.4, alpha=0.85, zorder=3
)
ax.add_patch(esfera_fotones)

# Horizonte de eventos: r = 1 r_s
horizonte = Circle(
    (0, 0), radius=1.0, facecolor="#010207", edgecolor="#ff9d45",
    linewidth=2.0, alpha=1.0, zorder=5
)
ax.add_patch(horizonte)

ax.text(0.15, 1.58, "Esfera de fotones  (1.5 r_s)", color="#75e5ff", fontsize=8)
ax.text(1.08, -0.25, "Horizonte  (1 r_s)", color="#ffbd78", fontsize=8)

# Fuente emisora; se mueve verticalmente con el parametro de impacto.
emisor = ax.scatter(
    [-R_FUENTE], [B_INICIAL], s=75, marker="s", c="#71e5ff",
    edgecolors="white", linewidths=0.8, zorder=8, label="Emisor"
)

# Tres trazos superpuestos para crear el efecto luminoso.
rayo_resplandor_1, = ax.plot([], [], color="#ff6b21", linewidth=12,
                             alpha=0.07, solid_capstyle="round", zorder=6)
rayo_resplandor_2, = ax.plot([], [], color="#ffb13b", linewidth=6,
                             alpha=0.20, solid_capstyle="round", zorder=7)
rayo_nucleo, = ax.plot([], [], color="#fff4c2", linewidth=2.0,
                       alpha=0.98, solid_capstyle="round", zorder=8)

# Halo y punto central del foton.
foton_halo = ax.scatter([], [], s=430, c="#ff9f35", alpha=0.22,
                        edgecolors="none", zorder=9)
foton_centro = ax.scatter([], [], s=46, c="white", alpha=1.0,
                          edgecolors="#fff4c2", linewidths=0.6, zorder=10)

estado_texto = ax.text(
    0.02, 0.97, "", transform=ax.transAxes, ha="left", va="top",
    fontsize=9, family="monospace", color="#8cecff",
    bbox=dict(boxstyle="round,pad=0.45", facecolor="#0b1220",
              edgecolor="#35445c", alpha=0.88), zorder=20
)

# -----------------------------
# Controles interactivos
# -----------------------------
ax_b = fig.add_axes([0.20, 0.155, 0.68, 0.028], facecolor="#202a3a")
ax_vel = fig.add_axes([0.20, 0.095, 0.68, 0.028], facecolor="#202a3a")
ax_pause = fig.add_axes([0.27, 0.025, 0.18, 0.045])
ax_reset = fig.add_axes([0.55, 0.025, 0.18, 0.045])

s_impacto = Slider(
    ax_b, "Parametro de impacto  b/r_s", 1.2, 5.0,
    valinit=B_INICIAL, valstep=0.001, color="#f59e0b"
)
s_velocidad = Slider(
    ax_vel, "Velocidad de reproduccion", 0.2, 3.0,
    valinit=1.0, color="#38bdf8"
)
btn_pausa = Button(ax_pause, "Pausar", color="#263449", hovercolor="#3b526d")
btn_reiniciar = Button(ax_reset, "Reiniciar señal", color="#263449", hovercolor="#3b526d")

for slider in (s_impacto, s_velocidad):
    slider.label.set_color("#dbeafe")
    slider.valtext.set_color("white")

estado = {
    "trayectoria": None,
    "indice": 0,
    "pausado": False,
    "modo": "",
}
animacion = None


def borrar_rayo():
    for linea in (rayo_resplandor_1, rayo_resplandor_2, rayo_nucleo):
        linea.set_data([], [])
    foton_halo.set_offsets(np.empty((0, 2)))
    foton_centro.set_offsets(np.empty((0, 2)))


def cargar_trayectoria(B):
    trayectoria = calcular_trayectoria(B)
    estado["trayectoria"] = trayectoria
    estado["indice"] = 0

    x0, y0 = trayectoria["x"][0], trayectoria["y"][0]
    emisor.set_offsets([[-R_FUENTE, B]])
    borrar_rayo()
    foton_halo.set_offsets([[x0, y0]])
    foton_centro.set_offsets([[x0, y0]])

    if trayectoria["capturado"]:
        modo = "CAPTURA: el foton cruza el horizonte de eventos"
        color = "#ff8b65"
    elif trayectoria["escapa"]:
        modo = "ESCAPE: la luz se curva y vuelve a salir"
        color = "#75e5ff"
    else:
        modo = "CASO CRITICO: queda cerca de la esfera de fotones"
        color = "#ffd166"

    estado["modo"] = modo
    estado_texto.set_color(color)
    estado_texto.set_text(
        f"b/r_s = {B:4.2f}     b_crit/r_s = {B_CRITICO:4.3f}\n{modo}"
    )

    if animacion is not None and not estado["pausado"]:
        animacion.event_source.start()
    fig.canvas.draw_idle()


def actualizar(_frame):
    trayectoria = estado["trayectoria"]
    if trayectoria is None or estado["pausado"]:
        return (rayo_resplandor_1, rayo_resplandor_2, rayo_nucleo,
                foton_halo, foton_centro)

    x = trayectoria["x"]
    y = trayectoria["y"]
    radios = trayectoria["r"]
    i = estado["indice"]

    if i >= len(x):
        if animacion is not None:
            animacion.event_source.stop()
        return (rayo_resplandor_1, rayo_resplandor_2, rayo_nucleo,
                foton_halo, foton_centro)

    fin = i + 1
    for linea in (rayo_resplandor_1, rayo_resplandor_2, rayo_nucleo):
        linea.set_data(x[:fin], y[:fin])

    posicion = [[x[i], y[i]]]
    foton_halo.set_offsets(posicion)
    foton_centro.set_offsets(posicion)

    # Atenuacion visual del haz cuando es capturado.
    # Es una ayuda didactica, no una ley de intensidad calculada.
    factor_luz = 1.0
    if trayectoria["capturado"]:
        factor_luz = 0.05 + 0.95 * np.clip((radios[i] - 1.0) / 0.55, 0.0, 1.0)

    rayo_resplandor_1.set_alpha(0.07 * factor_luz)
    rayo_resplandor_2.set_alpha(0.20 * factor_luz)
    rayo_nucleo.set_alpha(0.98 * factor_luz)
    foton_halo.set_alpha(0.22 * factor_luz)
    foton_centro.set_alpha(factor_luz)

    estado["indice"] += 1

    if estado["indice"] >= len(x) and animacion is not None:
        animacion.event_source.stop()

    return (rayo_resplandor_1, rayo_resplandor_2, rayo_nucleo,
            foton_halo, foton_centro)


def inicializar_animacion():
    return (rayo_resplandor_1, rayo_resplandor_2, rayo_nucleo,
            foton_halo, foton_centro)


def alternar_pausa(_event):
    if animacion is None:
        return
    estado["pausado"] = not estado["pausado"]
    if estado["pausado"]:
        animacion.event_source.stop()
        btn_pausa.label.set_text("Reanudar")
    else:
        btn_pausa.label.set_text("Pausar")
        if estado["indice"] >= len(estado["trayectoria"]["x"]):
            estado["indice"] = 0
            borrar_rayo()
        animacion.event_source.start()


def reiniciar(_event=None):
    cargar_trayectoria(s_impacto.val)


def cambiar_parametro_impacto(valor):
    cargar_trayectoria(valor)


def cambiar_velocidad(valor):
    if animacion is not None:
        # Mayor valor = menor intervalo entre cuadros (reproduccion mas rapida).
        animacion.event_source.interval = max(5, int(30 / valor))


s_impacto.on_changed(cambiar_parametro_impacto)
s_velocidad.on_changed(cambiar_velocidad)
btn_pausa.on_clicked(alternar_pausa)
btn_reiniciar.on_clicked(reiniciar)

# Calculo de la trayectoria inicial y lanzamiento de la animacion.
cargar_trayectoria(B_INICIAL)
animacion = FuncAnimation(
    fig, actualizar, init_func=inicializar_animacion, interval=30, blit=False,
    repeat=False, cache_frame_data=False
)

plt.show()
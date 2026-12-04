import matplotlib.pyplot as plt
import numpy as np

# Parámetros hipotéticos (en unidades geométricas donde G = c = 1)
M = 1.0
r_s = 2.0 * M

# --- 1. Superficie 3D de embebimiento (r >= r_s) ---
r_3d = np.linspace(r_s, 5.0 * r_s, 120)
phi = np.linspace(0.0, 2.0 * np.pi, 120)
R, PHI = np.meshgrid(r_3d, phi)

X = R * np.cos(PHI)
Y = R * np.sin(PHI)
Z = 2.0 * np.sqrt(r_s * (R - r_s))

# Anillo del horizonte de eventos en r = r_s
x_h = r_s * np.cos(phi)
y_h = r_s * np.sin(phi)
z_h = np.zeros_like(phi)

# --- 2. Corte radial en 2D ---
r_2d = np.linspace(r_s, 5.0 * r_s, 300)
z_2d = 2.0 * np.sqrt(r_s * (r_2d - r_s))

fig = plt.figure(figsize=(12, 5))

# Panel 3D
ax3d = fig.add_subplot(1, 2, 1, projection="3d")
ax3d.plot_surface(X, Y, Z, cmap="viridis", alpha=0.85, edgecolor="none")
ax3d.plot(x_h, y_h, z_h, color="crimson", linewidth=2.5, label="Horizonte de eventos (r = r_s)")
ax3d.set_title("Embiente espacial 3D")
ax3d.set_xlabel("x")
ax3d.set_ylabel("y")
ax3d.set_zlabel("z(r)")
ax3d.legend(loc="upper right")

# Panel 2D
ax2d = fig.add_subplot(1, 2, 2)
ax2d.plot(r_2d, z_2d, color="navy", linewidth=2, label="Perfil z(r)")
ax2d.axvline(r_s, color="crimson", linestyle="--", linewidth=2, label="Horizonte de eventos (r = r_s)")
ax2d.axvspan(0.0, r_s, color="crimson", alpha=0.15, label="Interior (r < r_s)")
ax2d.set_xlim(0.0, 5.0 * r_s)
ax2d.set_title("Corte radial 2D")
ax2d.set_xlabel("Radio r")
ax2d.set_ylabel("z(r)")
ax2d.grid(True, alpha=0.3)
ax2d.legend()

plt.tight_layout()
plt.show()
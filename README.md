# Más allá del horizonte

**Agujeros negros entre la relatividad y el mundo cuántico**

Página web de divulgación científica de una sola vista que explica, de forma
visual e intuitiva, tres fenómenos fascinantes de los agujeros negros:

1. **El horizonte de eventos** — por qué ni la luz puede escapar (lente
   gravitacional y captura de fotones).
2. **La formación** — cómo una estrella masiva colapsa y se convierte en un
   agujero negro (cuatro etapas con zoom de cámara).
3. **La radiación de Hawking** — por qué un agujero negro podría llegar a
   evaporarse (fluctuaciones cuánticas junto al horizonte).

Está pensada para estudiantes de primer semestre y público general, sin
conocimientos previos de física.

## Ver la página

La página es 100 % HTML, CSS y JavaScript del lado del cliente. No necesita
ningún servidor ni dependencias de Python.

### Localmente

Basta con abrir `index.html` en un navegador moderno. Si tu navegador bloquea
algo por abrir el archivo directamente, puedes levantar un servidor estático
sencillo:

```bash
# Con Python instalado
python -m http.server 8000
# luego visita http://localhost:8000
```

### En GitHub Pages

1. Sube el contenido del repositorio a la rama que publiques (por ejemplo
   `main`).
2. En **Settings → Pages**, selecciona esa rama y la carpeta raíz (`/`).
3. La página quedará disponible en la URL pública que indique GitHub Pages.

Todos los recursos usan rutas relativas, por lo que funciona directamente bajo
una subruta como `https://usuario.github.io/AgujerosNegros/`.

## Estructura del proyecto

```
.
├── index.html              Página única con las tres secciones
├── assets/
│   ├── css/
│   │   └── styles.css      Identidad visual (tema espacial, responsive)
│   └── js/
│       ├── background.js   Fondo de estrellas animado
│       ├── horizonte.js    Animación 1: lente gravitacional
│       ├── formacion.js    Animación 2: formación estelar
│       ├── hawking.js      Animación 3: radiación de Hawking
│       └── main.js         Navegación y revelado al hacer scroll
└── Graficas/               Simulaciones originales en Python (.py / .ipynb)
```

## Sobre las animaciones

Las tres animaciones se reescribieron en **HTML Canvas + JavaScript** a partir
de las simulaciones originales desarrolladas en Python
(carpeta `Graficas/`), para que funcionen en el navegador sin ejecutar código
del lado del servidor:

- **Horizonte de eventos:** integra la geodésica nula de un fotón en la métrica
  de Schwarzschild. El deslizador del *parámetro de impacto* controla si la luz
  es capturada, orbita en la esfera de fotones o escapa curvándose.
- **Formación:** secuencia pedagógica de cuatro etapas con cámara que hace zoom
  a medida que la estrella se comprime.
- **Radiación de Hawking:** tres etapas que se repiten mostrando la aparición
  del par, su separación en el horizonte y el escape de la radiación con la
  consiguiente pérdida de masa.

Todas las representaciones son **didácticas**: los tamaños, tiempos y escalas se
exageran para facilitar la comprensión, no son reproducciones literales.

## Créditos

Simulaciones originales en Python y textos del proyecto de divulgación
«Más allá del horizonte». Adaptación web en Canvas/JavaScript.

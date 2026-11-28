# Rumbo

Prototipo de clase del curso Desarrollo de nuevos productos (Máster en Marketing Strategy and AI, UVG).

Rumbo convierte el trayecto al trabajo en horas de capacitación del plan de desarrollo de cada empleado. Cada lección aprobada se canjea por salir una hora antes o se guarda para un día libre en el mes. Todos los nombres y números de la app son datos de ejemplo.

## Abrir la app

| Dónde | Enlace | Qué funciona |
|---|---|---|
| GitHub Pages | https://sara-galvez.github.io/rumbo-prototipo/ | Todo el recorrido con contenido de respaldo por área. Sin IA en vivo. |
| Claude | https://claude.ai/artifact/8hHTpEHzLgrchNKDxUwDLW | IA en vivo (plan, lecciones y exámenes) y voz, con sesión de Claude abierta en el navegador. |
| Tu computadora | Descarga el repo y abre `index.html` con doble clic | Igual que GitHub Pages. No necesita instalar nada. |

La app está pensada para el celular. En una computadora se ve como una columna angosta.

## Qué hay en la app

- **Empleada:** el registro se hace una sola vez: 7 preguntas y Rumbo arma el plan del año. El perfil queda guardado en el celular y, desde la segunda visita, la app abre en el inicio: progreso del mes, los tres resultados clave del plan (10/70/20), las 12 competencias y los pendientes. Desde ahí sale la lección del día (audio si maneja, video narrado si va de pasajero), el examen con 2 vidas y el canje de la hora ganada. «Salir y empezar de cero» borra el perfil para repetir el registro en una demo.
- **Jefe directo:** aprueba o declina canjes con motivo, aprueba planes y valida retos aplicados. Al tocar a un reporte ve su plan de desarrollo ya lleno: objetivo, avance, competencia del mes, las 12 competencias, fortalezas y brechas.
- **RR. HH.:** tablero con filtros por grupo y área, horas por semana, aprobación por área, top 10, personas en riesgo, configuración del canje y descarga del CSV de 40 empleados.
- **Inscripción:** fuera de Claude, el botón final abre un [formulario de Google](https://docs.google.com/forms/d/e/1FAIpQLSdJx5g5tdnXqZ2NOGdQEkhcatkej7mVyADdtsaOhz5xX3fsDA/viewform). Las respuestas llegan a la cuenta de Google de quien creó el formulario.

## Versiones de interfaz

Las siete comparten la misma lógica y pasan las mismas pruebas; cambia cómo se muestran el progreso, las vidas y la recompensa. Se comparan en vivo en la [galería de versiones](https://sara-galvez.github.io/rumbo-prototipo/versiones/).

| Versión | Idea |
|---|---|
| A · Pulida | La identidad original con menos bordes. |
| B · Sendero (principal) | Camino de lecciones en zigzag, lo más cercano a Duolingo. |
| C · Madrugada | Oscura siempre, para el trayecto de las 5 a. m. |
| D · Camioneta | El plan como ruta de camioneta: paradas, rótulo y un boleto que vale por una hora. |
| E · Pasaporte | Cada lección aprobada es un sello en una visa. |
| F · Lotería | La tabla del mes, carta por carta, con frijoles y sombra dura. |
| G · Hora de vuelta | El tiempo ganado como un anillo de horas; editorial y nocturna. |

Las versiones D a G salen de una investigación de apps como Brilliant, Headway, Finch, Forest, Apple Fitness, Spotify en modo auto y referencias visuales guatemaltecas. `reports/versiones-comparadas.png` las muestra lado a lado en cinco pantallas. La versión principal está marcada en `<html data-ui="b">` de `index.html`.

## Demo

[La demo](https://sara-galvez.github.io/rumbo-prototipo/demo/) se reproduce sola, en el diseño principal o en cualquiera de los siete (desde la galería, «Ver demo»), y tiene tres partes cortas: empleada, jefe directo y RR. HH. Las grabaciones están en `demo/videos/` (WebM, 1920x1080). Para volver a grabarlas:

```bash
python3 -m http.server 8765
uv run --with playwright python tests/grabar_demo.py
```

[El video demo](https://sara-galvez.github.io/rumbo-prototipo/demo/video.html) junta las tres perspectivas en un solo recorrido con el diseño Sendero. La versión grabada está en `demo/videos/rumbo-demo.mp4` (1920x1080, 60 fps, 91.65 s, con música original compuesta por código). Para volver a grabarla:

```bash
python3 -m http.server 8765
uv run --with playwright --with imageio-ffmpeg python tests/grabar_video.py
uv run --with numpy --with scipy python tests/musica.py --dur 91.65 --out demo/musica/rumbo-tema.wav
```

Después se junta el audio con el video usando el ffmpeg de `imageio-ffmpeg`.

## Pruebas

Las pruebas e2e recorren la app como seis personas (tres niveles de empleada, operario de bodega, jefe y RR. HH.) en tres tamaños de celular. Además de revisar que cada flujo termine bien, anotan hallazgos de usabilidad (desbordes, botones pequeños, letra chica, toques por flujo) en `reports/hallazgos-<versión>.json`.

Necesitas [uv](https://docs.astral.sh/uv/) y Google Chrome:

```bash
uv run --with pytest --with playwright pytest tests -q
```

Para probar una versión en particular:

```bash
RUMBO_FILE=versiones/version-d.html uv run --with pytest --with playwright pytest tests -q
```

Para regenerar las capturas de las versiones:

```bash
uv run --with playwright --with pillow python tests/capturas.py
```

## Estructura

```
index.html            la app completa (HTML, CSS y JavaScript en un solo archivo)
versiones/            las siete versiones de interfaz y su galería
demo/                 demo que se reproduce sola y sus videos
tests/                pruebas e2e y script de capturas
reports/              hallazgos de las pruebas y hoja comparativa
docs/guion-demo.pdf   cómo correr el demo en clase con tres perfiles
```

## Limitaciones

- La IA en vivo, la voz de Claude y el guardado interno solo existen dentro de Claude. En GitHub Pages la app usa contenido de respaldo para Comercial, Mercadeo, Finanzas y Liderazgo.
- Las entrevistas que dieron origen a la idea fueron simuladas.
- Lo que cada persona recorre no se guarda: al recargar, la app vuelve al inicio.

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

- **Empleada:** examen inicial de 7 pantallas, plan del año armado a partir de las respuestas, lección del día en modo manejando (audio) o pasajero (video narrado), examen con 2 vidas y canje de la hora ganada.
- **Jefe directo:** aprueba o declina canjes con motivo, aprueba planes, valida retos aplicados y ve el avance de sus reportes directos.
- **RR. HH.:** tablero con filtros por grupo y área, horas por semana, aprobación por área, top 10, personas en riesgo, configuración del canje y descarga del CSV de 40 empleados.
- **Inscripción:** fuera de Claude, el botón final abre un [formulario de Google](https://docs.google.com/forms/d/e/1FAIpQLSdJx5g5tdnXqZ2NOGdQEkhcatkej7mVyADdtsaOhz5xX3fsDA/viewform). Las respuestas llegan a la cuenta de Google de quien creó el formulario.

## Versiones de interfaz

Las tres comparten la misma lógica y cambian solo la presentación.

- [Versión A · Pulida](https://sara-galvez.github.io/rumbo-prototipo/versiones/version-a.html): la identidad original con menos bordes.
- [Versión B · Sendero](https://sara-galvez.github.io/rumbo-prototipo/versiones/version-b.html): el camino de lecciones en zigzag, sin tarjetas.
- [Versión C · Madrugada](https://sara-galvez.github.io/rumbo-prototipo/versiones/version-c.html): oscura siempre, pensada para el trayecto de las 5 a. m.

`reports/versiones-comparadas.png` las muestra lado a lado. La versión principal es la B · Sendero; está marcada en la etiqueta `<html data-ui="b">` de `index.html`.

## Pruebas

Las pruebas e2e recorren la app como seis personas (tres niveles de empleada, operario de bodega, jefe y RR. HH.) en tres tamaños de celular. Además de revisar que cada flujo termine bien, anotan hallazgos de usabilidad (desbordes, botones pequeños, letra chica, toques por flujo) en `reports/hallazgos.json`.

Necesitas [uv](https://docs.astral.sh/uv/) y Google Chrome:

```bash
uv run --with pytest --with playwright pytest tests -q
```

Para regenerar las capturas de las versiones:

```bash
uv run --with playwright --with pillow python tests/capturas.py
```

## Estructura

```
index.html            la app completa (HTML, CSS y JavaScript en un solo archivo)
versiones/            las tres versiones de interfaz
tests/                pruebas e2e y script de capturas
reports/              hallazgos de las pruebas y hoja comparativa
docs/guion-demo.pdf   cómo correr el demo en clase con tres perfiles
```

## Limitaciones

- La IA en vivo, la voz de Claude y el guardado interno solo existen dentro de Claude. En GitHub Pages la app usa contenido de respaldo para Comercial, Mercadeo, Finanzas y Liderazgo.
- Las entrevistas que dieron origen a la idea fueron simuladas.
- Lo que cada persona recorre no se guarda: al recargar, la app vuelve al inicio.

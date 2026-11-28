"""Graba demo/video.html (empleada, jefe directo y RR. HH. en un solo video) a 60 fps exactos.

No usa el grabador de video de Playwright: instala un reloj virtual, lo avanza 1000/60 ms por
cuadro, fija el tiempo de cada animación CSS (de la página y del iframe) y toma una captura.
Cada cuadro corresponde a 16.67 ms del demo, sin cuadros repetidos ni saltos.

Primero sirve el repo:   python3 -m http.server 8765
Luego:                   uv run --with playwright --with imageio-ffmpeg python tests/grabar_video.py
Salida:                  demo/videos/rumbo-demo-mudo.mp4 (H.264, 1920x1080, 60 fps, sin audio)
"""
import base64
import datetime
import pathlib
import shutil
import subprocess
import tempfile

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "demo" / "videos" / "rumbo-demo-mudo.mp4"
URL = "http://localhost:8765/demo/video.html"
FPS = 60
TAIL = FPS  # un segundo quieto en la tarjeta final
MAX_FRAMES = FPS * 150

# Pausa cada animación CSS al verla por primera vez y la pone en el tiempo virtual transcurrido.
SYNC = """() => {
  const t = performance.now();
  const docs = [document, ...[...document.querySelectorAll('iframe')].map(f => f.contentDocument).filter(Boolean)];
  for (const d of docs) for (const a of d.getAnimations()) {
    if (a.__t0 === undefined) { a.__t0 = t; a.pause(); }
    a.currentTime = t - a.__t0;
  }
  return [window.__mark || '', window.__done === true, +getComputedStyle(document.getElementById('card')).opacity];
}"""


def main():
    frames_dir = pathlib.Path(tempfile.mkdtemp(prefix="rumbo-frames-"))
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome")
            ctx = b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1, color_scheme="light")
            start = datetime.datetime.now().replace(hour=6, minute=40, second=0, microsecond=0)
            ctx.clock.install(time=start)
            ctx.clock.pause_at(start + datetime.timedelta(seconds=1))
            pg = ctx.new_page()
            pg.goto(URL)
            # La carga y las fuentes no dependen de timers: se esperan en tiempo real con el reloj quieto.
            pg.wait_for_function("window.__ready && document.getElementById('app').contentWindow.__rumbo", timeout=60_000)
            pg.evaluate("window.__ready")
            cdp = ctx.new_cdp_session(pg)

            n, prev_ms, tail, opac, mark = 0, 0, None, [], ''
            while n < MAX_FRAMES:
                ms = round(n * 1000 / FPS)
                if ms > prev_ms:
                    pg.clock.run_for(ms - prev_ms)
                    prev_ms = ms
                m, done, op = pg.evaluate(SYNC)
                if m != mark:
                    print(f"{m}: cuadro {n} · {n / FPS:.2f} s", flush=True)
                    mark = m
                opac.append(op)
                shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 95, "optimizeForSpeed": True})
                (frames_dir / f"{n:06d}.jpg").write_bytes(base64.b64decode(shot["data"]))
                n += 1
                if n % 600 == 0:
                    print(f"{n} cuadros ({n / FPS:.0f} s)", flush=True)
                if done and tail is None:
                    tail = TAIL
                if tail is not None:
                    tail -= 1
                    if tail <= 0:
                        break
            b.close()
        assert tail is not None, "el demo no terminó (window.__done nunca fue true)"

        # Autoverificación con la opacidad de la tarjeta en cada cuadro: durante un fundido debe cambiar
        # en cada cuadro (nada congelado) y en pasos pequeños (nada de saltos).
        pairs = [(a, c) for a, c in zip(opac, opac[1:]) if 0.02 < a < 0.98 or 0.02 < c < 0.98]
        frozen = sum(1 for a, c in pairs if a == c)
        jump = max(abs(a - c) for a, c in pairs)
        print(f"cuadros: {n} · cuadros de fundido: {len(pairs)} · congelados: {frozen} · salto máximo: {jump:.3f}")
        assert len(pairs) >= 100 and frozen == 0 and jump < 0.15, "las transiciones no avanzan cuadro por cuadro"

        OUT.parent.mkdir(parents=True, exist_ok=True)
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames_dir / "%06d.jpg"),
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
                        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS),
                        "-movflags", "+faststart", "-an", str(OUT)], check=True)
        print(f"listo: {OUT} · {n / FPS:.3f} s")
    finally:
        shutil.rmtree(frames_dir, ignore_errors=True)


if __name__ == "__main__":
    main()

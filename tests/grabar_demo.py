"""Graba las tres demos (empleada, jefe directo, RR. HH.) en video WebM 1920x1080.

Primero sirve el repo:   python3 -m http.server 8765
Luego:                   uv run --with playwright python tests/grabar_demo.py
"""
import pathlib
import shutil

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "demo" / "videos"
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for d in ("empleada", "jefe", "rrhh"):
        ctx = b.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=str(OUT / "tmp"), record_video_size={"width": 1920, "height": 1080}, color_scheme="light")
        pg = ctx.new_page()
        pg.goto(f"http://localhost:8765/demo/?d={d}&rec=1")
        pg.wait_for_function("window.__done === true", timeout=120_000)
        pg.wait_for_timeout(600)
        video = pg.video
        ctx.close()
        shutil.move(video.path(), OUT / f"rumbo-{d}.webm")
        print("listo", d)
    b.close()
shutil.rmtree(OUT / "tmp", ignore_errors=True)

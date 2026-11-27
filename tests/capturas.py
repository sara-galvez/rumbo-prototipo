"""Toma capturas de las versiones de interfaz y arma una hoja comparativa.

Correr:  uv run --with playwright --with pillow python tests/capturas.py
"""
import pathlib

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "capturas"
OUT.mkdir(parents=True, exist_ok=True)
VERS = {"a": "A · Pulida", "b": "B · Sendero", "c": "C · Madrugada"}
PASOS = ["Portada", "Lección", "Examen", "Tablero RR. HH."]


def capturar(page, nombre):
    page.wait_for_timeout(500)
    page.screenshot(path=OUT / nombre)


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for v in VERS:
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme="light")
        pg = ctx.new_page()
        pg.goto((ROOT / "versiones" / f"version-{v}.html").as_uri() + "#test")
        capturar(pg, f"{v}-1.png")
        pg.click("#have"); capturar(pg, f"{v}-2.png")
        pg.click("[data-mode=pasajero]"); pg.click("#noon"); pg.wait_for_selector(".qq")
        c = pg.evaluate("window.__rumbo.S.exam.mc[0].c"); pg.click(f"[data-pick='{c}']"); pg.click("#check")
        capturar(pg, f"{v}-3.png")
        pg.click("#r-rh"); pg.click("#dash"); capturar(pg, f"{v}-4.png")
        ctx.close()
    b.close()

# hoja comparativa: filas = versiones, columnas = pantallas
W, H, PAD, HEAD = 390, 844, 24, 70
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 26)
small = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 20)
sheet = Image.new("RGB", (PAD + len(PASOS) * (W + PAD) + 180, HEAD + len(VERS) * (H + PAD) + PAD), "white")
d = ImageDraw.Draw(sheet)
for j, paso in enumerate(PASOS):
    d.text((180 + PAD + j * (W + PAD), 24), paso, fill="#2E2A6B", font=small)
for i, (v, nombre) in enumerate(VERS.items()):
    y = HEAD + i * (H + PAD)
    d.text((PAD, y + 10), nombre, fill="#2E2A6B", font=font)
    for j in range(len(PASOS)):
        im = Image.open(OUT / f"{v}-{j + 1}.png").resize((W, H))
        sheet.paste(im, (180 + PAD + j * (W + PAD), y))
sheet.save(ROOT / "reports" / "versiones-comparadas.png")
print("listo:", ROOT / "reports" / "versiones-comparadas.png")

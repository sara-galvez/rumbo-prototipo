"""Pruebas e2e de Rumbo con usuarios simulados.

Cada prueba recorre la app como lo haría una persona real en un celular y,
además de comprobar que el flujo termina bien, anota hallazgos de usabilidad
(toques, desbordes, botones pequeños, textos diminutos) en reports/hallazgos.json.

Correr:  uv run --with pytest --with playwright pytest tests -q
"""
import json
import pathlib

import pytest
from playwright.sync_api import Page, expect, sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
import os
URL = (ROOT / os.environ.get("RUMBO_FILE", "index.html")).as_uri() + "#test"
REPORT = ROOT / "reports" / ("hallazgos-" + pathlib.Path(os.environ.get("RUMBO_FILE", "index.html")).stem + ".json")
HALLAZGOS: list[dict] = []
PHONES = {"iPhone SE": (320, 568), "Android medio": (360, 780), "iPhone 14": (390, 844)}


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")  # usa el Google Chrome instalado
        yield b
        b.close()


@pytest.fixture
def page(browser):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="es-GT")
    pg = ctx.new_page()
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.taps = 0
    pg.goto(URL)
    yield pg
    assert not pg.errors, f"Errores de JavaScript: {pg.errors}"
    ctx.close()


def tap(pg: Page, selector: str):
    pg.locator(selector).first.click()
    pg.taps += 1


def nota(persona: str, tipo: str, detalle: str):
    HALLAZGOS.append({"persona": persona, "tipo": tipo, "detalle": detalle})


def auditar(pg: Page, persona: str, pantalla: str):
    """Revisa la pantalla visible: desborde, botones chicos, letra chica, scroll."""
    r = pg.evaluate(
        """() => {
      const W = innerWidth, out = {over: [], small: [], tiny: [], scroll: document.documentElement.scrollHeight - innerHeight};
      for (const e of document.querySelectorAll('main *')) {
        const b = e.getBoundingClientRect(); if (!b.width) continue;
        if (b.right > W + 1 && !e.closest('.filters') && !e.closest('.scene')) out.over.push(e.tagName + ' ' + e.textContent.trim().slice(0, 30));
        if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflow === 'visible' && e.children.length === 0) out.over.push('texto cortado: ' + e.textContent.trim().slice(0, 30));
        if (e.matches('button, a, input, select, textarea') && (b.height < 40 || b.width < 40) && !e.closest('label')) out.small.push(e.textContent.trim().slice(0, 30) || e.getAttribute('aria-label') || e.tagName);
        const fs = parseFloat(getComputedStyle(e).fontSize);
        if (e.children.length === 0 && e.textContent.trim() && fs < 13) out.tiny.push(fs + 'px: ' + e.textContent.trim().slice(0, 30));
      }
      return out;
    }"""
    )
    for o in dict.fromkeys(r["over"]):
        nota(persona, "desborde", f"{pantalla}: {o}")
    for s in list(dict.fromkeys(r["small"]))[:4]:
        nota(persona, "toque pequeño", f"{pantalla}: «{s}» mide menos de 40 px")
    for t in list(dict.fromkeys(r["tiny"]))[:3]:
        nota(persona, "letra pequeña", f"{pantalla}: {t}")
    return r


def examen_inicial(pg: Page, persona: str, destino: str, notas: int, aciertos: list[bool], viaje: str, minutos: str, texto: str):
    tap(pg, "#start")
    pg.fill("#f-tiempo", texto); pg.taps += 1
    tap(pg, "#next")
    tap(pg, "#next")
    tap(pg, f"[data-dest={destino}]")
    tap(pg, "#next")
    for btn in pg.locator(f'.scale button[data-n="{notas}"]').all():
        btn.click(); pg.taps += 1
    auditar(pg, persona, "autoevaluación")
    tap(pg, "#next")
    for k, acierta in enumerate(aciertos):
        pg.wait_for_selector(f"[data-caso='{k}']")
        c = pg.evaluate(f"window.__rumbo.S.caso[{k}].c")
        tap(pg, f"[data-caso='{k}'][data-j='{c if acierta else (c + 1) % 4}']")
        auditar(pg, persona, f"caso corto {k + 1}")
        tap(pg, "#next")
    tap(pg, f"[data-viaje={viaje}]")
    pg.fill("#f-min", minutos); pg.taps += 1
    tap(pg, "#next")
    expect(pg.locator("h1")).to_have_text("Tu Rumbo")
    auditar(pg, persona, "plan")
    tap(pg, "#toHome")
    expect(pg.locator("#go-lesson")).to_be_visible()
    auditar(pg, persona, "inicio")


def examen_leccion(pg: Page, persona: str, fallos: int, abierta: str):
    tap(pg, "#noon")
    pg.wait_for_selector(".qq")
    for i in range(4):
        if pg.locator("#cont").count() and pg.evaluate("window.__rumbo.S.lives") == 0:
            break
        c = pg.evaluate(f"window.__rumbo.S.exam.mc[{i}].c")
        falla = i < fallos
        tap(pg, f"[data-pick='{(c + 1) % 4 if falla else c}']")
        r = auditar(pg, persona, f"examen pregunta {i + 1}")
        if r["scroll"] > 40:
            nota(persona, "scroll", f"examen pregunta {i + 1}: hay que bajar {r['scroll']} px para ver todo")
        tap(pg, "#check")
        tap(pg, "#cont")
        if pg.locator("h1").count() and "vidas" in pg.locator("h1").inner_text():
            return False
    pg.fill("#f-ab", abierta); pg.taps += 1
    tap(pg, "#check")
    pg.wait_for_selector("#cont")
    tap(pg, "#cont")
    return "Aprobaste" in pg.locator("h1").first.inner_text()


# ---------- personas ----------

def test_avanzada_finanzas_a_comercial(page):
    p = "Avanzada (Finanzas → Comercial)"
    examen_inicial(page, p, "Comercial", 5, [True, True], "pasajero", "60",
                   "Cuando armo el modelo de rentabilidad por cliente y lo convierto en una propuesta de precios para ventas.")
    tap(page, "#go-lesson")
    tap(page, "[data-mode=pasajero]")
    expect(page.locator("#scene")).to_be_visible()
    auditar(page, p, "lección (video)")
    ok = examen_leccion(page, p, 0, "Esta semana lo aplico en la revisión de rentabilidad: tomo los 10 clientes con más volumen, calculo el impacto en margen en quetzales y llevo una recomendación a mi jefe.")
    assert ok
    tap(page, "[data-canje=salir]")
    expect(page.get_by_text("Enviado a tu jefe directo")).to_be_visible()
    tap(page, "#toForm")
    # fuera de Claude la inscripción va al Google Form
    link = page.locator("#gform")
    expect(link).to_be_visible()
    assert "docs.google.com/forms" in link.get_attribute("href")
    page.taps += 1
    nota(p, "toques", f"De la portada a la inscripción: {page.taps} toques")


def test_intermedio_mercadeo_manejando(page):
    p = "Intermedio (Finanzas → Mercadeo)"
    examen_inicial(page, p, "Mercadeo", 3, [True, False], "manejando", "90",
                   "Cuando reviso los reportes de ventas y encuentro por qué un cliente bajó.")
    tap(page, "#go-lesson")
    tap(page, "[data-mode=manejando]")
    expect(page.locator(".drive")).to_be_visible()
    assert "Investigación de mercados" in page.locator("main").inner_text(), "La lección no corresponde al área elegida"
    ok = examen_leccion(page, p, 1, "Entrevistaría a dos personas de ventas y les preguntaría qué hicieron la última vez que un cliente se quejó del producto.")
    assert ok
    assert page.evaluate("window.__rumbo.S.lives") == 1
    tap(page, "[data-canje=guardar]")
    assert page.evaluate("window.__rumbo.S.banco") == 5
    nota(p, "toques", f"De la portada al canje: {page.taps} toques")


def test_necesita_desarrollo_liderazgo(page):
    p = "Necesita mucho desarrollo (Finanzas → Liderazgo)"
    examen_inicial(page, p, "Liderazgo", 4, [False, False], "bus", "120", "No sé, casi todo se me hace largo.")
    tap(page, "#go-lesson")
    tap(page, "[data-mode=pasajero]")
    ok = examen_leccion(page, p, 2, "")
    assert not ok
    expect(page.locator("#retry")).to_be_visible()
    tap(page, "#retry")
    expect(page.locator("[data-mode]").first).to_be_visible()


def test_registro_solo_una_vez(browser):
    """Fuera del modo de prueba, el perfil queda guardado y la segunda visita abre el inicio."""
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.goto((ROOT / os.environ.get("RUMBO_FILE", "index.html")).as_uri())
    expect(pg.locator("#start")).to_be_visible()
    pg.click("#have")
    expect(pg.locator("#go-lesson")).to_be_visible()
    pg.reload()
    expect(pg.locator("#go-lesson")).to_be_visible()
    assert not pg.locator("#start").count(), "El registro se volvió a mostrar"
    pg.click("#r-jefe"); pg.click("#r-emp")
    expect(pg.locator("#go-lesson")).to_be_visible()
    pg.click("#reset")
    expect(pg.locator("#start")).to_be_visible()
    ctx.close()


def test_bodega_canje_planta(page):
    p = "Operario de bodega"
    tap(page, "#have")
    tap(page, "#go-lesson")
    tap(page, "[data-mode=pasajero]")
    assert examen_leccion(page, p, 0, "Lo usaría para revisar cuánto margen deja cada producto de la bodega antes de aceptar un descuento del cliente.")
    tap(page, "[data-grupo=Planta]")
    texto = page.locator(".opts").inner_text()
    assert "día libre" in texto and "Salir" not in texto


def test_jefe_aprueba_y_declina(page):
    p = "Jefe directo"
    tap(page, "#r-jefe")
    tap(page, "#team")
    auditar(page, p, "mi equipo")
    tap(page, "[data-no='0']")
    tap(page, "[data-send='0']")
    if page.evaluate("window.__rumbo.PEND[0].st") is None:
        pass
    else:
        nota(p, "error", "Se pudo declinar sin escribir motivo")
    page.fill("#why", "Hoy cerramos planilla")
    tap(page, "[data-send='0']")
    tap(page, "[data-ok='3']")
    tap(page, "[data-rd='0']")
    expect(page.locator(".jplan")).to_be_visible()
    auditar(page, p, "plan de un reporte")
    tap(page, "#back-team")
    assert page.evaluate("window.__rumbo.PEND[0].st") == "no"


def test_rrhh_tablero(page):
    p = "Gerente de RR. HH."
    tap(page, "#r-rh")
    tap(page, "#dash")
    auditar(page, p, "tablero")
    tap(page, "[data-fg=Planta]")
    # con Planta solo quedan las áreas que tienen gente (Bodega, Producción)
    if page.locator("[data-fa=Finanzas]").count():
        nota(p, "estado vacío", "Planta + Finanzas sigue disponible aunque no tiene personas.")
    tap(page, "[data-fa=Bodega]")
    assert not page.get_by_text("No hay personas con ese filtro").count()
    tap(page, "[data-fa=Todas]")
    tap(page, "[data-wk='1']")
    tap(page, "[data-met=h]")
    tap(page, "[data-det]")
    expect(page.locator(".det")).to_be_visible()
    tap(page, "#csv")
    nota(p, "toques", f"Revisar el tablero completo: {page.taps} toques")


@pytest.mark.parametrize("nombre", PHONES)
def test_pantallas_en_varios_celulares(browser, nombre):
    w, h = PHONES[nombre]
    ctx = browser.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.taps = 0
    pg.goto(URL)
    for rol, boton in (("emp", None), ("jefe", "#team"), ("rh", "#dash")):
        pg.click(f"#r-{rol}")
        auditar(pg, nombre, f"portada {rol}")
        if boton:
            pg.click(boton)
            auditar(pg, nombre, f"pantalla interna {rol}")
    assert pg.evaluate("document.documentElement.scrollWidth") <= w
    ctx.close()


def teardown_module(_):
    REPORT.parent.mkdir(exist_ok=True)
    unicos = list({(h["tipo"], h["detalle"]): h for h in HALLAZGOS}.values())
    REPORT.write_text(json.dumps(unicos, ensure_ascii=False, indent=2))

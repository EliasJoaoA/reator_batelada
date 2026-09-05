"""Recaptura as figuras do app (fig2-fig8) — app com semente fixa (seed=42)."""
from playwright.sync_api import sync_playwright
from PIL import Image

URL = "http://127.0.0.1:8501"
OUT = "/Users/joaoeliasannesdeassis/reator_batelada/figuras"
DSF = 2
W = 1500
CVAL = [71.43, 55.56, 45.45, 38.46, 33.33, 29.41]


def rect(el):
    return el.evaluate(
        "e => { const r = e.getBoundingClientRect();"
        " return {top: r.top + window.scrollY, bottom: r.bottom + window.scrollY,"
        " left: r.left + window.scrollX, right: r.right + window.scrollX}; }")


def crop(full, box, out):
    im = Image.open(full); l, t, r, b = box
    im.crop((int(l*DSF), int(t*DSF), int(r*DSF), int(b*DSF))).save(out)
    print("saved", out.split("/")[-1])


def ensure_expanders_open(page):
    exps = page.locator('[data-testid="stExpander"]')
    for i in range(exps.count()):
        det = exps.nth(i).locator('details')
        try:
            is_open = det.first.evaluate("d => d.hasAttribute('open')") if det.count() else True
        except Exception:
            is_open = True
        if not is_open:
            try:
                exps.nth(i).locator('summary').first.click(); page.wait_for_timeout(200)
            except Exception:
                pass


def grow(page):
    total = page.evaluate("document.querySelector('[data-testid=\\'stMain\\']').scrollHeight")
    page.set_viewport_size({"width": W, "height": int(total) + 120})
    page.wait_for_timeout(2200)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)

    # ---------- SESSÃO 1 — BATELADA (1ª ordem sintético, mesma execução) ----------
    ctx = browser.new_context(viewport={"width": W, "height": 1000}, device_scale_factor=DSF)
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle"); page.wait_for_timeout(1500)
    page.wait_for_selector("text=Análise Cinética de Reatores")
    page.screenshot(path=f"{OUT}/fig2_tela_inicial.png", full_page=False); print("saved fig2_tela_inicial.png")

    page.get_by_text("Dados de Exemplo", exact=True).click()
    page.wait_for_selector("text=Preview dos Dados", timeout=20000); page.wait_for_timeout(1500)
    btn = page.get_by_role("button", name="Executar Análise Cinética")
    btn.scroll_into_view_if_needed(); btn.click()
    page.wait_for_selector("text=Detalhes dos Modelos", timeout=90000); page.wait_for_timeout(2000)
    ensure_expanders_open(page); page.wait_for_timeout(500)
    grow(page); ensure_expanders_open(page); page.wait_for_timeout(600)

    mb = rect(page.locator('[data-testid="stMain"]').first)
    xl, xr = mb["left"] + 24, mb["right"] - 24
    a = {k: rect(page.get_by_text(t, exact=False).first) for k, t in {
        "prev": "Preview dos Dados", "comp": "Comparação dos Modelos",
        "aj": "Ajuste dos Modelos", "det": "Detalhes dos Modelos", "exp": "Exportar Resultados"}.items()}
    a["btn"] = rect(page.get_by_role("button", name="Executar Análise Cinética").first)
    full = f"{OUT}/_full_s1.png"; page.screenshot(path=full, full_page=False)
    P = 14
    crop(full, (xl, a["prev"]["top"]-P, xr, a["btn"]["top"]-P), f"{OUT}/fig3_preview.png")
    crop(full, (xl, a["comp"]["top"]-P, xr, a["aj"]["top"]-P), f"{OUT}/fig4_tabela_comparativa.png")
    crop(full, (xl, a["aj"]["top"]-P, xr, a["det"]["top"]-P), f"{OUT}/fig5_graficos_ajuste.png")
    crop(full, (xl, a["det"]["top"]-P, xr, a["exp"]["top"]-P), f"{OUT}/fig6_detalhamento.png")
    ctx.close()

    # ---------- SESSÃO 2 — CSTR ----------
    ctx = browser.new_context(viewport={"width": W, "height": 1000}, device_scale_factor=DSF)
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle"); page.wait_for_timeout(1500)
    page.get_by_text("Mistura Completa (CSTR)", exact=True).click(); page.wait_for_timeout(1200)
    page.get_by_text("Inserção Manual (CSTR)", exact=True).click()
    page.wait_for_selector("text=Inserção Manual de Dados (CSTR)", timeout=15000); page.wait_for_timeout(1000)
    c0 = page.get_by_role("spinbutton", name="Concentração inicial (C₀):")
    c0.fill("100"); c0.press("Enter"); page.wait_for_timeout(700)
    for i, v in enumerate(CVAL):
        el = page.get_by_role("spinbutton", name=f"C[{i}]", exact=True)
        el.fill(str(v)); el.press("Enter"); page.wait_for_timeout(650)
    page.evaluate("document.activeElement && document.activeElement.blur()"); page.wait_for_timeout(400)

    grow(page)
    mb = rect(page.locator('[data-testid="stMain"]').first)
    xl, xr = mb["left"] + 24, mb["right"] - 24
    a_top = rect(page.get_by_text("Reator de Mistura Completa (CSTR)", exact=False).first)
    a_prev = rect(page.get_by_text("Preview dos Dados", exact=False).first)
    full = f"{OUT}/_full_cstr1.png"; page.screenshot(path=full, full_page=False)
    crop(full, (xl, a_top["top"]-14, xr, a_prev["top"]-14), f"{OUT}/fig7_interface_cstr.png")

    btn = page.get_by_role("button", name="Executar Análise Cinética (CSTR)")
    btn.scroll_into_view_if_needed(); btn.click()
    page.wait_for_selector("text=Resultados da Análise (CSTR)", timeout=90000); page.wait_for_timeout(2500)
    ensure_expanders_open(page); grow(page); ensure_expanders_open(page); page.wait_for_timeout(700)
    mb = rect(page.locator('[data-testid="stMain"]').first)
    xl, xr = mb["left"] + 24, mb["right"] - 24
    a_comp = rect(page.get_by_text("Comparação dos Modelos", exact=False).first)
    a_det = rect(page.get_by_text("Detalhes dos Modelos", exact=False).first)
    full = f"{OUT}/_full_cstr2.png"; page.screenshot(path=full, full_page=False)
    crop(full, (xl, a_comp["top"]-14, xr, a_det["top"]-14), f"{OUT}/fig8_resultados_cstr.png")
    ctx.close()
    browser.close()

import os
for f in ["_full_s1.png", "_full_cstr1.png", "_full_cstr2.png"]:
    try:
        os.remove(f"{OUT}/{f}")
    except OSError:
        pass
print("DONE")

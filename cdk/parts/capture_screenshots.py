"""Capture the live Parts demo for both Fixed Operations landing pages."""

import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright


def capture(url: str, destination: Path) -> None:
    views = [
        ("Dashboard", "parts_dashboard", ".grid article.card", 6),
        ("Order Triage", "parts_orders", "tr.order", 30),
        ("Supplier Intel", "parts_suppliers", "[data-supplier-card]", 12),
    ]
    destination.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--no-proxy-server"])
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 1000},
                                    device_scale_factor=2, color_scheme="light",
                                    reduced_motion="reduce")
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            for label, filename, selector, count in views:
                page.get_by_role("tab", name=label, exact=True).click()
                panel = page.get_by_role("tabpanel")
                expect(panel.locator(selector)).to_have_count(count, timeout=30000)
                expect(page.locator("#tour-overlay")).to_be_hidden()
                if label == "Order Triage":
                    for verdict in ("Confirm", "Override"):
                        expect(panel.get_by_text(verdict, exact=False).first).to_be_visible()
                    assert panel.locator("table").evaluate(
                        "t => t.scrollWidth <= t.parentElement.clientWidth + 1"
                    ), "Order columns overflow their container"
                page.evaluate("document.fonts.ready")
                page.mouse.move(0, 0)
                page.evaluate("window.scrollTo(0, 0)")
                shot = page.screenshot(full_page=True, animations="disabled")
                with Image.open(BytesIO(shot)) as original:
                    width = min(original.width, 1440)
                    size = (width, round(original.height * width / original.width))
                    image = original.convert("RGB").resize(size, Image.Resampling.LANCZOS)
                    image.save(destination / f"{filename}.jpg", quality=75, optimize=True)
                    print(f"{filename}.jpg {width} x {size[1]}")
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://localhost:57359/parts_demo.html")
    capture(parser.parse_args().url, Path(__file__).parent / "screenshots")

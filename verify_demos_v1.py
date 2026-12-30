"""
Verify JE, CDK Service Desk, and Parts demo pages.
Run from rgi-site root: python verify_demos_v1.py
Needs: pip install playwright && playwright install chromium
"""
import asyncio
from playwright.async_api import async_playwright

results = []

def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    results.append((status, name))
    print(f"  {status} {name}" + (f": {detail}" if detail else ""))

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()

        # === JE LANDING PAGE (has dashboard elements) ===
        print(f"\n{'='*60}\nJE Landing Page (judgment-evals)\n{'='*60}")
        page = await browser.new_page()
        try:
            await page.goto("https://rgi.dakshineshwari.net/judgment-evals/", timeout=15000)
            content = await page.content()
            check("JE-01-loads", "Judgment Evals" in content)
            check("JE-02-quickstart", "quickstart" in content.lower() or "pip install" in content)
            check("JE-03-architecture-img", "je_platform_arch" in content)
            check("JE-04-langsmith", "langsmith" in content.lower() or "LangSmith" in content)
            check("JE-05-pricing", "Starter" in content or "pricing" in content.lower())
            check("JE-06-colab-link", "colab" in content.lower())
            check("JE-07-upgrade-path", "Enterprise Brain" in content or "upgrade" in content.lower())
            check("JE-08-no-dark-toggle", "theme-toggle" not in content and "toggleTheme" not in content)
            await page.screenshot(path="verify_je_landing.png")
        except Exception as e:
            check("JE-LOAD", False, str(e))

        # === CDK SERVICE DESK DEMO ===
        print(f"\n{'='*60}\nCDK Service Desk Demo\n{'='*60}")
        try:
            await page.goto("https://rgi.dakshineshwari.net/cdk/service-desk/", timeout=15000)
            content = await page.content()
            check("SD-01-loads", len(content) > 5000)
            check("SD-02-tabs", "Dashboard" in content or "tab" in content.lower())
            check("SD-03-service-desk", "service" in content.lower())
            check("SD-04-no-dark", "prefers-color-scheme: dark" not in content)
            check("SD-05-rgi-brand", "RGI" in content)
            await page.screenshot(path="verify_sd_demo.png")
        except Exception as e:
            check("SD-LOAD", False, str(e))

        # === PARTS DEMO ===
        print(f"\n{'='*60}\nParts Intelligence Demo\n{'='*60}")
        try:
            await page.goto("https://rgi.dakshineshwari.net/research/fixedops/demo.html", timeout=15000)
            content = await page.content()
            check("PI-01-loads", len(content) > 10000)
            check("PI-02-tabs", "Dashboard" in content and "Order Triage" in content)
            check("PI-03-six-tabs", all(t in content for t in ["Dashboard", "Supplier Intel", "Inventory", "Evidence", "Performance"]))
            check("PI-04-parts-brand", "Parts Intelligence" in content)
            check("PI-05-no-dark", "prefers-color-scheme: dark" not in content)
            check("PI-06-tour", "tour" in content.lower())
            check("PI-07-conservation", "conservation" in content.lower() or "gate" in content.lower())
            check("PI-08-categories", any(cat in content for cat in ["brakes", "Brakes", "filters", "Filters"]))
            await page.screenshot(path="verify_parts_demo.png")
        except Exception as e:
            check("PI-LOAD", False, str(e))

        # === TURMERIC PAGE ===
        print(f"\n{'='*60}\nTurmeric Page\n{'='*60}")
        try:
            await page.goto("https://rgi.dakshineshwari.net/trmeric/", timeout=15000)
            content = await page.content()
            check("TR-01-loads", len(content) > 100)
            check("TR-02-content", len(content) > 1000, f"size={len(content)}")
            await page.screenshot(path="verify_trmeric.png")
        except Exception as e:
            check("TR-LOAD", False, str(e))

        await browser.close()

    passed = sum(1 for s, _ in results if s == "PASS")
    failed = sum(1 for s, _ in results if s == "FAIL")
    print(f"\n{'='*60}")
    print(f"RESULTS: {passed} passed, {failed} failed out of {passed+failed}")
    print(f"{'='*60}")

asyncio.run(main())

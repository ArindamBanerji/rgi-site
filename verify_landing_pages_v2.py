"""
Verify CDK and FixedOps landing pages on live Cloudflare deployment.
Run from your machine: python verify_landing_pages_v2.py
Requires: pip install playwright && playwright install chromium
"""
import asyncio
from playwright.async_api import async_playwright

URLS = {
    "CDK": "https://rgi.dakshineshwari.net/cdk/",
    "FixedOps": "https://rgi.dakshineshwari.net/research/fixedops/",
}

async def main():
    passed = 0
    failed = 0
    cdk_text = ""

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        for label, url in URLS.items():
            print(f"\n{'='*60}")
            print(f"=== {label}: {url} ===")
            print(f"{'='*60}")

            page = await browser.new_page(viewport={"width": 1440, "height": 900})

            try:
                resp = await page.goto(url, wait_until="networkidle", timeout=30000)
                status = resp.status if resp else "no response"
                ok = status == 200
                print(f"  {'PASS' if ok else 'FAIL'} T01-status: {status}")
                passed += 1 if ok else 0; failed += 0 if ok else 1
            except Exception as e:
                print(f"  FAIL T01-status: {e}")
                failed += 1; await page.close(); continue

            content = await page.content()
            text = await page.inner_text("body")

            # T02: Version stamp
            if label == "CDK":
                ok = "v23" in content[:200] or "v22" in content[:200]
                ver = "v23" if "v23" in content[:200] else ("v22" if "v22" in content[:200] else content[:100])
            else:
                ok = "v12" in content[:200] or "v11" in content[:200]
                ver = "v12" if "v12" in content[:200] else ("v11" if "v11" in content[:200] else content[:100])
            print(f"  {'PASS' if ok else 'FAIL'} T02-version: {ver}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T03: Hero headline
            ok = "One architecture" in text and "Two workflows" in text
            print(f"  {'PASS' if ok else 'FAIL'} T03-hero: 'One architecture. Two workflows.'")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T04: Kicker
            has_decision = "The decision layer" in text
            has_missing = "The missing loop" in text
            ok = has_decision and not has_missing
            print(f"  {'PASS' if ok else 'FAIL'} T04-kicker: decision-layer={has_decision}, missing-loop={has_missing}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T05: Hero image (architecture graphic)
            hero_img = await page.query_selector('img[src*="fixedops_architecture"]')
            if hero_img:
                box = await hero_img.bounding_box()
                ok = box is not None and box["width"] > 100
                print(f"  {'PASS' if ok else 'FAIL'} T05-hero-img: width={int(box['width']) if box else 0}")
            else:
                print(f"  FAIL T05-hero-img: not found")
                ok = False
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T06: Six scenario cards
            cards = await page.query_selector_all('.scenario')
            ok = len(cards) == 6
            print(f"  {'PASS' if ok else 'FAIL'} T06-cards: {len(cards)}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T07: Branding
            if label == "CDK":
                ok = "RGI for CDK" in text
                print(f"  {'PASS' if ok else 'FAIL'} T07-brand: 'RGI for CDK'={ok}")
            else:
                has_fo = "RGI for Fixed Ops" in text
                # CDK in text but ignore CDK-06, CDK-12 card IDs and /cdk/ paths
                import re
                stripped = re.sub(r'CDK-\d+', '', text)
                stripped = re.sub(r'/cdk/', '', stripped)
                has_cdk = "CDK" in stripped
                ok = has_fo and not has_cdk
                print(f"  {'PASS' if ok else 'FAIL'} T07-brand: Fixed-Ops={has_fo}, CDK-leak={has_cdk}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T08: Parts nav anchor
            parts_nav = await page.query_selector('nav a[href="#parts"]')
            ok = parts_nav is not None
            print(f"  {'PASS' if ok else 'FAIL'} T08-parts-nav: {'found' if ok else 'missing'}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T09: Institutional expertise
            ok = "Your dealership learns" in text
            print(f"  {'PASS' if ok else 'FAIL'} T09-institutional: {ok}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T10: Dual pilot CTA
            ok = "Service Desk pilot" in text and "Parts Intelligence pilot" in text
            print(f"  {'PASS' if ok else 'FAIL'} T10-dual-cta: {ok}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T11: Economics
            ok = "$75,382" in text
            print(f"  {'PASS' if ok else 'FAIL'} T11-economics: $75,382={ok}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T12: Parts screenshots
            parts_imgs = await page.query_selector_all('img[src*="parts_"]')
            loaded = 0
            for img in parts_imgs:
                box = await img.bounding_box()
                if box and box["width"] > 50:
                    loaded += 1
            ok = loaded >= 3
            print(f"  {'PASS' if ok else 'FAIL'} T12-screenshots: {loaded}/3+")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T13: No speaker-notes
            ok = "two-minute" not in text.lower() and "evidence-tagged" not in text.lower()
            print(f"  {'PASS' if ok else 'FAIL'} T13-no-speaker-notes: {ok}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T14: Scenario title
            ok = "Cheapest Part" in text
            print(f"  {'PASS' if ok else 'FAIL'} T14-cheapest-part: {ok}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # T15: No dark mode
            ok = "prefers-color-scheme" not in content
            print(f"  {'PASS' if ok else 'FAIL'} T15-no-dark: {ok}")
            passed += 1 if ok else 0; failed += 0 if ok else 1

            # Save for comparison
            if label == "CDK":
                cdk_text = text
            else:
                ok = text != cdk_text
                print(f"  {'PASS' if ok else 'FAIL'} T16-different: {ok}")
                passed += 1 if ok else 0; failed += 0 if ok else 1

            # Screenshot
            fname = f"verify_{label.lower()}.png"
            await page.screenshot(path=fname, full_page=False)
            print(f"  Screenshot: {fname}")

            await page.close()

        await browser.close()

    print(f"\n{'='*60}")
    print(f"RESULTS: {passed} passed, {failed} failed out of {passed+failed}")
    print(f"{'='*60}")

asyncio.run(main())

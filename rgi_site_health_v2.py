"""
RGI Site Health v2 — Comprehensive three-layer audit.
Run from rgi-site root: python rgi_site_health_v2.py

Layer 1: Link integrity (index → pages)
Layer 2: Page health (every HTML via Playwright, with delays)
Layer 3: Content quality (duplicates, stale versions, dark mode)

v2 fixes: forward-slash URLs, rate-limit delay, timeout increase
"""
import asyncio, json, os, re, hashlib, time
from pathlib import Path
from playwright.async_api import async_playwright

BASE_URL = "https://rgi.dakshineshwari.net"
SITE_DIR = os.getcwd()
report = {"links": [], "pages": [], "duplicates": [], "issues": []}

def extract_links():
    with open("index.html") as f:
        html = f.read()
    raw = re.findall(r'href="([^"#][^"]*)"', html)
    internal, external = [], []
    for href in raw:
        if href.startswith("mailto:") or href.startswith("https://fonts."):
            continue
        if href.startswith("https://") or href.startswith("http://"):
            external.append(href)
        else:
            internal.append(href)
    return internal, external

def inventory_files():
    files = {}
    for root, dirs, fnames in os.walk(SITE_DIR):
        dirs[:] = [d for d in dirs if d not in {"node_modules", ".git"}]
        for fn in fnames:
            if fn.endswith(".html"):
                full = os.path.join(root, fn)
                path = os.path.relpath(full, SITE_DIR).replace("\\", "/")
                size = os.path.getsize(full)
                with open(full, "rb") as f:
                    content = f.read()
                md5 = hashlib.md5(content).hexdigest()
                title_m = re.search(rb"<title>([^<]+)</title>", content)
                title = title_m.group(1).decode("utf-8", errors="replace") if title_m else "(no title)"
                has_dark = b"prefers-color-scheme: dark" in content or b'data-theme="dark"' in content
                files[path] = {"size": size, "md5": md5, "title": title, "has_dark": has_dark}
    return files

async def main():
    print("=" * 70)
    print("RGI SITE HEALTH AUDIT v2")
    print("=" * 70)

    # Layer 1
    print("\n--- LAYER 1: Link Integrity ---")
    internal_links, external_links = extract_links()
    print(f"  Internal links: {len(internal_links)}")
    print(f"  External links: {len(external_links)}")

    broken = []
    for href in internal_links:
        h = href.lstrip("/").replace("\\", "/")
        full = os.path.join(SITE_DIR, h)
        exists = (os.path.isfile(full) or
                  os.path.isfile(full.rstrip("/") + ".html") or
                  (os.path.isdir(full.rstrip("/")) and
                   os.path.isfile(os.path.join(full.rstrip("/"), "index.html"))))
        if not exists:
            broken.append(href)
            print(f"  BROKEN: {href}")
    if not broken:
        print("  All internal links resolve OK")
    report["links"] = {"total": len(internal_links) + len(external_links), "broken": broken}

    # Layer 3
    print("\n--- LAYER 3: Content Quality ---")
    files = inventory_files()
    print(f"  Total HTML files: {len(files)}")

    by_md5 = {}
    for path, info in files.items():
        by_md5.setdefault(info["md5"], []).append(path)
    dupes = {md5: paths for md5, paths in by_md5.items() if len(paths) > 1}
    if dupes:
        print(f"  Duplicate sets: {len(dupes)}")
        for md5, paths in dupes.items():
            title = files[paths[0]]["title"]
            print(f"    {title}:")
            for p in paths:
                print(f"      {p} ({files[p]['size']//1024}KB)")
            report["duplicates"].append({"title": title, "paths": paths})

    dark_pages = sorted(p for p, i in files.items() if i["has_dark"])
    if dark_pages:
        print(f"\n  Pages with dark mode code: {len(dark_pages)}")
        for p in dark_pages:
            print(f"    {p}")

    stale = sorted(p for p in files if re.search(r'_v\d+', p) and not p.startswith("deliverables/"))
    if stale:
        print(f"\n  Possibly stale versioned files: {len(stale)}")
        for p in stale:
            print(f"    {p} ({files[p]['size']//1024}KB) — {files[p]['title']}")

    linked_set = set()
    for href in internal_links:
        h = href.lstrip("/").rstrip("/").replace("\\", "/")
        linked_set.add(h)
        linked_set.add(h + "/index.html")
        linked_set.add(h + ".html")
        if h.endswith("/"):
            linked_set.add(h + "index.html")
    skip = ("security/", "src/", "deliverables/")
    skip_exact = {"index.html", "privacy.html", "terms.html"}
    unlinked = []
    for path in sorted(files.keys()):
        if any(path.startswith(s) for s in skip) or path in skip_exact:
            continue
        p_norm = path.replace("/index.html", "").rstrip("/")
        if path not in linked_set and p_norm not in linked_set and (p_norm + "/") not in linked_set:
            unlinked.append(path)
    if unlinked:
        print(f"\n  Pages NOT linked from index: {len(unlinked)}")
        for p in unlinked:
            print(f"    {p} — {files[p]['title']}")

    # Layer 2: Playwright
    print(f"\n--- LAYER 2: Page Health (Playwright) ---")
    print(f"  Testing {len(files)} pages (1s delay between requests)...")
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()

        page_results = []
        all_pages = sorted(files.keys())
        ok_count = 0
        fail_count = 0

        for i, filepath in enumerate(all_pages):
            # Build URL with forward slashes
            fp = filepath.replace("\\", "/")
            if fp == "index.html":
                url = f"{BASE_URL}/"
            elif fp.endswith("/index.html"):
                url = f"{BASE_URL}/{fp.replace('/index.html', '/')}"
            else:
                url = f"{BASE_URL}/{fp}"

            errors = []
            handler = lambda e, _errors=errors: _errors.append(str(e)[:100])
            page.on("pageerror", handler)

            try:
                resp = await page.goto(url, timeout=20000, wait_until="domcontentloaded")
                status = resp.status if resp else 0
                content_len = len(await page.content())
                ok = status == 200 and content_len > 500
                result = {
                    "path": fp, "url": url, "status": status,
                    "size": content_len, "js_errors": errors[:3], "ok": ok
                }
            except Exception as e:
                result = {
                    "path": fp, "url": url, "status": 0,
                    "error": str(e)[:120], "ok": False
                }

            page.remove_listener("pageerror", handler)

            if result["ok"]:
                ok_count += 1
            else:
                fail_count += 1
                err_detail = ""
                if result.get("error"):
                    err_detail = f" — {result['error'][:80]}"
                elif result.get("status", 0) != 200:
                    err_detail = f" [HTTP {result.get('status', '?')}]"
                if errors:
                    err_detail += f" [{len(errors)} JS err]"
                print(f"  FAIL {fp}{err_detail}")

            page_results.append(result)

            # Progress every 10
            if (i + 1) % 10 == 0:
                print(f"  ... {i+1}/{len(all_pages)} checked ({ok_count} ok, {fail_count} fail)")

            # Rate limit: 1s delay
            await asyncio.sleep(1)

        await browser.close()

    js_err_pages = [r for r in page_results if r.get("js_errors")]
    print(f"\n  Loaded OK: {ok_count}/{len(page_results)}")
    print(f"  Failed: {fail_count}")
    if js_err_pages:
        print(f"  Pages with JS errors: {len(js_err_pages)}")
        for r in js_err_pages:
            print(f"    {r['path']}: {r['js_errors'][0]}")
    report["pages"] = page_results

    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"  Broken links from index: {len(broken)}")
    print(f"  Duplicate file sets: {len(dupes)}")
    print(f"  Dark mode pages: {len(dark_pages)}")
    print(f"  Stale versioned files: {len(stale)}")
    print(f"  Unlinked pages: {len(unlinked)}")
    print(f"  Pages loaded OK: {ok_count}/{len(page_results)}")
    print(f"  Pages with JS errors: {len(js_err_pages)}")

    with open("rgi_site_health_report_v2.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nFull report: rgi_site_health_report_v2.json")

asyncio.run(main())

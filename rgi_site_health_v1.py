"""
RGI Site Health — Comprehensive three-layer audit.
Run from rgi-site root: python rgi_site_health_v1.py

Layer 1: Link integrity (index → pages)
Layer 2: Page health (every HTML via Playwright)
Layer 3: Content quality (duplicates, stale versions, dark mode)

Outputs: rgi_site_health_report.json + console summary
"""
import asyncio, json, os, re, hashlib
from pathlib import Path
from playwright.async_api import async_playwright

BASE_URL = "https://rgi.dakshineshwari.net"
SITE_DIR = os.getcwd()
report = {"links": [], "pages": [], "duplicates": [], "issues": []}

# ─── LAYER 1: Extract all internal links from index.html ───
def extract_links():
    with open("index.html") as f:
        html = f.read()
    raw = re.findall(r'href="([^"#][^"]*)"', html)
    internal = []
    for href in raw:
        if href.startswith("mailto:") or href.startswith("https://fonts."):
            continue
        if href.startswith("https://"):
            internal.append(("external", href))
        else:
            internal.append(("internal", href))
    return internal

# ─── LAYER 3: Find all HTML files and detect duplicates ───
def inventory_files():
    files = {}
    for root, dirs, fnames in os.walk(SITE_DIR):
        dirs[:] = [d for d in dirs if d not in {"node_modules", ".git", "assets"}]
        for fn in fnames:
            if fn.endswith(".html"):
                path = os.path.relpath(os.path.join(root, fn), SITE_DIR)
                size = os.path.getsize(os.path.join(root, fn))
                with open(os.path.join(root, fn), "rb") as f:
                    content = f.read()
                md5 = hashlib.md5(content).hexdigest()
                title_m = re.search(rb"<title>([^<]+)</title>", content)
                title = title_m.group(1).decode("utf-8", errors="replace") if title_m else "(no title)"
                has_dark = b"prefers-color-scheme: dark" in content or b"data-theme" in content
                files[path] = {"size": size, "md5": md5, "title": title, "has_dark": has_dark}
    return files

async def main():
    print("=" * 70)
    print("RGI SITE HEALTH AUDIT")
    print("=" * 70)

    # Layer 1: Links
    print("\n--- LAYER 1: Link Integrity ---")
    links = extract_links()
    internal_links = [(t, l) for t, l in links if t == "internal"]
    external_links = [(t, l) for t, l in links if t == "external"]
    print(f"  Internal links: {len(internal_links)}")
    print(f"  External links: {len(external_links)}")

    broken = []
    for _, href in internal_links:
        full = os.path.join(SITE_DIR, href.lstrip("/"))
        exists = (os.path.isfile(full) or
                  os.path.isfile(full.rstrip("/") + ".html") or
                  (os.path.isdir(full.rstrip("/")) and
                   os.path.isfile(os.path.join(full.rstrip("/"), "index.html"))))
        if not exists:
            broken.append(href)
            print(f"  BROKEN: {href}")
    if not broken:
        print("  All internal links resolve ✓")
    report["links"] = {"total": len(links), "broken": broken}

    # Layer 3: File inventory + duplicates
    print("\n--- LAYER 3: Content Quality ---")
    files = inventory_files()
    print(f"  Total HTML files: {len(files)}")

    # Find duplicates by MD5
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

    # Dark mode audit
    dark_pages = [p for p, i in files.items() if i["has_dark"]]
    if dark_pages:
        print(f"\n  Pages with dark mode code: {len(dark_pages)}")
        for p in sorted(dark_pages):
            print(f"    {p}")

    # Stale versions (files with version numbers in name)
    stale = [p for p in files if re.search(r'_v\d+', p) and
             not p.startswith("deliverables/")]
    if stale:
        print(f"\n  Possibly stale versioned files: {len(stale)}")
        for p in sorted(stale):
            print(f"    {p} ({files[p]['size']//1024}KB) — {files[p]['title']}")

    # Unlinked pages
    linked_paths = set()
    for _, href in internal_links:
        h = href.lstrip("/").rstrip("/")
        linked_paths.add(h)
        linked_paths.add(h + "/index.html")
        linked_paths.add(h + ".html")
    unlinked = []
    skip_prefixes = ("security/", "src/", "deliverables/")
    for path in sorted(files.keys()):
        if any(path.startswith(s) for s in skip_prefixes):
            continue
        if path in ("index.html", "privacy.html", "terms.html"):
            continue
        p_norm = path.replace("/index.html", "").rstrip("/")
        if path not in linked_paths and p_norm not in linked_paths:
            unlinked.append(path)
    if unlinked:
        print(f"\n  Pages NOT linked from index: {len(unlinked)}")
        for p in unlinked:
            print(f"    {p} — {files[p]['title']}")

    # Layer 2: Playwright page loads
    print(f"\n--- LAYER 2: Page Health (Playwright) ---")
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page()

        page_results = []
        all_pages = sorted(files.keys())
        # Test each page
        for i, filepath in enumerate(all_pages):
            url = f"{BASE_URL}/{filepath}"
            if filepath == "index.html":
                url = f"{BASE_URL}/"
            if filepath.endswith("/index.html"):
                url = f"{BASE_URL}/{filepath.replace('/index.html', '/')}"

            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)[:100]))

            try:
                resp = await page.goto(url, timeout=15000, wait_until="domcontentloaded")
                status = resp.status if resp else 0
                content_len = len(await page.content())

                result = {
                    "path": filepath,
                    "url": url,
                    "status": status,
                    "size": content_len,
                    "js_errors": errors[:3],
                    "ok": status == 200 and content_len > 500
                }
            except Exception as e:
                result = {
                    "path": filepath,
                    "url": url,
                    "status": 0,
                    "error": str(e)[:100],
                    "ok": False
                }

            status_icon = "✓" if result["ok"] else "✗"
            err_note = f" [{len(errors)} JS err]" if errors else ""
            http_note = f" [HTTP {result['status']}]" if result.get('status', 200) != 200 else ""
            if not result["ok"] or errors:
                print(f"  {status_icon} {filepath}{http_note}{err_note}")
            page_results.append(result)

        await browser.close()

    ok_count = sum(1 for r in page_results if r["ok"])
    err_count = sum(1 for r in page_results if not r["ok"])
    js_err_count = sum(1 for r in page_results if r.get("js_errors"))
    print(f"\n  Loaded: {ok_count}/{len(page_results)}")
    print(f"  Failed: {err_count}")
    print(f"  JS errors: {js_err_count} pages")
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
    print(f"  Pages that failed to load: {err_count}")
    print(f"  Pages with JS errors: {js_err_count}")

    with open("rgi_site_health_report.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nFull report: rgi_site_health_report.json")

asyncio.run(main())

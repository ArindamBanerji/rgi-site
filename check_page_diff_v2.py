"""
Check what's actually different between CDK and FixedOps pages.
Run on your machine: python check_page_diff_v2.py
"""
import urllib.request

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
}

urls = {
    "CDK": "https://rgi.dakshineshwari.net/cdk/",
    "FixedOps": "https://rgi.dakshineshwari.net/research/fixedops/",
}

pages = {}
for label, url in urls.items():
    req = urllib.request.Request(url, headers=headers)
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        pages[label] = resp.read().decode("utf-8")
        print(f"{label}: {len(pages[label]):,} chars")
        print(f"  Version: {pages[label][:120].strip()}")
    except Exception as e:
        print(f"{label}: FAILED — {e}")
        # Fallback: read from local git
        if label == "CDK":
            path = "cdk/index.html"
        else:
            path = "research/fixedops/index.html"
        try:
            with open(path) as f:
                pages[label] = f.read()
            print(f"  Loaded from local: {path} ({len(pages[label]):,} chars)")
            print(f"  Version: {pages[label][:120].strip()}")
        except:
            print(f"  Local fallback also failed")

if len(pages) < 2:
    print("\nCould not load both pages. Exiting.")
    exit(1)

print()

if pages["CDK"] == pages["FixedOps"]:
    print("*** PAGES ARE IDENTICAL — THIS IS THE BUG ***")
else:
    diff = abs(len(pages["CDK"]) - len(pages["FixedOps"]))
    print(f"Pages are DIFFERENT ({diff} char difference)")

for label, content in pages.items():
    print(f"\n--- {label} branding ---")
    print(f"  'RGI for CDK': {content.count('RGI for CDK')}")
    print(f"  'RGI for Fixed Ops': {content.count('RGI for Fixed Ops')}")
    print(f"  'CDK' total: {content.count('CDK')}")
    print(f"  'DXP' total: {content.count('DXP')}")
    print(f"  'your platform': {content.count('your platform')}")
    print(f"  'decision layer': {content.count('decision layer')}")
    print(f"  'missing loop': {content.count('missing loop')}")

if pages["CDK"] != pages["FixedOps"]:
    print("\n--- First 5 differences ---")
    cdk = pages["CDK"].split("\n")
    fo = pages["FixedOps"].split("\n")
    diffs = 0
    for i, (c, f) in enumerate(zip(cdk, fo)):
        if c != f:
            diffs += 1
            if diffs <= 5:
                print(f"\n  Line {i}:")
                print(f"    CDK: {c.strip()[:150]}")
                print(f"    FO:  {f.strip()[:150]}")
    print(f"\n  Total differing lines: {diffs} of {max(len(cdk),len(fo))}")

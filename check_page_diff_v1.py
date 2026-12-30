"""
Check what's actually different between CDK and FixedOps pages.
Run on your machine: python check_page_diff_v1.py
"""
import urllib.request

urls = {
    "CDK": "https://rgi.dakshineshwari.net/cdk/",
    "FixedOps": "https://rgi.dakshineshwari.net/research/fixedops/",
}

pages = {}
for label, url in urls.items():
    resp = urllib.request.urlopen(url, timeout=15)
    pages[label] = resp.read().decode("utf-8")
    print(f"{label}: {len(pages[label]):,} chars, version: {pages[label][:120].strip()}")

print()

# Are they identical?
if pages["CDK"] == pages["FixedOps"]:
    print("*** PAGES ARE IDENTICAL ***")
else:
    print(f"Pages are DIFFERENT ({abs(len(pages['CDK']) - len(pages['FixedOps']))} char difference)")

# Check key branding
for label, content in pages.items():
    print(f"\n--- {label} branding ---")
    print(f"  'RGI for CDK' count: {content.count('RGI for CDK')}")
    print(f"  'RGI for Fixed Ops' count: {content.count('RGI for Fixed Ops')}")
    print(f"  'CDK' count: {content.count('CDK')}")
    print(f"  'DXP' count: {content.count('DXP')}")
    print(f"  'your platform' count: {content.count('your platform')}")
    print(f"  'decision layer' count: {content.count('decision layer')}")
    print(f"  'missing loop' count: {content.count('missing loop')}")

# Show first difference
if pages["CDK"] != pages["FixedOps"]:
    print("\n--- First 5 differences ---")
    cdk_lines = pages["CDK"].split("\n")
    fo_lines = pages["FixedOps"].split("\n")
    diffs = 0
    for i, (c, f) in enumerate(zip(cdk_lines, fo_lines)):
        if c != f:
            diffs += 1
            if diffs <= 5:
                # Show short diff
                c_short = c.strip()[:120]
                f_short = f.strip()[:120]
                print(f"\n  Line {i}:")
                print(f"    CDK: {c_short}")
                print(f"    FO:  {f_short}")
    print(f"\n  Total differing lines: {diffs}")

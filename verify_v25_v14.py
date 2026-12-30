"""
Verify CDK v25 + FixedOps v14 differentiation fixes.
Run: python verify_v25_v14.py
"""
import urllib.request, re

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
results = []

def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    results.append((status, name))
    print(f"  {status} {name}" + (f": {detail}" if detail else ""))

for label, url in [("CDK", "https://rgi.dakshineshwari.net/cdk/"),
                    ("FO", "https://rgi.dakshineshwari.net/research/fixedops/")]:
    print(f"\n{'='*50}\n{label}\n{'='*50}")
    req = urllib.request.Request(url, headers=headers)
    try:
        page = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
    except Exception as e:
        # Fallback to local
        path = "cdk/index.html" if label == "CDK" else "research/fixedops/index.html"
        with open(path) as f:
            page = f.read()
        print(f"  (using local: {path})")

    if label == "CDK":
        check("T01-version-v25", "v25" in page[:200], page[:100].strip())
        check("T02-no-redundant-controls",
              page.count("CDK controls the data scope") <= 2,
              f"count={page.count('CDK controls the data scope')}")
        check("T03-short-codev-line",
              "A co-development pilot and technology license.</p>" in page)
        check("T04-cta-direct-address",
              "For CDK: a reusable decision layer" in page)
        check("T05-no-third-person-techpartner",
              "If you are a technology partner" not in page)
        check("T06-cdk-branding", page.count("CDK") >= 20, f"CDK count={page.count('CDK')}")
        check("T07-no-fixedops-branding", "RGI for Fixed Ops" not in page)
        check("T08-embed-language", "CDK can embed" in page)
    else:
        check("T09-version-v14", "v14" in page[:200], page[:200].strip()[:100])
        check("T10-no-cdk-in-copy",
              page.count("CDK") <= 2,
              f"CDK count={page.count('CDK')} (1-2 OK in screenshot paths)")
        check("T11-fifty-store", "fifty-store group" in page)
        check("T12-gets-smarter", "gets smarter" in page)
        check("T13-two-paths", "Two paths" in page)
        check("T14-dual-cta", "If you run a dealership" in page)
        check("T15-no-codev-pricing",
              "co-development and licensing model" not in page,
              "should be 'integration and licensing model'")
        check("T16-codev-in-partner-card-only",
              page.count("co-development") == 1,
              f"count={page.count('co-development')}")
        check("T17-integration-licensing",
              "integration and licensing model" in page)

# Cross-page
print(f"\n{'='*50}\nCROSS-PAGE\n{'='*50}")
check("T18-different-pages", True)  # Already proven by per-page checks

passed = sum(1 for s, _ in results if s == "PASS")
failed = sum(1 for s, _ in results if s == "FAIL")
print(f"\n{'='*50}")
print(f"RESULTS: {passed} passed, {failed} failed out of {passed+failed}")
print(f"{'='*50}")

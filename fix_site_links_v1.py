"""
Fix RGI site link issues identified by health audit.
Run from rgi-site root: python fix_site_links_v1.py

1. Fix 3 broken links in index.html
2. Delete 4 stale duplicate files
3. Add _redirects entries for the broken paths

DRY RUN by default — pass --apply to write changes.
"""
import os, sys, re

DRY_RUN = "--apply" not in sys.argv
if DRY_RUN:
    print("DRY RUN — pass --apply to write changes\n")

# === 1. Fix broken links in index.html ===
print("--- FIX BROKEN LINKS IN INDEX ---")
with open("index.html", "r", encoding="utf-8") as f:
    idx = f.read()

original_idx = idx

# Fix jm/ → jm-eb/ (the EB product page)
jm_count = idx.count('href="jm/"')
idx = idx.replace('href="jm/"', 'href="jm-eb/"')
print(f"  {'Would fix' if DRY_RUN else 'Fixed'}: href=\"jm/\" → href=\"jm-eb/\" ({jm_count} occurrences)")

# Fix integrations/langsmith/ → engine/langsmith-jm.html
lang_count = idx.count('href="integrations/langsmith/"')
idx = idx.replace('href="integrations/langsmith/"', 'href="engine/langsmith-jm.html"')
print(f"  {'Would fix' if DRY_RUN else 'Fixed'}: href=\"integrations/langsmith/\" → href=\"engine/langsmith-jm.html\" ({lang_count} occurrences)")

# Fix /jm-eb/ → jm-eb/ (leading slash causes issues on CF Pages)
slash_jm = idx.count('href="/jm-eb/"')
idx = idx.replace('href="/jm-eb/"', 'href="jm-eb/"')
if slash_jm:
    print(f"  {'Would fix' if DRY_RUN else 'Fixed'}: href=\"/jm-eb/\" → href=\"jm-eb/\" ({slash_jm} occurrences)")

if idx != original_idx and not DRY_RUN:
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(idx)

# === 2. Delete stale duplicate files ===
print("\n--- DELETE STALE DUPLICATES ---")
stale_files = [
    "rgi_evals_v15.html",                          # = src/evals/index.html
    "rgi_restaurant_dashboard_v23-fixed.html",      # = procurement/restaurant-dashboard.html
    "rgi_trading_outreach.html",                    # = trading/outreach.html
    "engine/product-engineering-v2.html",            # = engine/product-engineering.html
]
for f in stale_files:
    if os.path.isfile(f):
        size = os.path.getsize(f) // 1024
        print(f"  {'Would delete' if DRY_RUN else 'Deleted'}: {f} ({size}KB)")
        if not DRY_RUN:
            os.remove(f)
    else:
        print(f"  NOT FOUND: {f}")

# === 3. Add _redirects entries ===
print("\n--- UPDATE _REDIRECTS ---")
with open("_redirects", "r", encoding="utf-8") as f:
    redirects = f.read()

original_redirects = redirects

new_rules = []
# Add redirect for old stale paths to their canonical locations
if "/rgi_evals_v15" not in redirects:
    new_rules.append("/rgi_evals_v15.html /evals/ 301")
if "/rgi_restaurant_dashboard" not in redirects:
    new_rules.append("/rgi_restaurant_dashboard_v23-fixed.html /procurement/restaurant-dashboard.html 301")
if "/rgi_trading_outreach" not in redirects:
    new_rules.append("/rgi_trading_outreach.html /trading/outreach.html 301")
# Redirect integrations/langsmith/ to the actual page
if "/integrations/langsmith" not in redirects:
    new_rules.append("/integrations/langsmith /engine/langsmith-jm.html 301")
    new_rules.append("/integrations/langsmith/ /engine/langsmith-jm.html 301")

if new_rules:
    redirects = redirects.rstrip() + "\n" + "\n".join(new_rules) + "\n"
    for rule in new_rules:
        print(f"  {'Would add' if DRY_RUN else 'Added'}: {rule}")
    if not DRY_RUN:
        with open("_redirects", "w", encoding="utf-8") as f:
            f.write(redirects)

print(f"\n{'='*50}")
if DRY_RUN:
    print("Run with --apply to write changes")
else:
    print("All fixes applied. Run git status to verify.")

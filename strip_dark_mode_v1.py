"""
Strip dark mode CSS from all RGI site HTML pages.
Run from rgi-site root: python strip_dark_mode_v1.py

All 50 pages use the same artifact-design pattern:
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { ... } }
  :root[data-theme="dark"] { ... }

This script removes both blocks and any `color-scheme: dark` declarations,
leaving only the light theme. No toggle buttons exist to remove.

DRY RUN by default — pass --apply to write changes.
"""
import re, os, sys

DRY_RUN = "--apply" not in sys.argv
if DRY_RUN:
    print("DRY RUN — pass --apply to write changes\n")

site_dir = os.getcwd()
changed = 0
skipped = 0
errors = 0

for root, dirs, files in os.walk(site_dir):
    dirs[:] = [d for d in dirs if d not in {".git", "node_modules", "assets"}]
    for fn in files:
        if not fn.endswith(".html"):
            continue
        full = os.path.join(root, fn)
        path = os.path.relpath(full, site_dir).replace("\\", "/")
        
        with open(full, "r", encoding="utf-8") as f:
            original = f.read()
        
        if "prefers-color-scheme: dark" not in original and 'data-theme="dark"' not in original:
            continue
        
        content = original
        
        # 1. Remove @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { ... } }
        # This block can be multi-line with nested braces
        content = re.sub(
            r'@media\s*\(prefers-color-scheme:\s*dark\)\s*\{[^{}]*:root:not\(\[data-theme="light"\]\)\s*\{[^}]*\}[^}]*\}',
            '', content
        )
        
        # 2. Remove :root[data-theme="dark"] { ... }
        content = re.sub(
            r':root\[data-theme="dark"\]\s*\{[^}]*\}',
            '', content
        )
        
        # 3. Remove standalone color-scheme: dark lines
        content = re.sub(r'\s*color-scheme:\s*dark;?', '', content)
        
        # 4. Remove data-theme attribute from any HTML tag
        content = re.sub(r'\s*data-theme="[^"]*"', '', content)
        
        # 5. Remove localStorage theme code if present
        content = re.sub(
            r"try\s*\{[^}]*localStorage[^}]*theme[^}]*\}\s*catch\s*\{[^}]*\}",
            '', content
        )
        
        # 6. Clean up multiple blank lines left behind
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        if content == original:
            skipped += 1
            continue
        
        removed_bytes = len(original) - len(content)
        print(f"  {'WOULD STRIP' if DRY_RUN else 'STRIPPED'}: {path} (-{removed_bytes} bytes)")
        
        if not DRY_RUN:
            with open(full, "w", encoding="utf-8") as f:
                f.write(content)
        
        changed += 1

print(f"\n{'='*50}")
print(f"{'Would change' if DRY_RUN else 'Changed'}: {changed} files")
print(f"Skipped (no match): {skipped}")
if DRY_RUN:
    print(f"\nRun with --apply to write changes")

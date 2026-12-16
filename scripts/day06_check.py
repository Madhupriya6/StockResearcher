import re
from pathlib import Path

files = sorted(Path("data/raw").glob("*_10k.html"))
if not files:
    raise SystemExit("No files in data/raw. Run day06_download.py first.")

for path in files:
    html = path.read_text(encoding="utf-8", errors="ignore")
    print(f"\n{path.name}")
    print(f"  size: {path.stat().st_size:,} bytes")
    print(f"  mentions 'Apple Inc.': {'Apple Inc.' in html}")
    print(f"  mentions 'Form 10-K': {'Form 10-K' in html}")

    # How many times does each Item heading appear? The table of contents repeats them.
    for item in ["Item 1.", "Item 1A.", "Item 7.", "Item 8."]:
        n = len(re.findall(re.escape(item), html))
        print(f"  '{item}' appears {n} times")

    print(f"  page-break markers ('page-break'): {len(re.findall('page-break', html, flags=re.I))}")
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/clean")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

ITEM_RE = re.compile(r"^\s*Item\s+(\d+[A-C]?)\s*[.:]?\s*(.*)$", re.I | re.M)


def html_to_text(html):
    soup = BeautifulSoup(html, "html.parser")

    # 1. Tags with no readable text
    for tag in soup(["script", "style"]):
        tag.decompose()
    # 2. Hidden content, such as the machine-readable header at the top of many filings
    for tag in soup.find_all("ix:header"):
        tag.decompose()
    for tag in soup.find_all(style=re.compile(r"display:\s*none", re.I)):
        tag.decompose()

    text = soup.get_text("\n", strip=True)

    # 3. Whitespace clean-up
    text = text.replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def find_sections(text):
    """Return {item: start offset}. An item appears in the table of contents and again
    at the real section, so pick the occurrence followed by the most text before the
    next heading."""
    hits = [(m.start(), m.group(1).upper(), m.group(2).strip()) for m in ITEM_RE.finditer(text)]
    best = {}
    for k, (pos, item, title) in enumerate(hits):
        nxt = hits[k + 1][0] if k + 1 < len(hits) else len(text)
        span = nxt - pos
        if item not in best or span > best[item][1]:
            best[item] = (pos, span, title)
    return {item: {"offset": v[0], "chars": v[1], "title": v[2]} for item, v in best.items()}


for path in sorted(RAW_DIR.glob("*_10k.html")):
    html = path.read_text(encoding="utf-8", errors="ignore")
    text = html_to_text(html)

    out = CLEAN_DIR / path.name.replace(".html", ".txt")
    out.write_text(text, encoding="utf-8")
    print(f"\n{path.name}: {len(html):,} -> {len(text):,} characters, {text.count(chr(10)):,} lines")
    print("First 300 characters:\n", text[:300].replace("\n", " | "))

    sections = find_sections(text)
    for item in sorted(sections, key=lambda k: sections[k]["offset"]):
        s = sections[item]
        print(f"  Item {item:<3} offset {s['offset']:>8,}  {s['chars']:>8,} chars  {s['title'][:50]}")
    (CLEAN_DIR / path.name.replace(".html", "_sections.json")).write_text(
        json.dumps(sections, indent=2), encoding="utf-8")

    # Page-number clues for Day 8
    lines = text.split("\n")
    clues = [(i, l) for i, l in enumerate(lines)
             if re.fullmatch(r"\d{1,3}", l) or re.search(r"Form 10-K\s*\|\s*\d+", l)]
    print(f"  possible page-number lines: {len(clues)}; first few: {clues[:5]}")
    print(f"  'page-break' in raw HTML: {len(re.findall('page-break', html, flags=re.I))}")
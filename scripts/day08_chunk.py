import json
import re
import sys
from itertools import groupby
from pathlib import Path

CLEAN_DIR = Path("data/clean")
OUT_DIR = Path("data/chunks")
OUT_DIR.mkdir(parents=True, exist_ok=True)

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 1000    # characters per chunk
OVERLAP = 150

FOOTER_RE = re.compile(r"Form 10-K\s*\|\s*(\d+)\s*$")
HEADING_RE = re.compile(r"^Item\s+(\d+[A-C]?)\.\s+(\S.*)$", re.I)
BOUNDARY_RE = re.compile(r"^(CONSOLIDATED (STATEMENTS?|BALANCE SHEETS?)|Note \d+\s*[–-])")


def split_long(line, limit):
    """Split a very long line at sentence ends so no piece exceeds `limit` where possible."""
    if len(line) <= limit:
        return [line]
    pieces, cur = [], ""
    for s in re.split(r"(?<=[.!?])\s+", line):
        if cur and len(cur) + 1 + len(s) > limit:
            pieces.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        pieces.append(cur)
    return pieces


def chunk_units(units, limit, overlap):
    chunks, cur, cur_len = [], [], 0
    for u in units:
        ulen = len(u["text"]) + 1
        if cur and u["boundary"]:                 # new statement or note: start fresh, no overlap
            chunks.append(cur)
            cur, cur_len = [], 0
        elif cur and cur_len + ulen > limit:
            chunks.append(cur)
            tail, t = [], 0
            for x in reversed(cur):               # carry the last lines over as overlap
                if t + len(x["text"]) + 1 > overlap:
                    break
                tail.insert(0, x)
                t += len(x["text"]) + 1
            cur, cur_len = tail, t
        cur.append(u)
        cur_len += ulen
    if cur:
        chunks.append(cur)
    return chunks


def process(path):
    company, year = path.stem.split("_")[:2]
    lines = path.read_text(encoding="utf-8").split("\n")

    # Real Item headings: first occurrence of each, with the title on the same line
    headings, seen = {}, set()
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line.strip())
        if m and m.group(1).upper() not in seen:
            seen.add(m.group(1).upper())
            headings[i] = (m.group(1).upper(), m.group(2).strip())

    # Page of each line = number on the next footer at or below it
    page_of, nxt = [None] * len(lines), None
    for i in range(len(lines) - 1, -1, -1):
        m = FOOTER_RE.search(lines[i])
        if m:
            nxt = int(m.group(1))
        page_of[i] = nxt
    known = [p for p in page_of if p is not None]
    last_page = max(known) if known else 0
    page_of = [p if p is not None else last_page for p in page_of]

    # Item of each line, and the units to chunk
    units, item, title = [], "front", ""
    for i, line in enumerate(lines):
        if i in headings:
            item, title = headings[i]
        text = line.strip()
        if not text or (FOOTER_RE.search(text) and len(text) < 80):
            continue                                  # skip blanks and footer lines
        page = 0 if item == "front" else page_of[i]
        lim = LIMIT * 2 if item == "8" else LIMIT
        for k, piece in enumerate(split_long(text, lim)):
            units.append({"item": item, "title": title, "page": page, "text": piece,
                          "boundary": k == 0 and bool(BOUNDARY_RE.match(piece))})

    chunks = []
    for item, group in groupby(units, key=lambda u: u["item"]):
        group = list(group)
        lim = LIMIT * 2 if item == "8" else LIMIT
        for n, cu in enumerate(chunk_units(group, lim, OVERLAP)):
            pages = [u["page"] for u in cu]
            chunks.append({
                "id": f"{company}_{year}_{item}_{n:03d}",
                "company": company, "year": int(year),
                "item": item, "item_title": cu[0]["title"],
                "page_start": min(pages), "page_end": max(pages),
                "chunk_index": n,
                "text": "\n".join(u["text"] for u in cu),
            })
    return chunks


for path in sorted(CLEAN_DIR.glob("*_10k.txt")):
    chunks = process(path)
    out = OUT_DIR / f"{path.stem}_chunks_{LIMIT}.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    print(f"\n{path.name}: {len(chunks)} chunks (limit {LIMIT}) -> {out}")
    lengths = [len(c["text"]) for c in chunks]
    print(f"  average {sum(lengths) // len(lengths)} chars, longest {max(lengths)}")
    for item, grp in groupby(chunks, key=lambda c: c["item"]):
        grp = list(grp)
        print(f"  Item {item:<6} {len(grp):>4} chunks, pages {grp[0]['page_start']}-{grp[-1]['page_end']}")

    leaked = [c["id"] for c in chunks if any(FOOTER_RE.search(l) for l in c["text"].split("\n"))]
    print("  chunks still containing a footer line:", leaked or "none")

    for label, test in [("first Item 1A chunk", lambda c: c["item"] == "1A"),
                        ("income statement chunk", lambda c: "CONSOLIDATED STATEMENTS OF OPERATIONS" in c["text"])]:
        c = next((c for c in chunks if test(c)), None)
        if c:
            print(f"\n  [{label}] {c['id']} Item {c['item']} pages {c['page_start']}-{c['page_end']}")
            print("   ", c["text"][:500].replace("\n", " | "))
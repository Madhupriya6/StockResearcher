import re
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

FILINGS_DIR = Path("data/filings")
CHROMA_PATH = "data/chroma"
COLLECTION = "filings"
CHUNK_SIZE = 800      # characters per chunk
OVERLAP = 150         # characters shared between neighbouring chunks

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(COLLECTION)


def chunk_text(text, size=CHUNK_SIZE, overlap=OVERLAP):
    """Split text into overlapping pieces of roughly `size` characters."""
    chunks, start = [], 0
    while start < len(text):
        piece = text[start:start + size].strip()
        if piece:
            chunks.append((start, piece))
        start += size - overlap
    return chunks


def section_at(text, position):
    """Name of the last 'Item ...' heading before `position`, else 'unknown'."""
    found = "unknown"
    for m in re.finditer(r"^\s*(Item\s+\d+[A-C]?\.[^\n]{0,60})", text, flags=re.M | re.I):
        if m.start() <= position:
            found = m.group(1).strip()
        else:
            break
    return found


files = sorted(FILINGS_DIR.glob("*.txt"))
if not files:
    raise SystemExit(f"No .txt files in {FILINGS_DIR}. Add some filings first.")

total = 0
for path in files:
    company, _, year = path.stem.rpartition("_")      # apple_2025 -> apple, 2025
    text = path.read_text(encoding="utf-8", errors="ignore")
    pieces = chunk_text(text)

    ids = [f"{path.stem}-{i}" for i in range(len(pieces))]
    documents = [p for _, p in pieces]
    metadatas = [
        {"company": company, "year": int(year) if year.isdigit() else 0,
         "section": section_at(text, pos), "source": path.name}
        for pos, _ in pieces
    ]
    embeddings = model.encode(documents, normalize_embeddings=True).tolist()

    collection.upsert(ids=ids, documents=documents,
                      embeddings=embeddings, metadatas=metadatas)
    print(f"{path.name}: {len(pieces)} chunks")
    total += len(pieces)

print(f"\nDone. {total} chunks indexed; collection now holds {collection.count()} items.")
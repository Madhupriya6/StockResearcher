import json
import os
import sys
from collections import Counter

import psycopg
from dotenv import load_dotenv
from pgvector import Vector
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()
DSN = os.environ["DATABASE_URL"]
MODEL_NAME = "all-MiniLM-L6-v2"  # same as setup script

path = sys.argv[1] if len(sys.argv) > 1 else "data/chunks/apple_2026_10k_chunks_1000.jsonl"
with open(path, encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f if line.strip()]
print(f"{len(chunks)} chunks read from {path}")

model = SentenceTransformer(MODEL_NAME)
embeddings = model.encode(
    [c["text"] for c in chunks],
    batch_size=32,
    normalize_embeddings=True,
    show_progress_bar=True,
)

SQL = """
INSERT INTO chunks (id, company, year, item, item_title, page_start, page_end,
                    chunk_index, text, embedding)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (id) DO UPDATE SET
    company = EXCLUDED.company, year = EXCLUDED.year, item = EXCLUDED.item,
    item_title = EXCLUDED.item_title, page_start = EXCLUDED.page_start,
    page_end = EXCLUDED.page_end, chunk_index = EXCLUDED.chunk_index,
    text = EXCLUDED.text, embedding = EXCLUDED.embedding
"""

with psycopg.connect(DSN) as conn:
    register_vector(conn)
    with conn.cursor() as cur:
        for c, emb in zip(chunks, embeddings):
            cur.execute(SQL, (
                c["id"], c["company"], c["year"], c["item"], c["item_title"],
                c["page_start"], c["page_end"], c["chunk_index"], c["text"],
                Vector(emb),
            ))
    conn.commit()
    total = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]

print("chunks per item in file:", dict(Counter(c["item"] for c in chunks)))
print("rows in table:", total)
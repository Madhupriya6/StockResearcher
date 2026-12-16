import os

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()
DSN = os.environ["DATABASE_URL"]
MODEL_NAME = "all-MiniLM-L6-v2"  # must match the model name in day05_index.py

model = SentenceTransformer(MODEL_NAME)
dim = len(model.encode(["dimension probe"])[0])
print("embedding dimension:", dim)

with psycopg.connect(DSN, autocommit=True) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS chunks (
            id          text PRIMARY KEY,
            company     text,
            year        int,
            item        text,
            item_title  text,
            page_start  int,
            page_end    int,
            chunk_index int,
            text        text,
            embedding   vector({dim})
        )
    """)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw "
        "ON chunks USING hnsw (embedding vector_cosine_ops)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS chunks_company_year ON chunks (company, year)"
    )

print("table and indexes ready")
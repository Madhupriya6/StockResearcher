import argparse
import os

import psycopg
from dotenv import load_dotenv
from pgvector import Vector
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()
DSN = os.environ["DATABASE_URL"]
MODEL_NAME = "all-MiniLM-L6-v2"  # same as Day 9


def search(conn, model, question, k=5, company=None, year=None, item=None):
    q = model.encode([question], normalize_embeddings=True)[0]
    where, params = [], {"q": Vector(q), "k": k}
    if company:
        where.append("company = %(company)s")
        params["company"] = company
    if year:
        where.append("year = %(year)s")
        params["year"] = year
    if item:
        where.append("item = %(item)s")
        params["item"] = item
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    sql = f"""
        SELECT id, item, item_title, page_start, page_end, text,
               embedding <=> %(q)s AS distance
        FROM chunks
        {where_sql}
        ORDER BY embedding <=> %(q)s
        LIMIT %(k)s
    """
    return conn.execute(sql, params).fetchall()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--company")
    ap.add_argument("--year", type=int)
    ap.add_argument("--item")
    args = ap.parse_args()

    model = SentenceTransformer(MODEL_NAME)
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        rows = search(conn, model, args.question, args.k,
                      args.company, args.year, args.item)

    for rank, (cid, item, title, p0, p1, text, dist) in enumerate(rows, 1):
        print(f"\n#{rank}  similarity={1 - dist:.3f}  item {item}  pages {p0}-{p1}")
        print(f"    {cid}  ({title})")
        print("    " + text[:300].replace("\n", " ") + "...")
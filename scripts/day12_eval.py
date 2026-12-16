import argparse
import csv
import json
import os

import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

from scripts.day10_search import DSN, MODEL_NAME, search


def norm(s):
    return " ".join(s.lower().split())


ap = argparse.ArgumentParser()
ap.add_argument("--file", default="data/eval/apple_questions.jsonl")
ap.add_argument("--out", default="data/eval/apple_results.csv")
ap.add_argument("--k", type=int, default=10)
args = ap.parse_args()

with open(args.file, encoding="utf-8") as f:
    questions = [json.loads(line) for line in f if line.strip()]

model = SentenceTransformer(MODEL_NAME)
results = []
with psycopg.connect(DSN) as conn:
    register_vector(conn)
    for q in questions:
        rows = search(conn, model, q["question"], args.k)
        phrase = norm(q["phrase"]) if q.get("phrase") else None
        rank = None
        if phrase:
            for i, r in enumerate(rows, 1):
                if phrase in norm(r[5]):
                    rank = i
                    break
        top = rows[0]
        results.append({
            "id": q["id"],
            "question": q["question"],
            "answerable": q["answerable"],
            "rank": rank if rank else "",
            "top_similarity": round(1 - top[6], 3),
            "top_item": top[1],
            "top_pages": f"{top[3]}-{top[4]}",
            "top_text": top[5][:400].replace("\n", " ")
        })

os.makedirs(os.path.dirname(args.out), exist_ok=True)
with open(args.out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
    w.writeheader()
    w.writerows(results)

ans = [r for r in results if r["answerable"]]
unans = [r for r in results if not r["answerable"]]
print(f"\nanswerable questions: {len(ans)}")
for k in (1, 3, 5, 10):
    hits = sum(1 for r in ans if r["rank"] != "" and r["rank"] <= k)
    print(f"  hit@{k}: {hits}/{len(ans)}")

if ans:
    print("avg top similarity, answerable:  ",
          round(sum(r["top_similarity"] for r in ans) / len(ans), 3))
if unans:
    print("avg top similarity, unanswerable:",
          round(sum(r["top_similarity"] for r in unans) / len(unans), 3))

print("\nmisses (no hit in top", args.k, "):")
for r in ans:
    if r["rank"] == "":
        print(f"  #{r['id']} {r['question']}  -> top was item {r['top_item']} pages {r['top_pages']}")
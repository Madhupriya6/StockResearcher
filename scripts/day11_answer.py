import argparse

import anthropic
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from src.prompts import SYSTEM_PROMPT

from scripts.day10_search import DSN, MODEL_NAME, search

load_dotenv()
CLAUDE_MODEL = "claude-haiku-5-5"


class Citation(BaseModel):
    source: int   # passage number, e.g. 2 for [2]
    quote: str    # verbatim text copied from that passage


class Answer(BaseModel):
    found: bool
    answer: str
    citations: list[Citation]




def norm(s):
    return " ".join(s.split())


def build_context(rows):
    parts = []
    for i, (cid, item, title, p0, p1, text, dist) in enumerate(rows, 1):
        parts.append(f"[{i}] Item {item} ({title}), pages {p0}-{p1}\n{text}")
    return "\n\n".join(parts)


def answer_question(client, conn, embed_model, question, k=5, item=None):
    rows = search(conn, embed_model, question, k, item=item)
    prompt = f"Passages:\n\n{build_context(rows)}\n\nQuestion: {question}"
    resp = client.messages.parse(
        model=CLAUDE_MODEL,
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
        output_format=Answer,
    )
    return rows, resp.parsed_output


def verify(rows, ans):
    results = []
    for c in ans.citations:
        if not 1 <= c.source <= len(rows):
            results.append((c, False, "no such passage"))
        elif norm(c.quote) in norm(rows[c.source - 1][5]):
            results.append((c, True, "quote found"))
        else:
            results.append((c, False, "quote NOT in passage"))
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--item")
    args = ap.parse_args()

    client = anthropic.Anthropic()
    embed_model = SentenceTransformer(MODEL_NAME)
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        rows, ans = answer_question(client, conn, embed_model,
                                    args.question, args.k, args.item)

    if ans is None:
        raise SystemExit("No parsed answer (check stop_reason / max_tokens).")

    print(f"\nfound: {ans.found}\n\n{ans.answer}\n")
    for c, ok, why in verify(rows, ans):
        _, item, _, p0, p1, _, _ = rows[c.source - 1] if 1 <= c.source <= len(rows) else (0,) * 7
        mark = "OK " if ok else "BAD"
        print(f"{mark} [{c.source}] item {item} pages {p0}-{p1}: \"{c.quote[:120]}\"  ({why})")
    print("\npassages used:")
    for i, r in enumerate(rows, 1):
        print(f"  [{i}] item {r[1]} pages {r[3]}-{r[4]}  similarity={1 - r[6]:.3f}")
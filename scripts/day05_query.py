import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="data/chroma")
collection = client.get_collection("filings")


def search(question, company=None, n=5):
    emb = model.encode([question], normalize_embeddings=True).tolist()
    kwargs = {"query_embeddings": emb, "n_results": n}
    if company:
        kwargs["where"] = {"company": company}
    res = collection.query(**kwargs)

    label = f" [filter: company={company}]" if company else ""
    print(f"\nQ: {question}{label}")
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        snippet = " ".join(doc.split())[:160]
        print(f"  dist={dist:.3f}  {meta['company']} {meta['year']}  {meta['section']}")
        print(f"      {snippet}...")


questions = [
    "What are the biggest risks to the business?",
    "How did revenue change compared with last year?",
    "What does the company say about competition?",
    "What legal or regulatory issues does the company face?",
    "How much cash does the company have?",
]

for q in questions:
    search(q)                      # across all companies

# Same question, filtered to one company, to compare:
search("What are the biggest risks to the business?", company="apple")
search("What are the biggest risks to the business?", company="microsoft")
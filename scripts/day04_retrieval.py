from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

# The "documents": 10 sentences taken from the Northwind excerpt
sentences = [
    "Total revenue was $4,820 million in fiscal 2025, compared with $4,310 million in fiscal 2024.",
    "Cost of revenue was $2,950 million in fiscal 2025.",
    "Operating income was $610 million in fiscal 2025.",
    "Net income was $455 million in fiscal 2025, compared with $398 million in fiscal 2024.",
    "We depend on a limited number of suppliers for key components.",
    "A disruption in supply could delay production and reduce our revenue.",
    "Our results are sensitive to changes in consumer spending, which may decline during an economic downturn.",
    "We face intense competition, and new entrants may force us to lower prices.",
    "We are subject to data privacy laws in several countries.",
    "Violations of privacy laws could result in fines and damage to our reputation.",
]

# The "queries": 5 questions a user might ask
queries = [
    "How much money did the company make in profit?",     # should match net income
    "What happens if suppliers have problems?",           # supplier sentences
    "Is the company worried about rivals?",               # competition
    "What are the legal risks around customer data?",     # privacy sentences
    "What was revenue in fiscal 2023?",                   # NOT in the text: a trap
]

doc_emb = model.encode(sentences)
query_emb = model.encode(queries)
sims = model.similarity(query_emb, doc_emb)   # rows = queries, columns = sentences

for qi, q in enumerate(queries):
    ranked = sorted(
        ((float(sims[qi][di]), sentences[di]) for di in range(len(sentences))),
        reverse=True,
    )
    print(f"\nQUERY: {q}")
    for score, s in ranked[:3]:
        print(f"   {score:.2f}  {s}")
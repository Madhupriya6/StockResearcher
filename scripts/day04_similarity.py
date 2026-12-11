from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

questions = [
    "What drove revenue growth?",
    "Why did sales increase this year?",
    "How much cash does the company hold?",
    "What is the company's cash balance?",
    "What are the main litigation risks?",
    "Are there any pending lawsuits?",
    "Who are the company's largest customers?",
    "What does the company depend on suppliers for?",
    "How did operating expenses change?",
    "What is the dividend policy?",
]

embeddings = model.encode(questions)

sims = model.similarity(embeddings, embeddings)   # a 10x10 matrix of scores
for i, q in enumerate(questions):
    scores = [(float(sims[i][j]), questions[j]) for j in range(len(questions)) if j != i]
    scores.sort(reverse=True)
    print(f"\n{q}")
    for s, other in scores[:3]:
        print(f"   {s:.2f}  {other}")
        
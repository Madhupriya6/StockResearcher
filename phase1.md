# Phase 1 — API fundamentals

## What I built

I wrote scripts to count tokens, ask single- and multi-turn questions, and extract structured facts from a fictional 10-K excerpt.

## Key concepts

The API is stateless, so I resend the conversation history when a follow-up depends on an earlier answer. I use a Pydantic schema to give the extracted facts a predictable shape.

No relation of token size with input size - 
Day01 script shows:

sentence: 50 ÷ 25 = 2.0 characters per token
paragraph: 612 ÷ 206 = about 3.0
section: 1,846 ÷ 576 = about 3.2
random: 8005 / 2789 = about 2.9

Day02_basic:

multi-turn coversation
API doesnt remember anything, hence history gets built over time and sent with every new prompt
For the third message, the llm doesnt understand what I am asking, because it doesnt have the memory.
The first SYSTEM command is a bit linient, hence for the second question, although I didnt provide any text, it still tried to help by answering from memory.
The second SYSTEM command is stict, hence it prints "no text" and it doesnt answer from memory.

## Mistakes and fixes

Reading `response.content[0].text` can fail when the first block is a `ThinkingBlock`. I filter for text blocks before reading `.text`. If structured output hits `max_tokens`, the script retries with a larger output budget.

day04_similarity.py
torch has no Intel Mac wheels beyond 2.2.2, so I pinned torch==2.2.2 and numpy<2."
Command I ran: uv add "torch==2.2.2" "numpy<2" sentence-transformers

day04_retrieval.py:
It explores retrieval. Retrieval helps when input / source data is huge. We cant provide it everytime in the context window.
So we make llm refer to the knowldege doc which is the input and then let llm retrieve best match for user query from that data.
AFter retrieval we can let llm modify the answer and also print the actual sentence which it retrieved.

## Intel Mac dependency fix (torch, transformers, onnxruntime, bcrypt)

**Problem.** On an Intel Mac (`macosx_x86_64`), `uv add sentence-transformers` and
`uv add chromadb` failed because the newest releases of several packages no longer
publish installers (wheels) for Intel Macs. uv resolves to the newest versions by
default, so it picked ones that cannot be installed here.

**What failed, in order**
1. `torch 2.15.0` had no Intel Mac wheel. PyTorch stopped publishing Intel Mac builds after 2.2.2.
2. With `torch 2.2.2`, the newest `transformers` required PyTorch >= 2.6, so it disabled PyTorch and
   `sentence_transformers` crashed on import (`NameError: name 'nn' is not defined`).
3. `onnxruntime 1.32.0` (needed by Chroma) had no Intel Mac wheel.
4. With an older Chroma, `bcrypt 5.1.0` tried to build from source and failed because it needs Rust.

**Fix: pin older versions that still support Intel Macs**
```bash
uv add "torch==2.2.2" "numpy<2" sentence-transformers
uv add "transformers<4.50" "sentence-transformers<4"
uv add "onnxruntime<1.20" "bcrypt<5" chromadb
```
`numpy<2` is needed because torch 2.2.x was built against NumPy 1.

**How I diagnosed it**
- Read the uv error: it names the package, and the platform tag in the hint shows the machine is Intel.
- Followed the chain: each fix exposed the next package with the same problem.
- Checked that the original script was fine and the failures came from the environment.

**Takeaways**
- uv picks the newest versions, and the newest are not always installable on every platform.
- Pin the oldest constraint that works, and record the pins in `pyproject.toml` / `uv.lock`.
- This only affects local development on an Intel Mac. Docker runs Linux, where the newest versions install normally, so the Phase 1 container will not need these pins.

**Installed versions** (from `uv.lock`): torch ___, transformers ___, sentence-transformers ___, onnxruntime ___, bcrypt ___, chromadb ___.

### day05:
**Goal.** Turn raw filing text into a searchable collection stored on disk, so a question can
retrieve the most relevant passages later.

**What the script does**
1. Reads each `data/filings/<company>_<year>.txt` file (Apple and Microsoft 10-K excerpts).
   Company and year come from the file name.
2. **Chunks** the text with plain Python: 800-character pieces that overlap by 150 characters,
   so a sentence cut at a boundary still appears whole in a neighbouring chunk.
3. Attaches **metadata** to each chunk: company, year, the nearest "Item ..." heading as a rough
   section name, and the source file name.
4. **Embeds** each chunk with a local model (`all-MiniLM-L6-v2` via sentence-transformers,
   normalized vectors).
5. **Upserts** chunk text, embeddings and metadata into a persistent Chroma collection at
   `data/chroma`. Deterministic IDs (`<file>-<n>`) make reruns idempotent.

**Result.** apple_2026: 25 chunks, microsoft_2026: 37 chunks, 62 items in the collection.
Rerunning does not add duplicates (verified: count stayed at ___).

**Key ideas**
- A chunk is a slice of a document, made by my own code, not by the embedding model.
  Embeddings of small chunks match specific passages. One embedding of a whole filing would be a
  blurry average.
- Overlap protects sentences at chunk boundaries.
- Metadata enables filtered search (for example only one company), which helps with things
  embeddings handle poorly, such as company names and years.
- `upsert` with stable IDs makes indexing safe to rerun.

## Day 5: Querying the index (`scripts/day05_query.py`)

**Goal.** Retrieve the filing passages most relevant to a question from the Chroma collection,
with and without a metadata filter.

**What the script does**
1. Loads the same embedding model used for indexing (`all-MiniLM-L6-v2`) and opens the persistent
   Chroma collection at `data/chroma`.
2. `search(question, company=None, n=5)`: embeds the question (normalized), calls
   `collection.query(query_embeddings=..., n_results=n)`, and prints each hit's distance,
   company, year, section and the first 160 characters of the chunk.
3. Runs five questions across all companies (risks, revenue change, competition,
   legal/regulatory issues, cash).
4. Repeats the risks question with `where={"company": "apple"}` and `"microsoft"` to show how a
   metadata filter changes the results.

**Key ideas**
- Retrieval compares the question's embedding with stored chunk embeddings. No LLM writes anything here.
- `dist` is a distance: smaller means closer. With normalized vectors it ranks the same as cosine similarity.
- The question must be embedded with the same model that embedded the chunks.
- A `where` filter restricts the search to chunks with matching metadata, which fixes cases where
  embeddings cannot tell companies or years apart.
- Search always returns its nearest chunks, even when none answers the question. It cannot say
  "not found" on its own, so the LLM step still needs a "not stated" rule and the quote verifier.

**What I observed** (fill in after running)
- Questions that worked well: ___
- Questions that returned weak or wrong top results: ___ (likely numbers and tables, such as revenue and cash)
- Effect of the company filter: ___
- Share of chunks labelled "unknown" section: ___

**Next steps / improvements**
- Try different `CHUNK_SIZE` values and compare retrieval quality.
- Build a small hand-labelled set of questions with known answer chunks, to measure retrieval
  instead of judging by eye. This seeds the evaluation framework.
- Pass the retrieved chunks to Claude with the Day 3 prompt and verify its quotes (RAG).

**Interview angle.** Retrieval versus generation, why the same embedding model is used for both
sides, what metadata filtering buys, and why vector search alone cannot prove an answer is absent.

At the end of phase1:

Confirm you can explain tokens and context windows, stateless API calls with history, structured output plus quote verification, similarity search and its failures, and persisting and filtering in Chroma.
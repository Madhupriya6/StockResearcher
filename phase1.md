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

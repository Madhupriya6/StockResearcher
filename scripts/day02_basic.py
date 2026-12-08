from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()          # reads ANTHROPIC_API_KEY
MODEL = "claude-haiku-5-5"    # confirm the current model name in the docs

SYSTEM = "You are a careful financial analyst. Use only the text provided."
#SYSTEM = """Answer only from the text in the user's message. If that text is missing or
doesn't contain the answer, reply exactly: "The provided text does not say."
Do not use outside knowledge."""
def get_text(response):
    return "".join(b.text for b in response.content if b.type == "text")
# 1. One question
r = client.messages.create(
    model=MODEL,
    max_tokens=2000,
    system=SYSTEM,
    messages=[{"role": "user", "content": "In two sentences, what is a 10-K?"}],
)
print(get_text(r))  # "A 10-K is an annual report filed by public companies with the SEC. It provides a comprehensive overview of the company's financial performance, risks, and operations."
print("stop_reason:", r.stop_reason, "| usage:", r.usage)

print("**********************")

# 2. Multi-turn: YOU keep the history and resend it
history = [{"role": "user", "content": "Name one section of a 10-K."}]
r = client.messages.create(model=MODEL, max_tokens=2000, system=SYSTEM, messages=history)
history.append({"role": "assistant", "content": get_text(r)})

history.append({"role": "user", "content": "What kind of information does that section contain?"})
r = client.messages.create(model=MODEL, max_tokens=2000, system=SYSTEM, messages=history)
print(get_text(r))  # "that section" only makes sense because you resent the history

print("**********************")

r = client.messages.create(
    model=MODEL,
    max_tokens=2000,
    system=SYSTEM,
    messages=[{"role": "user", "content": "summarize the previous answer"}],
)
print(get_text(r))

print("stop_reason:", r.stop_reason, "| usage:", r.usage)
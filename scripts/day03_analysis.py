from dotenv import load_dotenv
from anthropic import Anthropic
from pydantic import BaseModel
from src.prompts import SYSTEM_PROMPT

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"   # use the same model name that worked in day02_basic.py

class Quote(BaseModel):
    claim: str            # the fact, e.g. "Revenue was $4,820 million"
    verbatim_text: str    # the exact words copied from the filing

class FilingFacts(BaseModel):
    company: str
    fiscal_year: str
    revenue: str
    net_income: str
    risk_factors: list[str]
    evidence: list[Quote]


excerpt = """FICTIONAL SAMPLE FOR TESTING ONLY. Not a real filing.

Northwind Gadgets, Inc.
Annual Report on Form 10-K for the fiscal year ended December 31, 2025

Consolidated Statements of Operations (in millions, except per-share data)
Total revenue: $4,820 million in fiscal 2025, compared with $4,310 million in fiscal 2024.
Cost of revenue: $2,950 million in fiscal 2025.
Operating income: $610 million in fiscal 2025.
Net income: $455 million in fiscal 2025, compared with $398 million in fiscal 2024.

Item 1A. Risk Factors
We depend on a limited number of suppliers for key components. A disruption in supply
could delay production and reduce our revenue.
Our results are sensitive to changes in consumer spending, which may decline during
an economic downturn.
We face intense competition, and new entrants may force us to lower prices.
We are subject to data privacy laws in several countries, and violations could result
in fines and damage to our reputation.
"""
SYSTEM = SYSTEM_PROMPT

def extract(max_tokens=3000):
    return client.messages.parse(
        model=MODEL,
        max_tokens=max_tokens,
        system=SYSTEM,
        messages=[
            {"role": "user", "content": f"Extract the key facts:\n\n{excerpt}"}
        ],
        output_format=FilingFacts
    )

def verify(facts, source):
    """Return the evidence items whose quote is NOT found in the source text."""
    bad = []
    for q in facts.evidence:
        if q.verbatim_text not in source:
            bad.append(q)
    return bad

r = extract()
if r.stop_reason == "max_tokens":    # reply was cut off, so the JSON may be incomplete
    r = extract(max_tokens=6000)



facts = r.parsed_output
print("stop_reason:", r.stop_reason)
print(facts)

bad = verify(facts, excerpt)
print(f"\n{len(facts.evidence) - len(bad)} of {len(facts.evidence)} quotes verified")
for q in bad:
    print("NOT FOUND IN SOURCE:", q.verbatim_text)

### fake fact test
fake = Quote(claim="Revenue was $9,999 million", verbatim_text="Total revenue: $9,999 million in fiscal 2025.")
facts.evidence.append(fake)
print("************* fake test o/p ***************")
fake_bad = verify(facts, excerpt)  # should list the fake quote
for q in fake_bad:
    print("FAKE FACT:", q.verbatim_text)

print("***** out of scope  question ********")
def extract_new(max_tokens=3000):
    return client.messages.parse(
        model=MODEL,
        max_tokens=max_tokens,
        system=SYSTEM,
        messages=[
            {"role": "user", "content": f"What was revenue in fiscal 2023?\n\n{excerpt}"}
        ],
        output_format=FilingFacts
    )

r = extract_new()
facts_new = r.parsed_output
print(facts_new)
bad = verify(facts_new, excerpt)
print(f"\n{len(facts_new.evidence) - len(bad)} of {len(facts_new.evidence)} quotes verified")
for q in bad:
    print("NOT FOUND IN SOURCE:", q.verbatim_text)
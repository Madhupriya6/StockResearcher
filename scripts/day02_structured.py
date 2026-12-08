from dotenv import load_dotenv
from anthropic import Anthropic
from pydantic import BaseModel

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"   # use the same model name that worked in day02_basic.py


class FilingFacts(BaseModel):
    company: str
    fiscal_year: str
    revenue: str
    net_income: str
    risk_factors: list[str]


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
def extract(max_tokens=3000):
    return client.messages.parse(
        model=MODEL,
        max_tokens=max_tokens,
        system=(
            "You are a careful financial analyst. Use only the text provided. "
            "If a value is not in the text, write 'not stated'."
        ),
        messages=[
            {"role": "user", "content": f"Extract the key facts:\n\n{excerpt}"}
        ],
        output_format=FilingFacts,
    )


r = extract()
if r.stop_reason == "max_tokens":    # reply was cut off, so the JSON may be incomplete
    r = extract(max_tokens=6000)

print("stop_reason:", r.stop_reason)
print(r.parsed_output)               # a FilingFacts object
print(r.parsed_output.risk_factors)
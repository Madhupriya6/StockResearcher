import time
from pathlib import Path

import requests

HEADERS = {"User-Agent": "Your Name your.email@example.com"}   # use your real details
TICKER = "AAPL"
COMPANY = "apple"
OUT_DIR = Path("data/raw")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get(url):
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    time.sleep(0.2)                      # stay far below 10 requests per second
    return resp


# 1. Ticker -> CIK
tickers = get("https://www.sec.gov/files/company_tickers.json").json()
cik = next((int(r["cik_str"]) for r in tickers.values() if r["ticker"].upper() == TICKER), None)
if cik is None:
    raise SystemExit(f"Ticker {TICKER} not found")
print("CIK:", cik)

# 2. Filing history (CIK padded to 10 digits)
sub = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
recent = sub["filings"]["recent"]
print("Columns:", list(recent.keys()))   # check these names against my code

# 3. First 10-K in the list
idx = next((i for i, form in enumerate(recent["form"]) if form == "10-K"), None)
if idx is None:
    raise SystemExit("No 10-K in the recent filings")
accession = recent["accessionNumber"][idx]
document = recent["primaryDocument"][idx]
filed = recent["filingDate"][idx]
period = recent["reportDate"][idx]
print(f"10-K filed {filed}, period {period}, accession {accession}, file {document}")

# 4. Build the URL and download once
url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{document}"
out = OUT_DIR / f"{COMPANY}_{period[:4]}_10k.html"
print("URL:", url)

if out.exists():
    print("Already downloaded:", out)
else:
    out.write_bytes(get(url).content)
    print("Saved:", out, f"({out.stat().st_size:,} bytes)")
# Amber Bid Leveling Agent

A vertical agent for Amber (Kaya AI Grand Challenge, Track 03). It reads vendor bids, puts them on a common scope, flags risks, and recommends an award. Every finding carries a source, and anything uncertain is sent to a human.

**Division:** Students

## What it does
- Reads bid text files or bid tabulation PDFs.
- Lists what each vendor includes and excludes (freight, commissioning, warranty).
- Flags hidden exclusions, official vs unofficial total mismatches, and bids far from the engineer's estimate.
- Recommends the lowest total and tells the user what to check before award.
- Returns structured JSON with `sources`, `confidence` and `needs_human_review`.

## How we keep it trustworthy
- The LLM only reads and extracts. Python code does the checks (arithmetic, lowest bid, percent vs estimate).
- Prompts forbid inventing vendors, prices or numbers. Missing data is reported as missing.
- Confidence is capped at 0.85, and any flag sets `needs_human_review` to true.
- Every answer cites document, page or location.

## Setup
```
git clone https://github.com/lakshayiitj/Amber-procurement-agents.git
cd Amber-procurement-agents
pip install -r requirements.txt
```
Get a free Gemini API key from https://aistudio.google.com/apikey and set it (PowerShell):
```
$env:GEMINI_API_KEY="your-key"
```

## Run
Text bids (fictional switchgear package with a planted hidden exclusion):
```
python run_bid_leveling.py
```
Real public bid tabulation PDFs:
```
python run_pdf_bids.py
```
As an MCP server (tools: `level_bids` for text bids, `level_bid_pdfs` for bid tabulation PDFs):
```
python agents/bid_leveling/server.py
```

## Output format (shared schema in `shared/schema.py`)
```
{ "agent": "bid_leveling", "result": {...}, "sources": [{"document","location","quote"}],
  "confidence": 0.0-1.0, "needs_human_review": true/false, "notes": "...", "model_used": "..." }
```

## Model, cost and speed
- Model: `gemini-3.5-flash-lite` (Google Gemini API).
- Time: about 8 to 15 seconds per run.
- Cost: free tier during development; roughly a few cents or less per run at paid rates (estimate).

## Data
- `data/bids/*.txt`: fictional switchgear bids written by the team (Vendor B hides freight and commissioning costs).
- `data/real_bids/BID3_7Dec.pdf`: City of Ames, 2024/25 Airport Entryway Improvements bid tabulation (public record). Source: <paste link>
- `data/real_bids/BID4_7Dec.pdf`: Lorain County, Chestnut Ridge Rd Resurfacing bid tabulation (public record). Source: <paste link>
- No confidential client data is used.

## Sample results
- `docs/sample_output.json`: switchgear bids.
- `docs/real_bids_output.json`: real PDFs. The agent flagged a 99.00 mismatch between official and unofficial totals for 7L Construction, and bids 28% to 40% below the engineer's estimate in the Ames sheet.

## Team
- Lakshay Kumar, IIT Jodhpur
- vijeta ,IIT Jodhpur


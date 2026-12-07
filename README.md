# Amber Bid Leveling Agent

A vertical agent for Amber (Kaya AI Grand Challenge, Track 03). It reads vendor bids, puts them on a common scope, flags risks, and recommends an award. Every finding carries a source, and anything uncertain is sent to a human.

**Division:** Students

## What it does
- Reads bid text files or bid tabulation PDFs.
- Lists what each vendor includes and excludes (freight, commissioning, warranty).
- Flags hidden exclusions, official vs unofficial total mismatches, and bids far from the engineer's estimate.
- Recommends the lowest total and tells the user what to check before award.
- Returns structured JSON with `sources`, `confidence` and `needs_human_review`.

## Architecture & Pipeline Flow

`Amber-procurement-agents` is designed as a modular, MCP-compatible multi-agent system. A lightweight **Conductor** inspects incoming tender packages and routes them to specialized vertical agents—starting with **Bid Leveling** today, with **Spec Compliance** and **Schedule Risk** next on the roadmap.

```text
Incoming Bids (.pdf / .txt)
       │
       ▼
[ conductor.py ] ──► Auto-detects format & dispatches to specialist agent
       │
       ├──► Text Proposals (.txt) ──► [ level_bids ] ────┐
       │                                                 ├──► [ Deterministic Python Audits ]
       └──► Bid Tabulations (.pdf) ─► [ level_bid_pdfs ] ┘     • Official vs. Unofficial math check
                                                               • Engineer's estimate variance (%)
                                                               • Hidden exclusion detection
                                                                      │
                                                                      ▼
                                                         [ shared/schema.py Output ]
                                                         JSON + Citations + Confidence Cap (≤0.85)


```

### Design Principles
- **Separation of Extraction & Math:** LLMs handle messy document parsing and clause extraction; deterministic Python handles all arithmetic, variance percentages, and L1 ranking so numbers are never hallucinated.
- **Auditability by Default:** Every flag and extracted figure maps back to a document, page/section, and verbatim quote, capping confidence at `0.85` and triggering `needs_human_review: true` whenever anomalies appear.
- **MCP-Ready Tooling:** Specialist agents expose clean Model Context Protocol (MCP) tools (`level_bids`, `level_pdf_bids`) so any upstream orchestrator or IDE agent can invoke them directly.

---

## Repository Structure

```text
Amber-procurement-agents/
├── conductor.py                 # Entry-point router: inspects input folder & dispatches to specialist agents
├── agents/
│   └── bid_leveling/
│       ├── server.py            # MCP server exposing level_bids & level_pdf_bids tools
│       └── pdf_tool.py          # PDF ingestion, extraction & deterministic bid-tab checks
├── shared/
│   └── schema.py                # Unified output contract (result, sources, confidence, human-review flag)
├── data/
│   ├── bids/                    # Sample text proposals with planted scope exclusions (freight/commissioning)
│   └── real_bids/               # Public municipal bid tabulations (City of Ames, Lorain County)
├── docs/
│   ├── sample_output.json       # Verified output on text bids
│   └── real_bids_output.json    # Verified output catching 7L Construction's $99 mismatch & Ames variances
├── run_bid_leveling.py          # Standalone runner for text bid packages
├── run_pdf_bids.py              # Standalone runner for PDF bid tabulations
├── test_bid_leveling.py         # Automated validation & regression tests
└── requirements.txt             # Python dependencies
```

---

## Setup

```bash
git clone https://github.com/lakshayiitj/Amber-procurement-agents.git
cd Amber-procurement-agents
pip install -r requirements.txt
```
Get a free Gemini API key from [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey) and set it:

**Linux / macOS:**
```bash
export GEMINI_API_KEY="your-key"
```

**Windows (PowerShell):**
```powershell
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
- `data/real_bids/BID3_7Dec.pdf`: City of Ames, 2024/25 Airport Entryway Improvements bid tabulation (public record). 
- `data/real_bids/BID4_7Dec.pdf`: Lorain County, Chestnut Ridge Rd Resurfacing bid tabulation (public record). 
- No confidential client data is used.

## Sample results
- `docs/sample_output.json`: switchgear bids.
- `docs/real_bids_output.json`: real PDFs. The agent flagged a 99.00 mismatch between official and unofficial totals for 7L Construction, and bids 28% to 40% below the engineer's estimate in the Ames sheet.

## Team
- Lakshay Kumar, IIT Jodhpur
- Vijeta Rita, IIT Jodhpur


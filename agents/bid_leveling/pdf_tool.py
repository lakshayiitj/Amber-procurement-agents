import os, json, time, pathlib
from google import genai
from google.genai import types
from shared.schema import AgentResult

MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

PROMPT = """You read bid tabulation sheets (PDF) from public bid openings.
Rules:
- Use ONLY what is printed in the PDFs. Never invent bidders, prices or numbers.
- For each PDF return the engineer's estimate and EVERY bidder (all groups, all pages).
- For each bidder return official_total and unofficial_total exactly as printed.
  If the sheet shows only one total, put it in official_total and use null for unofficial_total.
- Give the page number where each total appears.
- If a number is unclear, set needs_human_review to true and explain in notes.
Return ONLY JSON in this shape:
{"result": {"<file name>": {"engineer_estimate": number,
  "bidders": [{"name": str, "official_total": number or null,
               "unofficial_total": number or null, "page": number}]}},
 "sources": [{"document": str, "location": str, "quote": str}],
 "confidence": number between 0 and 1,
 "needs_human_review": bool,
 "notes": str}"""

def add_checks(result):
    for fname, doc in result.items():
        est = doc.get("engineer_estimate")
        flags, best = [], None
        for b in doc.get("bidders", []):
            off, un = b.get("official_total"), b.get("unofficial_total")
            if off is not None and un is not None and abs(off - un) > 0.005:
                flags.append(f"{b['name']}: official total {off:,.2f} differs from "
                             f"unofficial total {un:,.2f} (gap {abs(off - un):,.2f}), page {b.get('page')}")
            total = off if off is not None else un
            b["checked_total"] = total
            if total is None:
                continue
            if est:
                pct = round((total - est) / est * 100, 1)
                b["percent_vs_estimate"] = pct
                if abs(pct) > 25:
                    flags.append(f"{b['name']}: total {total:,.2f} is {pct}% vs engineer's estimate {est:,.2f}")
            if best is None or total < best["checked_total"]:
                best = b
        doc["recommended_bidder"] = best["name"] if best else None
        doc["recommendation_reason"] = "Lowest total (verified by code). Check the flags before award."
        doc["flags"] = flags
    return any(d["flags"] for d in result.values())

def level_pdf_bids(paths):
    parts = []
    for p in paths:
        path = pathlib.Path(p)
        if not path.exists():
            raise ValueError(f"File not found: {p}")
        parts.append(f"FILE NAME: {path.name}")
        parts.append(types.Part.from_bytes(data=path.read_bytes(), mime_type="application/pdf"))
    if not parts:
        raise ValueError("No PDF files given")
    start = time.time()
    last_error = None
    for attempt in range(3):
        try:
            resp = client.models.generate_content(
                model=MODEL, contents=[PROMPT] + parts,
                config={"response_mime_type": "application/json"})
            break
        except Exception as e:
            last_error = e
            time.sleep(15)
    else:
        raise last_error
    data = json.loads(resp.text)
    has_flags = add_checks(data["result"])
    data["agent"] = "bid_leveling"
    data["model_used"] = MODEL
    data["confidence"] = min(float(data.get("confidence", 0.5)), 0.85)
    if has_flags or data["confidence"] < 0.6:
        data["needs_human_review"] = True
    out = AgentResult(**data).model_dump()
    out["run_time_seconds"] = round(time.time() - start, 1)
    return out

import os, json, sys
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
from mcp.server.fastmcp import FastMCP
from google import genai
from shared.schema import AgentResult

mcp = FastMCP("bid-leveling")
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-3.5-flash-lite"

PROMPT = """You are a procurement bid-leveling agent.
Compare the vendor bids below on a common scope.
Rules:
- Use ONLY the text given. Never invent vendors, prices, products or model numbers.
- List each vendor's included items, hidden exclusions and conditions.
- Recommend an award with reasons.
- Cite the source (document name and location) for every finding.
- If information is missing or unclear, set needs_human_review to true.
Return ONLY JSON with keys: result, sources (list of {document, location, quote}),
confidence (0 to 1), needs_human_review (bool), notes.

BIDS:
"""

@mcp.tool()
def level_bids(bids: dict[str, str]) -> dict:
    """bids: mapping of vendor/document name to the bid text."""
    text = "\n\n".join(f"### {name}\n{body}" for name, body in bids.items())
    resp = client.models.generate_content(
        model=MODEL,
        contents=PROMPT + text,
        config={"response_mime_type": "application/json"},
    )
    data = json.loads(resp.text)
    data["agent"] = "bid_leveling"
    data["model_used"] = MODEL
    import re
    hits = []
    for _name, _body in bids.items():
        for _m in re.finditer(r"[^.\n]*(not included|excluded|exclusion|excludes|quoted separately)[^.\n]*\.?", _body, re.I):
            hits.append({"document": _name, "location": "Body", "quote": _m.group(0).strip()})
    if isinstance(data.get("result"), dict):
        data["result"]["exclusions_detected_by_code"] = hits
    data["confidence"] = min(float(data.get("confidence", 0.5)), 0.85)
    if hits:
        data["needs_human_review"] = True
        data["notes"] = (data.get("notes") or "") + " Code found exclusions in the bids; a person must confirm the missing costs."
    if data.get("confidence", 0) < 0.6:
        data["needs_human_review"] = True
    return AgentResult(**data).model_dump()

from agents.bid_leveling.pdf_tool import level_pdf_bids

@mcp.tool()
def level_bid_pdfs(paths: list[str]) -> dict:
    """paths: list of file paths to bid tabulation PDFs. Returns bidders, checks, flags, sources and confidence."""
    return level_pdf_bids(paths)

if __name__ == "__main__":
    mcp.run()



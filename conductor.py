"""Conductor: picks the right specialist agent for the input.
Today it routes to bid_leveling. Spec compliance and schedule risk are planned."""
import sys, json, pathlib
from agents.bid_leveling.server import level_bids
from agents.bid_leveling.pdf_tool import level_pdf_bids

def run(folder):
    folder = pathlib.Path(folder)
    pdfs = sorted(folder.glob("*.pdf"))
    if pdfs:                                   # PDFs found → PDF mode
        return level_pdf_bids([str(p) for p in pdfs])
    texts = {p.name: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.txt"))}
    if texts:                                  # text files → text mode
        return level_bids(texts)
    raise ValueError(f"No .pdf or .txt bids in {folder}")

if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1] if len(sys.argv) > 1 else "data/bids"), indent=2))

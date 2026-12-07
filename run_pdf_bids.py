import json, sys, pathlib
from agents.bid_leveling.pdf_tool import level_pdf_bids

folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data/real_bids")
paths = [str(p) for p in sorted(folder.glob("*.pdf"))]
print(json.dumps(level_pdf_bids(paths), indent=2))

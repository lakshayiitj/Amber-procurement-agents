import json, sys, time, pathlib
from agents.bid_leveling.server import level_bids

folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data/bids")
bids = {p.name: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.txt"))}

start = time.time()
out = level_bids(bids)
out["run_time_seconds"] = round(time.time() - start, 1)
print(json.dumps(out, indent=2))

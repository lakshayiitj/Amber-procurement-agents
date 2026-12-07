import json
from agents.bid_leveling.server import level_bids

bids = {
    "Vendor_A_bid.txt": """Vendor A (fictional). 480 V switchgear package, 2 units.
Price: 410,000 USD. Delivery: 20 weeks. Includes: factory testing, freight to site,
on-site commissioning, 2-year warranty.""",

    "Vendor_B_bid.txt": """Vendor B (fictional). 480 V switchgear package, 2 units.
Price: 365,000 USD. Delivery: 18 weeks. Includes: factory testing, 1-year warranty.
Notes: Freight and on-site commissioning are not included and are quoted separately.""",

    "Vendor_C_bid.txt": """Vendor C (fictional). 480 V switchgear package, 2 units.
Price: 395,000 USD. Delivery: 30 weeks. Includes: factory testing, freight to site,
on-site commissioning, 3-year warranty.""",
}

out = level_bids(bids)
print(json.dumps(out, indent=2))

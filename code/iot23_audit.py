# -*- coding: utf-8 -*-
"""Audit CIC-IoT2023 for beaconing-style C&C-Heartbeat categories (feasibility check)."""
import os, json

base = r"F:\dataset\CIC-IOT2023\CSV\CSV"
cats = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))
beacon_like = [c for c in cats if any(k in c.lower() for k in ["c2", "command", "heartbeat", "beacon", "botnet"])]
res = {"categories": cats, "beacon_like_categories": beacon_like,
       "has_c2_heartbeat": len(beacon_like) > 0}
json.dump(res, open(r"F:\JNCA\work\iot23_audit.json", "w"), indent=1)
print(json.dumps(res, indent=1))

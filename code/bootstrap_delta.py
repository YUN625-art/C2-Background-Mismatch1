# -*- coding: utf-8 -*-
"""Host-cluster paired bootstrap for B0-B1 detection difference per background."""
import json
import numpy as np
from collections import defaultdict

W = r"F:\JNCA\work"
POOLS = {"CTU-13": "ctu", "CTU-SME-11": "ctusme", "CIC-IDS2017": "cicids"}
METHODS = ["fixedLR", "GLRT"]


def per_host(data):
    d = defaultdict(list)
    for host, t in data:
        d[host].append(1.0 if t < 24.0 else 0.0)
    return {h: float(np.mean(v)) for h, v in d.items()}


out = {}
for name, key in POOLS.items():
    j = json.load(open(f"{W}/crossfit_detection_{key}.json", encoding="utf-8"))
    for m in METHODS:
        b0 = per_host(j[f"A_rho20.0_B0"][m]["pos"])
        b1 = per_host(j[f"A_rho20.0_B1"][m]["pos"])
        hosts = sorted(set(b0) & set(b1))
        d = np.array([b0[h] - b1[h] for h in hosts])
        mean_d = float(d.mean())
        rng = np.random.default_rng(0)
        boot = []
        for _ in range(2000):
            idx = rng.integers(0, len(d), len(d))
            boot.append(d[idx].mean())
        lo, hi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
        out[f"{name}_{m}"] = {"dP": round(mean_d, 3), "CI": [round(lo, 3), round(hi, 3)], "hosts": len(hosts)}
        print(name, m, out[f"{name}_{m}"])

json.dump(out, open(f"{W}/bootstrap_delta_results.json", "w"), indent=1)
print("done")

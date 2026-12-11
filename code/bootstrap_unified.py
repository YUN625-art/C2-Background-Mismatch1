# -*- coding: utf-8 -*-
import json
import numpy as np

d = json.load(open(r"F:\JNCA\work\unified_results.json", encoding="utf-8"))
out = {}
for name in ["CTU-13", "CTU-SME-11", "CIC-IDS2017"]:
    for m in ["fixedLR", "GLRT"]:
        b0 = d[f"{name}_rho20_B0"][m]["pos_per_host"]
        b1 = d[f"{name}_rho20_B1"][m]["pos_per_host"]
        hosts = sorted(set(b0) & set(b1))
        delta = np.array([b0[h] - b1[h] for h in hosts])
        mean_d = float(delta.mean())
        rng = np.random.default_rng(0)
        boot = [delta[rng.integers(0, len(delta), len(delta))].mean() for _ in range(2000)]
        lo, hi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
        out[f"{name}_{m}"] = {"dP": round(mean_d, 3), "CI": [round(lo, 3), round(hi, 3)], "hosts": len(hosts)}
        print(name, m, out[f"{name}_{m}"])
json.dump(out, open(r"F:\JNCA\work\bootstrap_delta_results.json", "w"), indent=1)
print("done")

"""Count-only baseline under B0/B1 across background ratios."""
import json, os
import numpy as np
from collections import defaultdict

BASE = r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110"
CELLS = []
for i in ["1800", "3600"]:
    for j in ["0", "30", "70"]:
        p = os.path.join(BASE, "A", f"A_i{i}_j{j}", "labeled.jsonl")
        if os.path.exists(p):
            CELLS.append(p)
GAPS = np.load(r"F:\JNCA\work\gap_pool.npy")
TARGET = 0.02


def split(h):
    return sum(h.encode()) % 5


def load(path):
    pairs = defaultdict(list)
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r.get("ts") is None:
            continue
        pairs[(r["orig_h"], r["resp_h"], str(r.get("resp_p")))].append((float(r["ts"]), r["label"]))
    return pairs


def inject(base, mu, rng):
    span = base[-1] - base[0]
    n = rng.poisson(mu * span)
    if n <= 0:
        return base
    g = rng.choice(GAPS, n, replace=True)
    g = g / g.mean() / mu
    t = base[0] + np.cumsum(g)
    t = t[t < base[-1]]
    return np.sort(np.concatenate([base, t]))


out = {}
for rho in [1.0, 5.0, 20.0]:
    for B in [0, 1]:
        rng = np.random.default_rng(0)
        data = []
        for p in CELLS:
            for (h, d, pc), v in load(p).items():
                ben = [t for t, lab in v if lab == "benign"]
                c2 = [t for t, lab in v if lab == "malicious_c2"]
                if len(ben) + len(c2) < 8:
                    continue
                y = 1 if len(c2) >= max(4, 0.5 * (len(ben) + len(c2))) else 0
                base = np.sort(np.array(c2 if y else ben))
                if len(base) < 4:
                    continue
                i_eff = np.median(np.diff(base)) if len(base) > 1 else 3600.0
                mu = rho / max(i_eff, 1.0)
                ts = inject(base, mu, rng) if (y or B) else base
                span = ts[-1] - ts[0]
                data.append({"h": h, "y": y, "count": len(ts), "span": span / 3600.0})
        det, far = [], []
        for f in range(5):
            cal = [r for r in data if split(r["h"]) != f and not r["y"]]
            te = [r for r in data if split(r["h"]) == f]
            if not cal:
                continue
            tau = float(np.quantile([r["count"] for r in cal], 1 - TARGET))
            for r in te:
                (det if r["y"] else far).append(float(r["count"] >= tau))
        out[f"rho{rho}_B{B}"] = {"count": {"det": round(float(np.mean(det)), 3),
                                           "far": round(float(np.mean(far)), 3)}}
        print(rho, B, out[f"rho{rho}_B{B}"], flush=True)

json.dump(out, open(r"F:\JNCA\work\count_only_results.json", "w"), indent=1)

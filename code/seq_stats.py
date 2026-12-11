# -*- coding: utf-8 -*-
"""Injected-background and total-sequence statistics at rho=20 (CTU-13)."""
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

POOL = np.load(r"F:\JNCA\work\gap_pool.npy")
if len(POOL) > 300000:
    POOL = np.random.default_rng(0).choice(POOL, 300000, replace=False)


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
        return base, 0
    g = rng.choice(POOL, n, replace=True)
    g = g / g.mean() / mu
    t = base[0] + np.cumsum(g)
    t = t[t < base[-1]]
    return np.sort(np.concatenate([base, t])), len(t)


def cv(a):
    a = np.asarray(a, float)
    return float(a.std() / a.mean()) if len(a) > 1 and a.mean() > 0 else float("nan")


def collect(matched):
    rng = np.random.default_rng(0)
    out = {"pos": [], "neg": []}
    for p in CELLS:
        pairs = load(p)
        for (h, d, pc), v in pairs.items():
            ben = [t for t, lab in v if lab == "benign"]
            c2 = [t for t, lab in v if lab == "malicious_c2"]
            if len(ben) + len(c2) < 8:
                continue
            y = 1 if len(c2) >= max(4, 0.5 * (len(ben) + len(c2))) else 0
            base = np.sort(np.array(c2 if y else ben))
            if len(base) < 4:
                continue
            i_eff = np.median(np.diff(base)) if len(base) > 1 else 3600.0
            mu = 20.0 / max(i_eff, 1.0)
            if y or matched:
                ts, n_inj = inject(base, mu, rng)
            else:
                ts, n_inj = base, 0
            if len(ts) < 6:
                continue
            span = max((ts[-1] - ts[0]) / 3600.0, 1e-3)
            out["pos" if y else "neg"].append({
                "total": len(ts), "base": len(base), "inj": n_inj,
                "rate": len(ts) / span, "gap_cv": cv(np.diff(ts)),
            })
    return out


res = {}
for matched in [False, True]:
    d = collect(matched)
    row = {}
    for k in ["pos", "neg"]:
        tot = [x["total"] for x in d[k]]
        inj = [x["inj"] for x in d[k]]
        rates = [x["rate"] for x in d[k]]
        gcvs = [x["gap_cv"] for x in d[k] if np.isfinite(x["gap_cv"])]
        row[k] = {
            "mean_injected": round(float(np.mean(inj)), 1),
            "mean_total": round(float(np.mean(tot)), 1),
            "total_count_cv": round(cv(tot), 2),
            "mean_rate_per_h": round(float(np.mean(rates)), 1),
            "median_gap_cv": round(float(np.median(gcvs)), 2),
            "counts": [int(x) for x in tot],
        }
    res[f"B{int(matched)}"] = row
    print(f"B{int(matched)}", {k: {kk: vv for kk, vv in row[k].items() if kk != 'counts'} for k in row}, flush=True)

json.dump(res, open(r"F:\JNCA\work\seq_stats.json", "w"), indent=1)
print("done")

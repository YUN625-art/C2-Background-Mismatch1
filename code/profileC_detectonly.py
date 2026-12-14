# -*- coding: utf-8 -*-
"""Profile C detection-only: threshold from Profile A negatives, test Profile C positives."""
import json, os, math
import numpy as np
from collections import defaultdict

BASE = r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110"
AC = []
for prof in ["A", "C"]:
    for i in ["1800", "3600"]:
        for j in ["0", "30", "70"]:
            p = os.path.join(BASE, prof, f"{prof}_i{i}_j{j}", "labeled.jsonl")
            if os.path.exists(p):
                AC.append((prof, p))

POOL = np.load(r"F:\JNCA\work\gap_pool.npy")
if len(POOL) > 300000:
    POOL = np.random.default_rng(0).choice(POOL, 300000, replace=False)
FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
WIN = 24 * 3600.0
TARGET = 0.02
RHO = 20.0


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
    g = rng.choice(POOL, n, replace=True)
    g = g / g.mean() / mu
    t = base[0] + np.cumsum(g)
    t = t[t < base[-1]]
    return np.sort(np.concatenate([base, t]))


def scores(ts, lam0):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    glrt = np.maximum.accumulate(np.array([np.cumsum(lr[r]) for r in FULL]).max(axis=0))
    mix = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    return {"fixedLR": fixed, "GLRT": glrt, "LRmix": mix}


# threshold from profile A negatives (B1: inject background, null = own rate + mu)
rng = np.random.default_rng(0)
neg_scores = {m: [] for m in ["fixedLR", "GLRT", "LRmix"]}
for prof, p in AC:
    if prof != "A":
        continue
    for (h, d, pc), v in load(p).items():
        ben = [t for t, lab in v if lab == "benign"]
        if len(ben) < 4:
            continue
        base = np.sort(np.array(ben))
        i_eff = np.median(np.diff(base)) if len(base) > 1 else 3600.0
        mu = RHO / max(i_eff, 1.0)
        ts = inject(base, mu, rng)
        lam = len(base) / max((base[-1] - base[0]) / 3600.0, 1e-3) + mu * 3600.0
        if len(ts) < 6:
            continue
        sc = scores(ts, lam)
        for m in neg_scores:
            neg_scores[m].append(sc[m].max())

thr = {m: float(np.quantile(neg_scores[m], 1 - TARGET)) for m in neg_scores}
cal_far = {m: round(float(np.mean(np.array(neg_scores[m]) >= thr[m])), 4) for m in neg_scores}

# profile C positives
out = {"cal_far": cal_far}
for m in ["fixedLR", "GLRT", "LRmix"]:
    hits, npos = 0, 0
    for prof, p in AC:
        if prof != "C":
            continue
        for (h, d, pc), v in load(p).items():
            c2 = [t for t, lab in v if lab == "malicious_c2"]
            if len(c2) < 4:
                continue
            base = np.sort(np.array(c2))
            i_eff = np.median(np.diff(base)) if len(base) > 1 else 3600.0
            mu = RHO / max(i_eff, 1.0)
            ts = inject(base, mu, rng)
            lam = mu * 3600.0
            if len(ts) < 6:
                continue
            sc = scores(ts, lam)
            hits += int(sc[m].max() >= thr[m])
            npos += 1
    out[m] = {"detection": round(hits / max(npos, 1), 4), "n_pos": npos}

print(json.dumps(out, indent=1))
json.dump(out, open(r"F:\JNCA\work\profileC_detectonly.json", "w"), indent=1)
print("done")

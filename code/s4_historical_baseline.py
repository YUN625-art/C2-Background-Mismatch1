# -*- coding: utf-8 -*-
"""S4 protocol: null from an independent historical benign baseline."""
import json, os, math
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
FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
WIN = 24 * 3600.0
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


# per-host historical benign rate from benign-only pairs
host_ev = defaultdict(float)
host_span = defaultdict(float)
for p in CELLS:
    for (h, d, pc), v in load(p).items():
        ben = [t for t, lab in v if lab == "benign"]
        if len(ben) >= 2:
            host_ev[h] += len(ben)
            host_span[h] += (ben[-1] - ben[0]) / 3600.0
host_rate = {h: host_ev[h] / max(host_span[h], 1e-3) for h in host_ev}


def build(rho, matched):
    rng = np.random.default_rng(0)
    out = []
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
            mu = rho / max(i_eff, 1.0)
            if y or matched:
                ts = inject(base, mu, rng)
            else:
                ts = base
            lam0 = host_rate.get(h, 1.0)
            if len(ts) < 6:
                continue
            sc = scores(ts, lam0)
            times = np.asarray(ts, float)[1:]
            mask = (times - ts[0]) <= WIN
            rec = {"host": h, "y": y}
            for m in ["fixedLR", "GLRT", "LRmix"]:
                rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
            out.append(rec)
    return out


def crossfit(data):
    res = {m: {"pos": [], "neg": []} for m in ["fixedLR", "GLRT", "LRmix"]}
    for f in range(5):
        cal = [r for r in data if split(r["host"]) != f]
        te = [r for r in data if split(r["host"]) == f]
        for m in res:
            vn = [r[m].max() for r in cal if not r["y"]]
            if not vn:
                continue
            tau = float(np.quantile(vn, 1 - TARGET))
            for r in te:
                idx = np.where(r[m] >= tau)[0]
                t = WIN if len(idx) == 0 else min(float(r[m + "_t"][idx[0]] - r[m + "_t"][0]), WIN)
                (res[m]["pos"] if r["y"] else res[m]["neg"]).append(t)
    return res


out = {}
for rho in [5.0, 20.0]:
    for matched in [False, True]:
        data = build(rho, matched)
        res = crossfit(data)
        row = {"rho": rho, "matched": matched}
        for m in ["fixedLR", "GLRT", "LRmix"]:
            pos = np.array(res[m]["pos"]); neg = np.array(res[m]["neg"])
            row[m] = {"det24": round(float(np.mean(pos < WIN)), 4),
                      "far": round(float(np.mean(neg < WIN)), 4) if len(neg) else None}
        out[f"rho{int(rho)}_B{int(matched)}"] = row
        print(f"rho{int(rho)}_B{int(matched)}", row, flush=True)

json.dump(out, open(r"F:\JNCA\work\s4_historical_baseline.json", "w"), indent=1)
print("done")

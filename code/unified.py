# -*- coding: utf-8 -*-
"""Unified cross-background build: FixedLR, GLRT, count-only, gap-CV timing-only.

All scores come from the same injected sequences, host folds, seeds and thresholds,
so Tables 8 and 10 are directly comparable.
"""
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

POOLS = {
    "CTU-13": r"F:\JNCA\work\gap_pool.npy",
    "CTU-SME-11": r"F:\JNCA\work\gap_pool_ctusme.npy",
    "CIC-IDS2017": r"F:\JNCA\work\gap_pool_cicids.npy",
}
FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
WIN = 24 * 3600.0
TARGET = 0.02
RHOS = [5.0, 20.0]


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


def inject(base, mu, rng, pool):
    span = base[-1] - base[0]
    n = rng.poisson(mu * span)
    if n <= 0:
        return base
    g = rng.choice(pool, n, replace=True)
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
    count = np.arange(1, len(ts)).astype(float)
    raw = np.maximum(np.diff(ts), 1e-12)
    timing = - (raw.std() / raw.mean())
    return {"fixedLR": fixed, "GLRT": glrt, "count": count,
            "timing": np.full(len(g), timing)}, ts[1:]


def build(pool, rho, matched):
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
            if y:
                ts = inject(base, mu, rng, pool)
                lam = mu * 3600.0
            elif matched:
                ts = inject(base, mu, rng, pool)
                lam = len(base) / max((base[-1] - base[0]) / 3600.0, 1e-3) + mu * 3600.0
            else:
                ts = base
                lam = len(base) / max((base[-1] - base[0]) / 3600.0, 1e-3)
            if len(ts) < 6:
                continue
            sc, times = scores(ts, lam)
            mask = (times - ts[0]) <= WIN
            rec = {"host": h, "y": y}
            for m in ["fixedLR", "GLRT", "count", "timing"]:
                rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
            out.append(rec)
    return out


def evaluate(data):
    res = {m: {"pos": [], "neg": []} for m in ["fixedLR", "GLRT", "count", "timing"]}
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
                if r["y"]:
                    res[m]["pos"].append((r["host"], t))
                else:
                    res[m]["neg"].append(t)
    return res


out = {}
for name, path in POOLS.items():
    pool = np.load(path)
    if len(pool) > 300000:
        pool = np.random.default_rng(0).choice(pool, 300000, replace=False)
    for rho in RHOS:
        for matched in [False, True]:
            data = build(pool, rho, matched)
            res = evaluate(data)
            key = f"{name}_rho{int(rho)}_B{int(matched)}"
            row = {"n_pos": len(res["fixedLR"]["pos"]), "n_neg": len(res["fixedLR"]["neg"])}
            for m in ["fixedLR", "GLRT", "count", "timing"]:
                pos_t = np.array([t for _, t in res[m]["pos"]])
                neg = np.array(res[m]["neg"])
                row[m] = {"det24": round(float(np.mean(pos_t < WIN)), 4),
                          "far": round(float(np.mean(neg < WIN)), 4) if len(neg) else None}
                row[m]["pos_per_host"] = {h: 1.0 if t < WIN else 0.0 for h, t in res[m]["pos"]}
            out[key] = row
            print(key, {m: (row[m]["det24"], row[m]["far"]) for m in row if m in ("fixedLR", "GLRT", "count", "timing")}, flush=True)

json.dump(out, open(r"F:\JNCA\work\unified_results.json", "w"), indent=1)
print("done")

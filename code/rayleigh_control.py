# -*- coding: utf-8 -*-
"""Rayleigh periodicity detector across background ratios (positive control)."""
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
TARGET = 0.02
WIN = 24 * 3600.0
PERIODS = np.logspace(np.log10(30.0), np.log10(3600.0), 200)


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


def rayleigh(ts):
    ts = np.asarray(ts, float)
    n = len(ts)
    if n < 4:
        return 0.0
    best = 0.0
    for P in PERIODS:
        r = np.abs(np.exp(1j * 2.0 * np.pi * (ts / P)).sum()) / n
        if r > best:
            best = r
    return best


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
            if rho > 0:
                i_eff = np.median(np.diff(base)) if len(base) > 1 else 3600.0
                mu = rho / max(i_eff, 1.0)
                if y or matched:
                    base = inject(base, mu, rng)
            if len(base) < 6:
                continue
            out.append((h, y, rayleigh(base)))
    return out


def crossfit(data):
    pos, neg = [], []
    for f in range(5):
        cal = [s for h, y, s in data if not y and split(h) != f]
        te = [(h, y, s) for h, y, s in data if split(h) == f]
        if not cal:
            continue
        tau = float(np.quantile(cal, 1 - TARGET))
        for h, y, s in te:
            (pos if y else neg).append(s >= tau)
    return pos, neg


out = {}
for rho in [0.0, 0.2, 1.0, 5.0, 20.0]:
    for matched in [False, True]:
        if rho == 0.0 and matched:
            continue  # identical to B0 at rho=0
        data = build(rho, matched)
        pos, neg = crossfit(data)
        key = f"rho{rho}_B{int(matched)}"
        out[key] = {"det": round(float(np.mean(pos)), 4) if pos else None,
                    "far": round(float(np.mean(neg)), 4) if neg else None,
                    "n_pos": len(pos), "n_neg": len(neg)}
        print(key, out[key], flush=True)

json.dump(out, open(r"F:\JNCA\work\rayleigh_control.json", "w"), indent=1)
print("done")

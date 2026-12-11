# -*- coding: utf-8 -*-
"""Pre-window length sensitivity for the S2 protocol (CTU-13 background)."""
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
RHOS = [20.0]
WARMS = [1.0, 3.0, 6.0, 12.0]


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
    return {"fixedLR": fixed, "GLRT": glrt}, ts[1:]


def build(rho, matched, warm_h):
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
                ts = inject(base, mu, rng)
            elif matched:
                ts = inject(base, mu, rng)
            else:
                ts = base
            warm_end = ts[0] + warm_h * 3600.0
            warm = ts[ts <= warm_end]
            seg = ts[ts > warm_end]
            if len(warm) < 1 or len(seg) < 4:
                continue
            lam = len(warm) / warm_h
            sc, times = scores(seg, lam)
            mask = (times - seg[0]) <= (WIN - warm_h * 3600.0)
            rec = {"host": h, "y": y}
            for m in ["fixedLR", "GLRT"]:
                rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
            out.append(rec)
    return out


def crossfit(data, horizon):
    res = {m: {"pos": [], "neg": []} for m in ["fixedLR", "GLRT"]}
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
                t = horizon if len(idx) == 0 else min(float(r[m + "_t"][idx[0]] - r[m + "_t"][0]), horizon)
                (res[m]["pos"] if r["y"] else res[m]["neg"]).append(t)
    return res


out = {}
for warm_h in WARMS:
    horizon = (24.0 - warm_h) * 3600.0
    row = {"warm_h": warm_h}
    for matched in [False, True]:
        data = build(20.0, matched, warm_h)
        res = crossfit(data, horizon)
        for m in ["fixedLR", "GLRT"]:
            pos = np.array(res[m]["pos"]); neg = np.array(res[m]["neg"])
            row[f"{m}_B{int(matched)}"] = {
                "det": round(float(np.mean(pos < horizon)), 4),
                "far": round(float(np.mean(neg < horizon)), 4) if len(neg) else None,
                "rmst": round(float(pos.mean()) / 3600, 2),
            }
    out[f"warm{warm_h}"] = row
    print(warm_h, row, flush=True)

json.dump(out, open(r"F:\JNCA\work\s2_warm_sensitivity.json", "w"), indent=1)
print("done")

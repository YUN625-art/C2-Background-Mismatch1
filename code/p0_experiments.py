# -*- coding: utf-8 -*-
"""P0 experiments: S2 cross-background, B0/B1 block resampling, detection-at-fixed-FAR."""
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


def inject(base, mu, rng, pool, block=0):
    span = base[-1] - base[0]
    n = rng.poisson(mu * span)
    if n <= 0:
        return base
    if block > 0 and len(pool) > block:
        nb = int(np.ceil(n / block))
        idx = rng.integers(0, max(len(pool) - block, 1), nb)
        parts = [pool[i:i + block] for i in idx]
        g = np.concatenate(parts)[:n]
    else:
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
    return {"fixedLR": fixed, "GLRT": glrt}, ts[1:]


def build(pool, rho, matched, block=0, s2=False):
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
                ts = inject(base, mu, rng, pool, block)
                lam = mu * 3600.0
            elif matched:
                ts = inject(base, mu, rng, pool, block)
                lam = len(base) / max((base[-1] - base[0]) / 3600.0, 1e-3) + mu * 3600.0
            else:
                ts = base
                lam = len(base) / max((base[-1] - base[0]) / 3600.0, 1e-3)
            if len(ts) < 6:
                continue
            if s2:
                warm_end = ts[0] + 6 * 3600.0
                warm = ts[ts <= warm_end]
                seg = ts[ts > warm_end]
                if len(seg) < 4:
                    continue
                lam = max(len(warm), 1) / 6.0
                ts = seg
            sc, times = scores(ts, lam)
            mask = (times - ts[0]) <= WIN
            rec = {"host": h, "y": y}
            for m in ["fixedLR", "GLRT"]:
                rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
            out.append(rec)
    return out


def crossfit(data, target=0.02):
    res = {m: {"pos": [], "neg": []} for m in ["fixedLR", "GLRT"]}
    for f in range(5):
        cal = [r for r in data if split(r["host"]) != f]
        te = [r for r in data if split(r["host"]) == f]
        for m in res:
            vn = [r[m].max() for r in cal if not r["y"]]
            if not vn:
                continue
            tau = float(np.quantile(vn, 1 - target))
            for r in te:
                idx = np.where(r[m] >= tau)[0]
                t = WIN if len(idx) == 0 else min(float(r[m + "_t"][idx[0]] - r[m + "_t"][0]), WIN)
                if r["y"]:
                    res[m]["pos"].append((r["host"], t))
                else:
                    res[m]["neg"].append(t)
    return res


def summarize(res):
    row = {}
    for m in ["fixedLR", "GLRT"]:
        pos = np.array([t for _, t in res[m]["pos"]])
        neg = np.array(res[m]["neg"])
        row[m] = {"det24": round(float(np.mean(pos < WIN)), 4),
                  "far": round(float(np.mean(neg < WIN)), 4) if len(neg) else None}
    return row


# 1) S2 cross-background
s2 = {}
for name, path in POOLS.items():
    pool = np.load(path)
    if len(pool) > 300000:
        pool = np.random.default_rng(0).choice(pool, 300000, replace=False)
    for rho in [5.0, 20.0]:
        for matched in [False, True]:
            data = build(pool, rho, matched, s2=True)
            s2[f"{name}_rho{int(rho)}_B{int(matched)}"] = summarize(crossfit(data))
            print("S2", name, rho, matched, s2[f"{name}_rho{int(rho)}_B{int(matched)}"], flush=True)
json.dump(s2, open(r"F:\JNCA\work\s2_cross_background.json", "w"), indent=1)

# 2) B0/B1 block-50
blk = {}
for name, path in POOLS.items():
    pool = np.load(path)
    if len(pool) > 300000:
        pool = np.random.default_rng(0).choice(pool, 300000, replace=False)
    for matched in [False, True]:
        data = build(pool, 20.0, matched, block=50)
        blk[f"{name}_rho20_B{int(matched)}_block50"] = summarize(crossfit(data))
        print("BLK", name, matched, blk[f"{name}_rho20_B{int(matched)}_block50"], flush=True)
json.dump(blk, open(r"F:\JNCA\work\block_b0b1.json", "w"), indent=1)

# 3) detection-at-fixed-FAR
ff = {}
for name in ["CTU-13", "CTU-SME-11"]:
    pool = np.load(POOLS[name])
    if len(pool) > 300000:
        pool = np.random.default_rng(0).choice(pool, 300000, replace=False)
    for matched in [False, True]:
        data = build(pool, 20.0, matched)
        for target in [0.01, 0.02, 0.05, 0.10]:
            ff[f"{name}_rho20_B{int(matched)}_alpha{target}"] = summarize(crossfit(data, target))
            print("FAR", name, matched, target, ff[f"{name}_rho20_B{int(matched)}_alpha{target}"], flush=True)
json.dump(ff, open(r"F:\JNCA\work\fixed_far.json", "w"), indent=1)
print("done")

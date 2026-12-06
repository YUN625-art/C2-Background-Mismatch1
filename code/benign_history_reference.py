"""S3 oracle benign-history reference: 6 h pre-window, benign-only null estimate."""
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
GAPS = np.load(r"F:\JNCA\work\gap_pool.npy")
FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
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
        return base, np.array([])
    g = rng.choice(GAPS, n, replace=True)
    g = g / g.mean() / mu
    t = base[0] + np.cumsum(g)
    t = t[t < base[-1]]
    return np.sort(np.concatenate([base, t])), t


def paths(ts, lam0):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    glrt = np.maximum.accumulate(np.array([np.cumsum(lr[r]) for r in FULL]).max(axis=0))
    cs = np.cumsum(lr[1.0])
    clr = cs - np.minimum.accumulate(np.minimum(cs, 0.0))
    bank = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    return {"fixedLR": fixed, "GLRT": glrt, "cusum_lr": clr, "eproc": bank}, ts[1:]


out = {}
for rho in [5.0, 20.0]:
    for B in [0, 1]:
        for mode in ["S2", "S3"]:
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
                    ts, inj = inject(base, mu, rng) if (y or B) else (base, np.array([]))
                    t0 = ts[0]
                    warm_end = t0 + 6 * 3600.0
                    if mode == "S3" and y:
                        warm = inj[inj <= warm_end]
                        lam = max(len(warm), 1) / 6.0
                    else:
                        warm = ts[ts <= warm_end]
                        lam = max(len(warm), 1) / 6.0
                    seg = ts[ts > warm_end]
                    if len(seg) < 4:
                        continue
                    sc, times = paths(seg, lam)
                    mask = (times - seg[0]) <= 18 * 3600.0
                    if mask.sum() < 2:
                        continue
                    rec = {"h": h, "y": y}
                    for m in sc:
                        rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
                    data.append(rec)
            row = {}
            for m in ["fixedLR", "GLRT", "cusum_lr", "eproc"]:
                det, far = [], []
                for f in range(5):
                    cal = [r for r in data if split(r["h"]) != f and not r["y"]]
                    te = [r for r in data if split(r["h"]) == f]
                    if not cal:
                        continue
                    tau = float(np.quantile([r[m].max() for r in cal], 1 - TARGET))
                    for r in te:
                        (det if r["y"] else far).append(float(r[m].max() >= tau))
                row[m] = {"det": round(float(np.mean(det)), 3) if det else None,
                          "far": round(float(np.mean(far)), 3) if far else None}
            out[f"rho{rho}_B{B}_{mode}"] = row
            print(f"rho={rho} B{B} {mode}", row, flush=True)

json.dump(out, open(r"F:\JNCA\work\benign_history_results.json", "w"), indent=1)

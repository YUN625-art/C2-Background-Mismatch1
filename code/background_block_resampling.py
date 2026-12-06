"""Continuous-block empirical background resampling (preserves local dependence)."""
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
WIN = 24 * 3600.0
TARGET = 0.02
BLOCK = 50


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


def inject_blocks(base, mu, rng):
    span = base[-1] - base[0]
    ts = [base[0]]
    while ts[-1] < base[-1]:
        s = rng.integers(0, len(GAPS) - BLOCK)
        block = GAPS[s:s+BLOCK].copy()
        block = block / block.mean() / mu
        for g in block:
            ts.append(ts[-1] + g)
            if ts[-1] >= base[-1]:
                break
    inj = np.array(ts[1:])
    return np.sort(np.concatenate([base, inj]))


def paths(ts, lam0):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    glrt = np.maximum.accumulate(np.array([np.cumsum(lr[r]) for r in FULL]).max(axis=0))
    bank = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    return {"fixedLR": fixed, "GLRT": glrt, "eproc": bank}, ts[1:]


out = {}
for rho in [1.0, 5.0, 20.0]:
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
            ts = inject_blocks(base, mu, rng)
            if y:
                lam = mu * 3600.0
            else:
                mid = base[0] + (base[-1] - base[0]) / 2.0
                warm = base[base < mid]
                Tw = max((warm[-1] - warm[0]) / 3600.0, 1e-3) if len(warm) > 1 else 1.0
                lam = len(warm) / Tw + mu * 3600.0
            if len(ts) < 6:
                continue
            sc, times = paths(ts, lam)
            mask = (times - ts[0]) <= WIN
            rec = {"h": h, "y": y}
            for m in sc:
                rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
            data.append(rec)
    row = {}
    for m in ["fixedLR", "GLRT", "eproc"]:
        det, far = [], []
        for f in range(5):
            cal = [r for r in data if split(r["h"]) != f and not r["y"]]
            te = [r for r in data if split(r["h"]) == f]
            if not cal:
                continue
            tau = float(np.quantile([r[m].max() for r in cal], 1 - TARGET))
            for r in te:
                if r["y"]:
                    det.append(float(r[m].max() >= tau))
                else:
                    far.append(float(r[m].max() >= tau))
        row[m] = {"det24": round(float(np.mean(det)), 3), "far": round(float(np.mean(far)), 3)}
    out[str(rho)] = row
    print("rho", rho, row, flush=True)

json.dump(out, open(r"F:\JNCA\work\background_block_results.json", "w"), indent=1)

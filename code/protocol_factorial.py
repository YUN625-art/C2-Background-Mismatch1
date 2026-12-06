"""2^3 protocol factorial on TQH-C2 (A and C separately), six detectors.

Factors: independent threshold (T), matched background (B), full candidate grid (G).
Detectors: fixedLR, GLRT, linear CUSUM, LR-CUSUM, e-process bank, window count.
"""
import json, os, math
import numpy as np
from collections import defaultdict
from scipy.stats import binomtest

BASE = r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110"
CELLS = []
for prof in "AC":
    for i in ["1800", "3600"]:
        for j in ["0", "30", "70"]:
            p = os.path.join(BASE, prof, f"{prof}_i{i}_j{j}", "labeled.jsonl")
            if os.path.exists(p):
                CELLS.append(p)

FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
SMALL = [0.5, 1.0, 2.0]
WIN = 24 * 3600.0
TARGET = 0.02
METHODS = ["fixedLR", "GLRT", "cusum_lin", "cusum_lr", "eproc", "window"]


def split(h):
    return sum(h.encode()) % 5


def load(path):
    pairs = defaultdict(list)
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r.get("ts") is None:
            continue
        pairs[(r["orig_h"], r["resp_h"], str(r.get("resp_p")))].append(
            (float(r["ts"]), r["label"]))
    return pairs


def paths(ts, lam0, grid):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in grid}
    fixed = np.cumsum(lr[1.0])
    glrt = np.maximum.accumulate(np.array([np.cumsum(lr[r]) for r in grid]).max(axis=0))
    clin = np.maximum.accumulate(np.cumsum(np.maximum(1.0 - g, 0.0)))
    cs = np.cumsum(lr[1.0])
    clr = cs - np.minimum.accumulate(np.minimum(cs, 0.0))
    bank = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in grid]), axis=0) - math.log(len(grid)))
    # window count: events in trailing 6h minus expected
    w = int(6 * 3600)
    t = ts[1:]
    cnt = np.searchsorted(t, t - w, side="left")
    idx = np.arange(len(t))
    count = idx - cnt + 1
    win = count - lam0 * 6.0
    return {"fixedLR": fixed, "GLRT": glrt, "cusum_lin": clin, "cusum_lr": clr,
            "eproc": bank, "window": win}, t


def build(profile, rho, matched, grids):
    rng = np.random.default_rng(0)
    pos, neg = [], []
    for p in CELLS:
        name = os.path.basename(os.path.dirname(p))
        if not name.startswith(profile):
            continue
        pairs = load(p)
        allt = [t for v in pairs.values() for t, _ in v]
        dur = (max(allt) - min(allt)) / 3600.0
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
                n = rng.poisson(mu * (base[-1] - base[0]))
                inj = np.sort(rng.uniform(base[0], base[-1], n)) if n else np.array([])
                ts = np.sort(np.concatenate([base, inj]))
            else:
                ts = base
            if y:
                lam = mu * 3600.0
            elif matched:
                mid = base[0] + (base[-1] - base[0]) / 2.0
                warm = base[base < mid]
                Tw = max((warm[-1] - warm[0]) / 3600.0, 1e-3) if len(warm) > 1 else 1.0
                lam = len(warm) / Tw + mu * 3600.0
            else:
                lam = max(len(ben) / max(dur, 1e-3), 1e-3)
            if len(ts) < 6:
                continue
            rec = {"host": h, "y": y}
            for gname, grid in grids.items():
                sc, times = paths(ts, lam, grid)
                mask = (times - ts[0]) <= WIN
                for m in METHODS:
                    rec[(gname, m)] = sc[m][mask]
                    rec[(gname, m, "t")] = times[mask]
            (pos if y else neg).append(rec)
    return pos, neg


def evaluate(pos, neg, gname, indep):
    te = [r for r in pos + neg if split(r["host"]) == 4]
    va = [r for r in pos + neg if split(r["host"]) == 3]
    out = {}
    for m in METHODS:
        src = va if indep else te
        vn = [r[(gname, m)].max() for r in src if not r["y"]]
        tau = float(np.quantile(vn, 1 - TARGET)) if vn else 0.0
        tn = [r[(gname, m)].max() for r in te if not r["y"]]
        far = float(np.mean([v >= tau for v in tn]))
        taus = []
        for r in te:
            if not r["y"]:
                continue
            arr = r[(gname, m)]
            idx = np.where(arr >= tau)[0]
            taus.append(WIN if len(idx) == 0 else min(float(r[(gname, m, "t")][idx[0]] - r[(gname, m, "t")][0]), WIN))
        taus = np.array(taus)
        out[m] = {"tau": round(tau, 2), "far": round(far, 3),
                  "det24": round(float(np.mean(taus < WIN)), 3),
                  "rmst": round(float(taus.mean()) / 3600, 2),
                  "hits": (taus < WIN).tolist()}
    return out


def main():
    rho = 20.0
    grids = {"small": SMALL, "full": FULL}
    allres = {}
    for profile in ["A", "C"]:
        data = {}
        for matched in [False, True]:
            data[matched] = build(profile, rho, matched, grids)
        for indep in [False, True]:
            for matched in [False, True]:
                for gname in ["small", "full"]:
                    key = f"{profile}_T{int(indep)}B{int(matched)}G{int(gname=='full')}"
                    pos, neg = data[matched]
                    res = evaluate(pos, neg, gname, indep)
                    allres[key] = {m: {k: v for k, v in res[m].items() if k != "hits"} for m in res}
                    print(key, {m: (res[m]["det24"], res[m]["far"], res[m]["rmst"]) for m in METHODS}, flush=True)
        # paired P3-P0 for each method
        k0 = f"{profile}_T0B0G0"; k3 = f"{profile}_T1B1G1"
        pos, neg = data[True]
        r0 = evaluate(pos, neg, "small", False)
        r3 = evaluate(pos, neg, "full", True)
        for m in METHODS:
            a = r0[m]["hits"]; b = r3[m]["hits"]
            d1 = sum(1 for x, y in zip(a, b) if x and not y)
            d2 = sum(1 for x, y in zip(a, b) if y and not x)
            p = binomtest(d1, d1 + d2, 0.5).pvalue if d1 + d2 else 1.0
            print("pinv", profile, m, d2, ":", d1, "p", round(float(p), 5), flush=True)
    json.dump(allres, open(r"F:\JNCA\work\protocol_factorial_results.json", "w"), indent=1)


if __name__ == "__main__":
    main()

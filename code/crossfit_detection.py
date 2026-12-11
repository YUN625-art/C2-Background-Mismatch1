"""Cross-fitted detectability boundary experiment (TQH-C2 A and C).

Every host is scored out-of-fold: thresholds/calibration come from the other four
folds, so all positives (not just 20%) contribute. Background is injected from an
empirical CTU-13 gap pool; B0 leaves negatives uninjected, B1 injects both sides.
Grid: rho in {0.2, 1, 5, 20}; detectors: fixedLR, GLRT, e-Process, linear CUSUM.
"""
import json, os, math, csv, glob
import numpy as np
from collections import defaultdict
from datetime import datetime

BASE = r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110"
CELLS = []
for prof in "AC":
    for i in ["1800", "3600"]:
        for j in ["0", "30", "70"]:
            p = os.path.join(BASE, prof, f"{prof}_i{i}_j{j}", "labeled.jsonl")
            if os.path.exists(p):
                CELLS.append(p)

FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
WIN = 24 * 3600.0
TARGET = 0.02
METHODS = ["fixedLR", "GLRT", "eproc", "cusum", "cusum_lr", "window"]
CACHE = r"F:\JNCA\work\gap_pool.npy"
POOL = os.environ.get("TRACE_POOL", "ctu")
POOL_FILE = os.environ.get("TRACE_POOL_FILE", "")
PROFILES = os.environ.get("TRACE_PROFILE", "AC")
RHOS = [float(x) for x in os.environ.get("TRACE_RHOS", "0.2,1.0,5.0,20.0").split(",")]


def gap_pool():
    if POOL_FILE:
        g = np.load(POOL_FILE)
        if len(g) > 300000:
            g = np.random.default_rng(0).choice(g, 300000, replace=False)
        return g
    if os.path.exists(CACHE):
        return np.load(CACHE)
    gaps = []
    for f in sorted(glob.glob(r'F:\dataset\CTU-13-Dataset\**\*.binetflow', recursive=True)):
        with open(f, errors="ignore") as fh:
            prev = {}
            for row in csv.DictReader(fh):
                if "Background" not in row["Label"]:
                    continue
                k = (row["SrcAddr"].strip(), row["DstAddr"].strip(), row["Dport"].strip())
                try:
                    t = datetime.strptime(row["StartTime"].strip(), "%Y/%m/%d %H:%M:%S.%f").timestamp()
                except Exception:
                    continue
                if k in prev and t > prev[k]:
                    gaps.append(t - prev[k])
                prev[k] = t
    g = np.array([x for x in gaps if x > 1.0])
    if len(g) > 300000:
        g = np.random.default_rng(0).choice(g, 300000, replace=False)
    np.save(CACHE, g)
    return g


def tqh_gap_pool():
    gs = []
    for p in CELLS:
        for line in open(p, encoding="utf-8"):
            r = json.loads(line)
            if r.get("ts") is None:
                continue
            pairs_local.setdefault((r["orig_h"], r["resp_h"]), []).append((float(r["ts"]), r["label"]))
    for v in pairs_local.values():
        ben = np.sort(np.array([x for x, lab in v if lab == "benign"]))
        if len(ben) > 2:
            gs.extend(np.diff(ben))
    g = np.array([x for x in gs if x > 1.0])
    if len(g) > 300000:
        g = np.random.default_rng(0).choice(g, 300000, replace=False)
    return g

if POOL == "tqh":
    pairs_local = {}
    GAPS = tqh_gap_pool()
else:
    GAPS = gap_pool()
print("pool", POOL, "gaps", len(GAPS), "median", np.median(GAPS), flush=True)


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


def inject(base, mu, rng):
    span = base[-1] - base[0]
    n = rng.poisson(mu * span)
    if n <= 0:
        return base
    g = rng.choice(GAPS, n, replace=True)
    g = g / g.mean() / mu
    t = base[0] + np.cumsum(g)
    t = t[t < base[-1]]
    return np.sort(np.concatenate([base, t]))


def paths(ts, lam0):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    glrt = np.maximum.accumulate(np.array([np.cumsum(lr[r]) for r in FULL]).max(axis=0))
    bank = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    cusum = np.maximum.accumulate(np.cumsum(np.maximum(1.0 - g, 0.0)))
    cs = np.cumsum(lr[1.0])
    clr = cs - np.minimum.accumulate(np.minimum(cs, 0.0))
    w = int(6 * 3600)
    t = ts[1:]
    cnt = np.searchsorted(t, t - w, side="left")
    win = (np.arange(len(t)) - cnt + 1) - lam0 * 6.0
    return {"fixedLR": fixed, "GLRT": glrt, "eproc": bank, "cusum": cusum,
            "cusum_lr": clr, "window": win}, t


def build(profile, rho, matched):
    rng = np.random.default_rng(0)
    out = []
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
            if rho > 0 and (y or matched):
                ts = inject(base, mu, rng)
            else:
                ts = base
            if y:
                lam = mu * 3600.0 if rho > 0 else 1.0
            elif matched:
                mid = base[0] + (base[-1] - base[0]) / 2.0
                warm = base[base < mid]
                Tw = max((warm[-1] - warm[0]) / 3600.0, 1e-3) if len(warm) > 1 else 1.0
                lam = len(warm) / Tw + mu * 3600.0
            else:
                lam = max(len(ben) / max(dur, 1e-3), 1e-3)
            if len(ts) < 6:
                continue
            sc, times = paths(ts, lam)
            mask = (times - ts[0]) <= WIN
            rec = {"host": h, "y": y, "cell": name}
            for m in METHODS:
                rec[m] = sc[m][mask]
                rec[m + "_t"] = times[mask]
            out.append(rec)
    return out


def crossfit(data):
    """Out-of-fold evaluation: threshold from 4 folds, test on the 5th."""
    res = {m: {"pos": [], "neg": [], "taus": []} for m in METHODS}
    for f in range(5):
        cal = [r for r in data if split(r["host"]) != f]
        te = [r for r in data if split(r["host"]) == f]
        for m in METHODS:
            vn = [r[m].max() for r in cal if not r["y"]]
            if not vn:
                continue
            tau = float(np.quantile(vn, 1 - TARGET))
            for r in te:
                if r["y"]:
                    idx = np.where(r[m] >= tau)[0]
                    t = WIN if len(idx) == 0 else min(float(r[m + "_t"][idx[0]] - r[m + "_t"][0]), WIN)
                    res[m]["pos"].append({"h": r["host"], "t": t})
                else:
                    idx = np.where(r[m] >= tau)[0]
                    tn = WIN if len(idx) == 0 else min(float(r[m + "_t"][idx[0]] - r[m + "_t"][0]), WIN)
                    res[m]["neg"].append({"h": r["host"], "t": tn})
    return res


out = {}
for profile in list(PROFILES):
    for rho in RHOS:
        for matched in [False, True]:
            data = build(profile, rho, matched)
            res = crossfit(data)
            key = f"{profile}_rho{rho}_B{int(matched)}"
            row = {"n_pos": len(res["eproc"]["pos"]), "n_neg": len(res["eproc"]["neg"])}
            for m in METHODS:
                taus = np.array([x["t"] for x in res[m]["pos"]])
                hosts = [x["h"] for x in res[m]["pos"]]
                negt = np.array([x["t"] for x in res[m]["neg"]])
                row[m] = {
                    "det24": round(float(np.mean(taus < WIN)), 3),
                    "det12": round(float(np.mean(taus < 12 * 3600)), 3),
                    "det6": round(float(np.mean(taus < 6 * 3600)), 3),
                    "det3": round(float(np.mean(taus < 3 * 3600)), 3),
                    "det1": round(float(np.mean(taus < 1 * 3600)), 3),
                    "far": round(float(np.mean(negt < WIN)), 3) if len(negt) else None,
                    "far1": round(float(np.mean(negt < 1 * 3600)), 3) if len(negt) else None,
                    "far3": round(float(np.mean(negt < 3 * 3600)), 3) if len(negt) else None,
                    "far6": round(float(np.mean(negt < 6 * 3600)), 3) if len(negt) else None,
                    "far12": round(float(np.mean(negt < 12 * 3600)), 3) if len(negt) else None,
                    "rmst": round(float(taus.mean()) / 3600, 2),
                    "pos": [[x["h"], round(x["t"] / 3600, 2)] for x in res[m]["pos"]],
                }
            out[key] = row
            print(key, row, flush=True)

json.dump(out, open(rf"F:\JNCA\work\crossfit_detection_{POOL}.json", "w"), indent=1)

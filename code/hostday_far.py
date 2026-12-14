# -*- coding: utf-8 -*-
"""Host-day false-alarm rate for the core B0/B1 comparison (CTU-13, rho=20)."""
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
    return {"fixedLR": fixed, "GLRT": glrt}


def build(matched):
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
            mu = 20.0 / max(i_eff, 1.0)
            if y or matched:
                ts = inject(base, mu, rng)
            else:
                ts = base
            lam = (mu * 3600.0) if y else (len(base) / max((base[-1] - base[0]) / 3600.0, 1e-3) + (mu * 3600.0 if matched else 0.0))
            if len(ts) < 6:
                continue
            sc = scores(ts, lam)
            times = np.asarray(ts, float)[1:]
            mask = (times - ts[0]) <= WIN
            rec = {"host": h, "y": y}
            for m in ["fixedLR", "GLRT"]:
                rec[m] = sc[m][mask]
            out.append(rec)
    return out


def hostday_far(data):
    res = {}
    for m in ["fixedLR", "GLRT"]:
        alarms_by_host = defaultdict(int)
        neg_by_host = defaultdict(int)
        for f in range(5):
            cal = [r for r in data if split(r["host"]) != f]
            te = [r for r in data if split(r["host"]) == f]
            vn = [r[m].max() for r in cal if not r["y"]]
            if not vn:
                continue
            tau = float(np.quantile(vn, 1 - TARGET))
            for r in te:
                if r["y"]:
                    continue
                neg_by_host[r["host"]] += 1
                if r[m].max() >= tau:
                    alarms_by_host[r["host"]] += 1
        hosts_alarmed = sum(1 for h in neg_by_host if alarms_by_host[h] >= 1)
        res[m] = {"hosts": len(neg_by_host), "hosts_alarmed": hosts_alarmed,
                  "host_day_far": round(hosts_alarmed / max(len(neg_by_host), 1), 4),
                  "alarms": int(sum(alarms_by_host.values())),
                  "neg_pairs": int(sum(neg_by_host.values()))}
    return res


out = {}
for matched in [False, True]:
    data = build(matched)
    out[f"B{int(matched)}"] = hostday_far(data)
    print(f"B{int(matched)}", out[f"B{int(matched)}"], flush=True)

json.dump(out, open(r"F:\JNCA\work\hostday_far.json", "w"), indent=1)
print("done")

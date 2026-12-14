# -*- coding: utf-8 -*-
"""B2 paired-background control: same background realization, same span, same host."""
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


def gen_bg(t0, span, mu, rng):
    n = rng.poisson(mu * span)
    if n <= 0:
        return np.array([])
    g = rng.choice(POOL, n, replace=True)
    g = g / g.mean() / mu
    return t0 + np.cumsum(g)


def scores(ts, lam0):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    glrt = np.maximum.accumulate(np.array([np.cumsum(lr[r]) for r in FULL]).max(axis=0))
    mix = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    return {"fixedLR": fixed, "GLRT": glrt, "LRmix": mix}


# collect per-host positive (C2) and negative (benign) pairs
pos_by_host = defaultdict(list)
neg_by_host = defaultdict(list)
for p in CELLS:
    for (h, d, pc), v in load(p).items():
        ben = [t for t, lab in v if lab == "benign"]
        c2 = [t for t, lab in v if lab == "malicious_c2"]
        if len(ben) + len(c2) < 8:
            continue
        if len(c2) >= max(4, 0.5 * (len(ben) + len(c2))):
            pos_by_host[h].append(np.sort(np.array(c2)))
        elif len(ben) >= 4:
            neg_by_host[h].append(np.sort(np.array(ben)))


def build(rho):
    rng = np.random.default_rng(0)
    out = []
    for h in pos_by_host:
        negs = neg_by_host.get(h, [])
        if not negs:
            continue
        ni = 0
        for base in pos_by_host[h]:
            if len(base) < 4:
                continue
            span = base[-1] - base[0]
            i_eff = np.median(np.diff(base)) if len(base) > 1 else 3600.0
            mu = rho / max(i_eff, 1.0)
            bg = gen_bg(base[0], span, mu, rng)
            pos_ts = np.sort(np.concatenate([base, bg])) if len(bg) else base
            # matched negative: benign events of the same host within the positive's span
            bneg = negs[ni % len(negs)]
            bneg = bneg[(bneg >= base[0]) & (bneg <= base[-1])]
            if len(bneg) < 4:
                continue
            # inject the SAME background realization (same gaps, shifted to bneg start)
            if len(bg):
                shifted = bg - bg[0] + bneg[0]
                shifted = shifted[shifted <= bneg[-1]]
                neg_ts = np.sort(np.concatenate([bneg, shifted]))
            else:
                neg_ts = bneg
            ni += 1
            if len(pos_ts) < 6 or len(neg_ts) < 6:
                continue
            lam_pos = mu * 3600.0
            lam_neg = len(bneg) / max((bneg[-1] - bneg[0]) / 3600.0, 1e-3) + mu * 3600.0
            rec = {"host": h, "y": 1}
            for m, ts, lam in [("fixedLR", pos_ts, lam_pos)]:
                pass
            scp = scores(pos_ts, lam_pos); scn = scores(neg_ts, lam_neg)
            rec = {"host": h, "y": 1}
            out.append(("pos", h, scp, pos_ts[1:], pos_ts[0]))
            out.append(("neg", h, scn, neg_ts[1:], neg_ts[0]))
    return out


def crossfit(data):
    res = {m: {"pos": [], "neg": []} for m in ["fixedLR", "GLRT", "LRmix"]}
    for f in range(5):
        cal = [r for r in data if r[0] == "neg" and split(r[1]) != f]
        te = [r for r in data if split(r[1]) == f]
        for m in res:
            vn = [r[2][m].max() for r in cal]
            if not vn:
                continue
            tau = float(np.quantile(vn, 1 - TARGET))
            for kind, h, sc, times, t0 in te:
                idx = np.where(sc[m] >= tau)[0]
                t = WIN if len(idx) == 0 else min(float(times[idx[0]] - times[0]), WIN)
                if kind == "pos":
                    res[m]["pos"].append(t)
                else:
                    res[m]["neg"].append(t)
    return res


out = {}
for rho in [5.0, 20.0]:
    data = build(rho)
    res = crossfit(data)
    row = {"rho": rho, "n_pos": len(res["fixedLR"]["pos"]), "n_neg": len(res["fixedLR"]["neg"])}
    for m in ["fixedLR", "GLRT", "LRmix"]:
        pos = np.array(res[m]["pos"]); neg = np.array(res[m]["neg"])
        row[m] = {"det24": round(float(np.mean(pos < WIN)), 4),
                  "far": round(float(np.mean(neg < WIN)), 4) if len(neg) else None}
    out[f"rho{int(rho)}"] = row
    print(rho, row, flush=True)

json.dump(out, open(r"F:\JNCA\work\b2_paired_background.json", "w"), indent=1)
print("done")

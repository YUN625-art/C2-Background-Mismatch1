# -*- coding: utf-8 -*-
"""IoT-23 within-scenario external check with three detectors and split calibration."""
import os, json, math
import numpy as np

BASE = r"F:\dataset\IOT-23\iot_23_datasets_full\opt\Malware-Project\BigDataset\IoTScenarios"
SCEN = ["CTU-IoT-Malware-Capture-17-1", "CTU-IoT-Malware-Capture-33-1", "CTU-IoT-Malware-Capture-36-1"]
WIN = 1800.0
TARGET = 0.02
FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]


def read(fp, key):
    ts = []
    for line in open(fp, encoding="utf-8", errors="ignore"):
        if line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 21:
            continue
        if key in p[-1]:
            try:
                ts.append(float(p[0]))
            except ValueError:
                pass
    return np.sort(np.unique(np.asarray(ts, float)))


def wins(ts, t0, t1):
    out = []
    for a in np.arange(t0, t1, WIN):
        seg = ts[(ts >= a) & (ts < a + WIN)]
        if len(seg) >= 4:
            out.append(seg)
    return out


def scores(seg, lam0):
    seg = np.asarray(seg, float)
    g = np.maximum(np.diff(lam0 / 3600.0 * (seg - seg[0])), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    glrt = np.maximum.accumulate(np.array([np.cumsum(lr[r]) for r in FULL]).max(axis=0))
    mix = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    return {"fixedLR": fixed, "GLRT": glrt, "LRmix": mix}


out = {}
for sc in SCEN:
    fp = os.path.join(BASE, sc, "bro", "conn.log.labeled")
    c2 = read(fp, "C&C-HeartBeat")
    ben = read(fp, "Benign")
    t0, t1 = min(c2[0], ben[0]), max(c2[-1], ben[-1])
    pos = wins(c2, t0, t1)
    neg = wins(ben, t0, t1)
    lam0 = len(ben) / max((ben[-1] - ben[0]) / 3600.0, 1e-3)
    row = {"n_pos": len(pos), "n_neg": len(neg), "benign_rate_per_h": round(float(lam0), 1)}
    for m in ["fixedLR", "GLRT", "LRmix"]:
        ps = np.array([scores(s, lam0)[m].max() for s in pos])
        ns = np.array([scores(s, lam0)[m].max() for s in neg])
        cal, test = ns[0::2], ns[1::2]
        tau = float(np.quantile(cal, 1 - TARGET)) if len(cal) else 0.0
        row[m] = {"det": round(float(np.mean(ps >= tau)), 3),
                  "far_cal": round(float(np.mean(cal >= tau)), 3) if len(cal) else None,
                  "far_test": round(float(np.mean(test >= tau)), 3) if len(test) else None,
                  "threshold": round(tau, 2)}
    out[sc] = row
    print(sc, row, flush=True)

json.dump(out, open(r"F:\JNCA\work\iot23_split_results.json", "w"), indent=1)
print("done")

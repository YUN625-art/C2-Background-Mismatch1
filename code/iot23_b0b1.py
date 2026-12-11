# -*- coding: utf-8 -*-
"""IoT-23 external detection check: C&C-HeartBeat vs benign in stable scenarios."""
import os, json
import numpy as np

BASE = r"F:\dataset\IOT-23\iot_23_datasets_full\opt\Malware-Project\BigDataset\IoTScenarios"
SCENARIOS = ["CTU-IoT-Malware-Capture-17-1", "CTU-IoT-Malware-Capture-33-1", "CTU-IoT-Malware-Capture-36-1"]
WIN = 3600.0
TARGET = 0.02


def read(fp, keep):
    ts = []
    for line in open(fp, encoding="utf-8", errors="ignore"):
        if line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 21:
            continue
        if keep(p[-1]):
            try:
                ts.append(float(p[0]))
            except ValueError:
                pass
    return np.sort(np.unique(np.asarray(ts, float)))


def windows(ts, t0, t1):
    out = []
    for a in np.arange(t0, t1, WIN):
        seg = ts[(ts >= a) & (ts < a + WIN)]
        if len(seg) >= 4:
            out.append(seg)
    return out


def score(seg, lam0):
    seg = np.asarray(seg, float)
    g = np.maximum(np.diff(lam0 / 3600.0 * (seg - seg[0])), 1e-9)
    return np.sum(np.log(2.0) - g)


out = {}
for sc in SCENARIOS:
    fp = os.path.join(BASE, sc, "bro", "conn.log.labeled")
    c2 = read(fp, lambda l: "C&C-HeartBeat" in l)
    ben = read(fp, lambda l: "Benign" in l)
    t0, t1 = min(c2[0], ben[0]), max(c2[-1], ben[-1])
    pos = windows(c2, t0, t1)
    neg = windows(ben, t0, t1)
    lam0 = len(ben) / max((ben[-1] - ben[0]) / 3600.0, 1e-3)
    ps = np.array([score(s, lam0) for s in pos])
    ns = np.array([score(s, lam0) for s in neg])
    tau = float(np.quantile(ns, 1 - TARGET)) if len(ns) else 0.0
    out[sc] = {
        "n_pos_windows": int(len(pos)), "n_neg_windows": int(len(neg)),
        "detection": round(float(np.mean(ps >= tau)), 3) if len(ps) else None,
        "far": round(float(np.mean(ns >= tau)), 3) if len(ns) else None,
        "median_beacon_gap_cv": None,
    }
    print(sc, out[sc], flush=True)

json.dump(out, open(r"F:\JNCA\work\iot23_b0b1_results.json", "w"), indent=1)
print("done")

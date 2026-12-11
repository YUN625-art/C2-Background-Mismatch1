# -*- coding: utf-8 -*-
"""IoT-23 external check with separate calibration and test windows (30 min)."""
import os, json
import numpy as np

BASE = r"F:\dataset\IOT-23\iot_23_datasets_full\opt\Malware-Project\BigDataset\IoTScenarios"
SCEN = ["CTU-IoT-Malware-Capture-17-1", "CTU-IoT-Malware-Capture-33-1", "CTU-IoT-Malware-Capture-36-1"]
WIN = 1800.0
TARGET = 0.02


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


def score(seg, lam0):
    seg = np.asarray(seg, float)
    g = np.maximum(np.diff(lam0 / 3600.0 * (seg - seg[0])), 1e-9)
    return float(np.sum(np.log(2.0) - g))


out = {}
for sc in SCEN:
    fp = os.path.join(BASE, sc, "bro", "conn.log.labeled")
    c2 = read(fp, "C&C-HeartBeat")
    ben = read(fp, "Benign")
    t0, t1 = min(c2[0], ben[0]), max(c2[-1], ben[-1])
    pos = wins(c2, t0, t1)
    neg = wins(ben, t0, t1)
    lam0 = len(ben) / max((ben[-1] - ben[0]) / 3600.0, 1e-3)
    ps = np.array([score(s, lam0) for s in pos])
    ns = np.array([score(s, lam0) for s in neg])
    # alternate windows: even index -> calibration, odd index -> test
    cal, test = ns[0::2], ns[1::2]
    tau = float(np.quantile(cal, 1 - TARGET)) if len(cal) else 0.0
    out[sc] = {
        "n_pos": int(len(pos)), "n_neg": int(len(neg)),
        "det": round(float(np.mean(ps >= tau)), 3),
        "far_cal": round(float(np.mean(cal >= tau)), 3) if len(cal) else None,
        "far_test": round(float(np.mean(test >= tau)), 3) if len(test) else None,
        "n_cal": int(len(cal)), "n_test": int(len(test)),
        "benign_rate_per_h": round(float(lam0), 1), "threshold": round(tau, 3),
    }
    print(sc, out[sc], flush=True)

json.dump(out, open(r"F:\JNCA\work\iot23_split_results.json", "w"), indent=1)
print("done")

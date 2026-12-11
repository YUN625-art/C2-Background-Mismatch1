# -*- coding: utf-8 -*-
"""IoT-23 external C&C-HeartBeat audit and lightweight validation."""
import os, json
import numpy as np

BASE = r"F:\dataset\IOT-23\iot_23_datasets_full\opt\Malware-Project\BigDataset\IoTScenarios"

def read_ts(fp, keep):
    ts = []
    for line in open(fp, encoding="utf-8", errors="ignore"):
        if line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 21:
            continue
        lab = p[-1]
        if keep(lab):
            try:
                ts.append(float(p[0]))
            except ValueError:
                pass
    return np.sort(np.unique(np.asarray(ts, float)))


def has_key(lab, key):
    return key in lab

rows = []
for sc in sorted(os.listdir(BASE)):
    f = os.path.join(BASE, sc, "bro", "conn.log.labeled")
    if not os.path.exists(f):
        continue
    c2 = read_ts(f, lambda l: "C&C-HeartBeat" in l)
    ben = read_ts(f, lambda l: "Benign" in l)
    if len(c2) < 4:
        rows.append({"scenario": sc, "n_beacon": int(len(c2)), "qualifies": False})
        continue
    dur = (c2[-1] - c2[0]) / 3600.0
    gap = np.diff(c2)
    gap = gap[gap > 0]
    ben_gap = np.diff(ben) if len(ben) > 1 else np.array([0.0])
    ben_gap = ben_gap[ben_gap > 0]
    def cv(a):
        return float(a.std() / a.mean()) if len(a) > 1 and a.mean() > 0 else float("nan")
    rows.append({
        "scenario": sc,
        "n_beacon": int(len(c2)),
        "duration_h": round(float(dur), 2),
        "median_beacon_interval_s": round(float(np.median(gap)), 2) if len(gap) else None,
        "beacon_gap_cv": round(cv(gap), 3) if len(gap) > 1 else None,
        "benign_gap_cv": round(cv(ben_gap), 3) if len(ben_gap) > 1 else None,
        "qualifies": bool(len(c2) >= 8 and dur >= 0.5),
    })

qual = [r for r in rows if r["qualifies"]]
res = {"scenarios": rows, "n_scenarios_with_heartbeat": len([r for r in rows if r["n_beacon"] >= 4]),
       "n_qualifying": len(qual),
       "qualifying": qual}
json.dump(res, open(r"F:\JNCA\work\iot23_external_results.json", "w"), indent=1)
for r in qual:
    print(r)
print("total heartbeat scenarios", res["n_scenarios_with_heartbeat"], "qualifying", res["n_qualifying"])

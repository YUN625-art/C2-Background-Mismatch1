"""CTU-13 end-to-end: detect real C2 channels among background pairs (no injection).

H0 rate for every pair is the host's background event rate divided by a destination
prior (unseen destination -> floor), so the C2 pair's own rate is not absorbed.
Five-fold by source host; threshold from held-out negatives at 2%.
"""
import csv, glob, math
import numpy as np
from collections import defaultdict
from datetime import datetime

WIN = 24 * 3600.0
TARGET = 0.02
FULL = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]


def split(h):
    return sum(h.encode()) % 5


def internal(h):
    return h.startswith("147.32.84.")


pairs = defaultdict(list)
labels = {}
cnt = defaultdict(lambda: {"bot": 0, "bg": 0})
for f in sorted(glob.glob(r'F:\dataset\CTU-13-Dataset\**\*.binetflow', recursive=True)):
    scen = f.split("\\")[-2]
    with open(f, errors="ignore") as fh:
        for row in csv.DictReader(fh):
            src = row["SrcAddr"].strip(); dst = row["DstAddr"].strip()
            if not internal(src):
                continue
            try:
                t = datetime.strptime(row["StartTime"].strip(), "%Y/%m/%d %H:%M:%S.%f").timestamp()
            except Exception:
                continue
            k = (scen, src, dst, row["Dport"].strip())
            pairs[k].append(t)
            lab = row["Label"]
            cnt[k]["bot"] += ("Botnet" in lab)
            cnt[k]["bg"] += ("Background" in lab)

for k in pairs:
    b, g = cnt[k]["bot"], cnt[k]["bg"]
    if b >= max(4, 0.5 * (b + g)):
        labels[k] = 1
    elif b == 0 and g > 0:
        labels[k] = 0
print("pairs", len(pairs), "labelled", len(labels), "pos", sum(labels.values()), flush=True)

# host background rate (per hour) from negative pairs
host_ev = defaultdict(int); host_dur = {}
for k, v in pairs.items():
    if labels.get(k, 0) == 0:
        host_ev[k[1]] += len(v)
for k in pairs:
    host_dur.setdefault(k[0], [1e18, 0])
    host_dur[k[0]][0] = min(host_dur[k[0]][0], min(pairs[k]))
    host_dur[k[0]][1] = max(host_dur[k[0]][1], max(pairs[k]))
rate_host = {h: host_ev[h] / max((b - a) / 3600.0, 1e-3) for h, (a, b) in host_dur.items()}


def paths(ts, lam0):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    bank = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    return {"fixedLR": fixed, "eproc": bank}, ts[1:]


data = []
for k, v in pairs.items():
    if len(v) < 8:
        continue
    v = np.sort(np.array(v))
    rate = max(rate_host.get(k[1], 0.1), 1e-3)
    # destination prior: 1/50 of host background for an unseen destination
    lam = rate / 50.0
    sc, times = paths(v, lam)
    mask = (times - v[0]) <= WIN
    if mask.sum() < 2:
        continue
    rec = {"h": k[1], "y": labels.get(k, 0)}
    for m in sc:
        rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
    data.append(rec)

out = {}
for m in ["fixedLR", "eproc"]:
    det, far, delays = [], [], []
    for f in range(5):
        cal = [r for r in data if split(r["h"]) != f and not r["y"]]
        te = [r for r in data if split(r["h"]) == f]
        if not cal:
            continue
        tau = float(np.quantile([r[m].max() for r in cal], 1 - TARGET))
        for r in te:
            if r["y"]:
                idx = np.where(r[m] >= tau)[0]
                delays.append(WIN if len(idx) == 0 else min(float(r[m + "_t"][idx[0]] - r[m + "_t"][0]), WIN))
                det.append(len(idx) > 0)
            else:
                far.append(float(r[m].max() >= tau))
    days = sum((max(pairs[k]) - min(pairs[k])) / 86400.0 for k in pairs if split(k[1]) == 4) / 5.0
    row = {"pos": len(det), "det": round(float(np.mean(det)), 4) if det else None,
           "median_delay_h": round(float(np.median(delays)) / 3600, 2) if delays else None,
           "neg": len(far), "far": round(float(np.mean(far)), 4) if far else None}
    out[m] = row
    print(m, row, flush=True)
import json
json.dump(out, open(r"F:\JNCA\work\ctu13_end_to_end_results.json", "w"), indent=1)

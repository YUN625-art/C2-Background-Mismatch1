"""CTU-13: empirical rho distribution for C2 pairs and prior sensitivity."""
import csv, glob, json, math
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

labels = {}
for k in pairs:
    b, g = cnt[k]["bot"], cnt[k]["bg"]
    if b >= max(4, 0.5 * (b + g)):
        labels[k] = 1
    elif b == 0 and g > 0:
        labels[k] = 0

host_ev = defaultdict(int)
host_span = {}
for k in pairs:
    a, b = min(pairs[k]), max(pairs[k])
    host_span.setdefault(k[0], [1e18, 0])
    host_span[k[0]][0] = min(host_span[k[0]][0], a)
    host_span[k[0]][1] = max(host_span[k[0]][1], b)
    if labels.get(k) == 0:
        host_ev[k[1]] += len(pairs[k])
rate_host = {h: host_ev[h] / max((b - a) / 3600.0, 1e-3) for h, (a, b) in host_span.items()}
host_scen = {k[1]: k[0] for k in pairs}
scen_rates = defaultdict(list)
for h, r in rate_host.items():
    if r > 0:
        scen_rates[host_scen[h]].append(r)
scen_med = {s: float(np.median(v)) if v else 0.1 for s, v in scen_rates.items()}
def bg_rate(h):
    r = rate_host.get(h, 0.0)
    return r if r > 0 else scen_med.get(host_scen.get(h, ""), 0.1)

# empirical rho for positives
rhos = []
for k, y in labels.items():
    if y != 1:
        continue
    v = pairs[k]
    span_h = max((max(v) - min(v)) / 3600.0, 1e-3)
    c2_rate = len(v) / span_h
    bg = bg_rate(k[1])
    if c2_rate > 0 and bg > 0:
        rhos.append(bg / c2_rate)
rhos = np.array(rhos)
if len(rhos) == 0:
    print("no rho values", flush=True); raise SystemExit(1)
print("positives", len(labels), "rho n", len(rhos),
      "median", round(float(np.median(rhos)), 2),
      "q25", round(float(np.percentile(rhos, 25)), 2),
      "q75", round(float(np.percentile(rhos, 75)), 2), flush=True)


def paths(ts, lam0):
    ts = np.asarray(ts, float)
    u = lam0 / 3600.0 * (ts - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    lr = {r: np.log1p(r) - r * g for r in FULL}
    fixed = np.cumsum(lr[1.0])
    bank = np.cumsum(np.logaddexp.reduce(np.array([lr[r] for r in FULL]), axis=0) - math.log(len(FULL)))
    return {"fixedLR": fixed, "eproc": bank}, ts[1:]


out = {"rho": {"n": int(len(rhos)), "median": float(np.median(rhos)),
               "q25": float(np.percentile(rhos, 25)), "q75": float(np.percentile(rhos, 75))}}
for prior in [10, 50, 200]:
    data = []
    for k, y in labels.items():
        v = pairs.get(k)
        if v is None or len(v) < 8:
            continue
        v = np.sort(np.array(v))
        lam = max(bg_rate(k[1]), 1e-3) / prior
        sc, times = paths(v, lam)
        mask = (times - v[0]) <= WIN
        if mask.sum() < 2:
            continue
        rec = {"h": k[1], "y": y}
        for m in sc:
            rec[m] = sc[m][mask]; rec[m + "_t"] = times[mask]
        data.append(rec)
    row = {}
    for m in ["fixedLR", "eproc"]:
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
        row[m] = {"det": round(float(np.mean(det)), 4) if det else None,
                  "far": round(float(np.mean(far)), 4) if far else None}
    out[str(prior)] = row
    print("prior", prior, row, flush=True)

json.dump(out, open(r"F:\JNCA\work\ctu13_rho_sensitivity_results.json", "w"), indent=1)

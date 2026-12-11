# -*- coding: utf-8 -*-
"""Build benign background gap pools (per-session) and report per-session stats."""
import os, csv, glob
from datetime import datetime
import numpy as np

OUT = r"F:\JNCA\work"

def sess_stats(ts):
    ts = np.unique(np.asarray(ts, float))
    if len(ts) < 8:
        return None
    gaps = np.diff(ts)
    gaps = gaps[gaps > 0]
    if len(gaps) < 4:
        return None
    hours = ((ts - ts[0]) // 3600.0).astype(int)
    counts = np.bincount(hours)
    fan = counts.var() / max(counts.mean(), 1e-9)
    c = counts - counts.mean()
    ac = (np.sum(c[:-1] * c[1:]) / max(np.sum(c * c), 1e-9)) if len(c) > 1 else float("nan")
    gcv = gaps.std() / max(gaps.mean(), 1e-9)
    return dict(fan=fan, ac=ac, gcv=gcv, gaps=gaps)

def load_ctusme():
    sessions = []
    base = r"F:\dataset\CTU-SME-11"
    for dev in os.listdir(base):
        if not dev.startswith("CTU-SME-11_"):
            continue
        devdir = os.path.join(base, dev, "CTU-SME-11")
        for root, dirs, files in os.walk(devdir):
            if "conn.log.labeled" in files:
                fp = os.path.join(root, "conn.log.labeled")
                ts = []
                for line in open(fp, encoding="utf-8", errors="ignore"):
                    if line.startswith("#"):
                        continue
                    p = line.rstrip("\n").split("\t")
                    if len(p) >= 22 and p[21] == "Benign":
                        try:
                            ts.append(float(p[0]))
                        except ValueError:
                            pass
                if ts:
                    sessions.append(ts)
    return sessions

def load_cicids():
    sessions = []
    base = r"D:\dataset\CICDS2017\csv_labeled_by_time"
    for fp in glob.glob(os.path.join(base, "*.csv")):
        ts = []
        with open(fp, newline="", encoding="utf-8", errors="ignore") as fh:
            r = csv.DictReader(fh)
            for row in r:
                if row.get("Label") == "Benign":
                    try:
                        ts.append(datetime.strptime(row["timestamp"].strip(), "%Y-%m-%d %H:%M:%S").timestamp())
                    except (ValueError, KeyError):
                        pass
        if ts:
            sessions.append(ts)
    return sessions

for name, fn in [("ctusme", load_ctusme), ("cicids", load_cicids)]:
    sessions = fn()
    allgaps = []
    fans, acs, gcvs = [], [], []
    for ts in sessions:
        s = sess_stats(ts)
        if s is None:
            continue
        allgaps.append(s["gaps"])
        fans.append(s["fan"]); acs.append(s["ac"]); gcvs.append(s["gcv"])
    gaps = np.concatenate(allgaps) if allgaps else np.array([])
    np.save(os.path.join(OUT, f"gap_pool_{name}.npy"), gaps)
    def med(x):
        return round(float(np.nanmedian(x)), 2) if x else float("nan")
    print(name, "sessions", len(allgaps), "gaps", len(gaps),
          "fan_med", med(fans), "ac_med", med(acs), "gcv_med", med(gcvs))
print("done")

"""CTU-13 label sensitivity: Normal-only, Background-only, excluding infected hosts."""
import csv, glob, math
import numpy as np
from collections import defaultdict
from datetime import datetime
from scipy.stats import chi2

ALPHA = 0.008
LOGTHR = math.log(1 / ALPHA)
RS = [0.5, 1.0, 2.0, 4.0, 8.0]
CLIP = 20.0


def split(h):
    return sum(h.encode()) % 5


def log_emix(ts, lam0):
    u = lam0 / 3600.0 * (np.asarray(ts) - ts[0])
    g = np.maximum(np.diff(u), 1e-9)
    le = np.logaddexp.reduce(np.array([np.log1p(r) - r * g for r in RS]), axis=0) - math.log(len(RS))
    return le


def run(variant, use_normal, use_background, exclude_infected):
    pairs = defaultdict(list); dur = {}; infected = set()
    for f in sorted(glob.glob(r'F:\dataset\CTU-13-Dataset\**\*.binetflow', recursive=True)):
        scen = f.split("\\")[-2]
        times = []
        rows = []
        with open(f, errors="ignore") as fh:
            for row in csv.DictReader(fh):
                lab = row["Label"]
                keep = (use_normal and "Normal" in lab) or (use_background and "Background" in lab)
                if not keep:
                    if "Botnet" in lab:
                        if "From-Botnet" in lab:
                            infected.add(row["SrcAddr"].strip())
                        if "To-Botnet" in lab:
                            infected.add(row["DstAddr"].strip())
                    continue
                try:
                    t = datetime.strptime(row["StartTime"].strip(), "%Y/%m/%d %H:%M:%S.%f").timestamp()
                except Exception:
                    continue
                rows.append((t, row["SrcAddr"].strip(), row["DstAddr"].strip(), row["Dport"].strip()))
                times.append(t)
        if not times:
            continue
        dur[scen] = (max(times) - min(times)) / 3600.0
        for t, s, d, p in rows:
            if not s.startswith("147.32.84."):
                continue
            if exclude_infected and (s in infected or d in infected):
                continue
            pairs[(scen, s, d, p)].append(t)

    acc = defaultdict(lambda: [0.0, 0.0, 0]); gacc = [0.0, 0.0, 0]
    test = []
    for key, v in pairs.items():
        if len(v) < 100:
            continue
        scen, s, d, p = key
        v = np.sort(np.array(v))
        mid = v[0] + (v[-1] - v[0]) / 2.0
        warm = v[v < mid]; te = v[v >= mid]
        if len(warm) < 20 or len(te) < 10:
            continue
        Tw = max((warm[-1] - warm[0]) / 3600.0, 1e-3)
        lam = len(warm) / Tw
        le = log_emix(te, lam)
        e = np.minimum(np.exp(le), CLIP)
        sp = split(s)
        if sp == 3:
            for k in range(len(e)):
                gacc[0] += e[k]; gacc[1] += e[k] ** 2; gacc[2] += 1
        elif sp == 4:
            test.append((s, e, scen))
    if gacc[2] < 30:
        return None
    m = gacc[0] / gacc[2]; var = max(gacc[1] / gacc[2] - m * m, 0)
    nu = float(min(CLIP, max(1.0, m + 1.96 * math.sqrt(var / gacc[2]))))
    alarms = 0; hosts = set()
    for s, e, scen in test:
        logE = np.cumsum(e - math.log(nu))
        if logE.max() >= LOGTHR:
            alarms += 1; hosts.add(s)
    hd = 0.0
    for scen, d in dur.items():
        hs = set(k[1] for k in pairs if k[0] == scen and split(k[1]) == 4 and k[1].startswith("147.32.84."))
        hd += len(hs) * d / 24.0
    far = len(hosts) / max(hd, 1e-9)
    up = chi2.ppf(0.95, 2 * (len(hosts) + 1)) / (2 * max(hd, 1e-9))
    return dict(variant=variant, pairs=len(test), alarms=alarms, hosts=len(hosts),
                hd=hd, far=far, up=up, nu=nu)


for name, args in [
        ("Normal-only", (True, False, False)),
        ("Background-only", (False, True, False)),
        ("Background-only, excl infected", (False, True, True)),
        ("Normal+Background, excl infected", (True, True, True))]:
    r = run(name, *args)
    if r:
        print(f"{r['variant']:32s} pairs={r['pairs']:4d} alarms={r['alarms']:3d} hosts={r['hosts']:2d} "
              f"hd={r['hd']:6.1f} FAR={r['far']:.3f} up95={r['up']:.3f} nu={r['nu']:.2f}", flush=True)

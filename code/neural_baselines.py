"""Multi-seed CNN/GRU baselines under B0/B1 (5 seeds, mean +/- sd)."""
import json, os, math
import numpy as np
from collections import defaultdict
import torch
import torch.nn as nn

BASE = r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110"
CELLS = []
for prof in "A":
    for i in ["1800", "3600"]:
        for j in ["0", "30", "70"]:
            p = os.path.join(BASE, prof, f"{prof}_i{i}_j{j}", "labeled.jsonl")
            if os.path.exists(p):
                CELLS.append(p)

GAPS = np.load(r"F:\JNCA\work\gap_pool.npy")
WIN = 24 * 3600.0
L = 64
TARGET = 0.02
SEEDS = [0, 1, 2, 3, 4]
torch.set_num_threads(8)


def split(h):
    return sum(h.encode()) % 5


def load(path):
    pairs = defaultdict(list)
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r.get("ts") is None:
            continue
        pairs[(r["orig_h"], r["resp_h"], str(r.get("resp_p")))].append(
            (float(r["ts"]), r["label"]))
    return pairs


def inject(base, mu, rng):
    span = base[-1] - base[0]
    n = rng.poisson(mu * span)
    if n <= 0:
        return base
    g = rng.choice(GAPS, n, replace=True)
    g = g / g.mean() / mu
    t = base[0] + np.cumsum(g)
    t = t[t < base[-1]]
    return np.sort(np.concatenate([base, t]))


def seq_features(ts, lam0):
    ts = np.asarray(ts, float)
    g = np.diff(lam0 / 3600.0 * (ts - ts[0]))
    g = np.log1p(np.maximum(g, 1e-9))
    if len(g) >= L:
        g = g[:L]
    else:
        g = np.concatenate([g, np.zeros(L - len(g))])
    return g.astype(np.float32)


class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv1d(1, 16, 3, padding=1), nn.ReLU(),
            nn.Conv1d(16, 32, 3, padding=1), nn.ReLU(),
            nn.AdaptiveAvgPool1d(8), nn.Flatten(),
            nn.Linear(32 * 8, 1))
    def forward(self, x):
        return self.net(x.unsqueeze(1)).squeeze(1)


class GRU(nn.Module):
    def __init__(self):
        super().__init__()
        self.gru = nn.GRU(1, 32, batch_first=True)
        self.fc = nn.Linear(32, 1)
    def forward(self, x):
        out, _ = self.gru(x.unsqueeze(-1))
        return self.fc(out[:, -1, :]).squeeze(1)


def train(model, X, y, epochs=30):
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    lossf = nn.BCEWithLogitsLoss()
    Xt = torch.tensor(X); yt = torch.tensor(y, dtype=torch.float32)
    n = len(Xt)
    for _ in range(epochs):
        perm = torch.randperm(n)
        for i in range(0, n, 64):
            idx = perm[i:i+64]
            opt.zero_grad()
            loss = lossf(model(Xt[idx]), yt[idx])
            loss.backward(); opt.step()
    model.eval()
    return model


def score(model, X):
    with torch.no_grad():
        return model(torch.tensor(X)).numpy()


def main():
    pairs = []
    for p in CELLS:
        for (h, d, pc), v in load(p).items():
            ben = [t for t, lab in v if lab == "benign"]
            c2 = [t for t, lab in v if lab == "malicious_c2"]
            if len(ben) + len(c2) < 8:
                continue
            y = 1 if len(c2) >= max(4, 0.5 * (len(ben) + len(c2))) else 0
            base = np.sort(np.array(c2 if y else ben))
            if len(base) < 4:
                continue
            pairs.append({"h": h, "y": y, "ts": base,
                          "i": np.median(np.diff(base)) if len(base) > 1 else 3600.0})
    print("pairs", len(pairs), "pos", sum(x["y"] for x in pairs), flush=True)

    out = {}
    for rho in [0.2, 1.0, 5.0, 20.0]:
        for B in [0, 1]:
            acc = {"cnn": {"det": [], "far": []}, "gru": {"det": [], "far": []}}
            for seed in SEEDS:
                torch.manual_seed(seed); np.random.seed(seed)
                rng = np.random.default_rng(seed)
                X, y, grp = [], [], []
                for x in pairs:
                    mu = rho / max(x["i"], 1.0)
                    base = x["ts"]
                    ts = inject(base, mu, rng) if (rho > 0 and (x["y"] or B)) else base
                    ts = ts[(ts - ts[0]) <= WIN]
                    if len(ts) < 6:
                        continue
                    if x["y"]:
                        lam = mu * 3600.0
                    elif B:
                        mid = base[0] + (base[-1] - base[0]) / 2.0
                        warm = base[base < mid]
                        Tw = max((warm[-1] - warm[0]) / 3600.0, 1e-3) if len(warm) > 1 else 1.0
                        lam = len(warm) / Tw + mu * 3600.0
                    else:
                        lam = max(len(base) / max((base[-1]-base[0])/3600.0, 1e-3), 1e-3)
                    X.append(seq_features(ts, lam)); y.append(x["y"]); grp.append(split(x["h"]))
                X = np.array(X); y = np.array(y); grp = np.array(grp)
                for name, cls in [("cnn", CNN), ("gru", GRU)]:
                    det, far = [], []
                    for f in range(5):
                        c = (f + 1) % 5
                        tr = (grp != f) & (grp != c)
                        model = train(cls(), X[tr], y[tr])
                        cal = score(model, X[grp == c][y[grp == c] == 0])
                        if len(cal) == 0:
                            continue
                        tau = float(np.quantile(cal, 1 - TARGET))
                        s = score(model, X[grp == f]); yt = y[grp == f]
                        det.append(float(np.mean(s[yt == 1] >= tau)))
                        far.append(float(np.mean(s[yt == 0] >= tau)))
                    acc[name]["det"].append(np.mean(det))
                    acc[name]["far"].append(np.mean(far))
            row = {}
            for name in acc:
                d = np.array(acc[name]["det"]); f_ = np.array(acc[name]["far"])
                row[name] = {"det": round(float(d.mean()), 3), "det_sd": round(float(d.std(ddof=1)), 3),
                             "far": round(float(f_.mean()), 3), "far_sd": round(float(f_.std(ddof=1)), 3)}
            out[f"rho{rho}_B{B}"] = row
            print(f"rho={rho} B{B}", row, flush=True)
    json.dump(out, open(r"F:\JNCA\work\neural_baseline_results.json", "w"), indent=1)


if __name__ == "__main__":
    main()

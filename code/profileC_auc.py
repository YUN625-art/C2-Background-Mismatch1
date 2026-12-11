# -*- coding: utf-8 -*-
import json, glob, re
import numpy as np
from sklearn.metrics import roc_auc_score

root = r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110\C"
paths = sorted(glob.glob(root + r"\**\labeled.jsonl", recursive=True))
out = []
for p in paths:
    rs = [json.loads(l) for l in open(p, encoding="utf-8")]
    y = np.array([1 if r["label"] == "malicious_c2" else 0 for r in rs])
    if y.sum() == 0 or y.sum() == len(y):
        continue
    keys = [k for k in rs[0] if k not in ("ts", "orig_h", "resp_h", "resp_p", "label", "proto", "service", "conn_state")]
    best = 0.0
    for k in keys:
        try:
            x = np.array([np.log1p(max(float(r.get(k) or 0), 0)) if isinstance(r.get(k), (int, float)) else np.nan for r in rs])
        except Exception:
            continue
        if not np.all(np.isfinite(x)) or np.nanstd(x) == 0:
            continue
        try:
            a = roc_auc_score(y, x)
            best = max(best, a, 1 - a)
        except Exception:
            pass
    cell = p.split("\\")[-2]
    out.append((cell, round(best, 3)))

print("cells", len(out))
vals = [v for _, v in out]
print("min", min(vals), "max", max(vals))
for c, v in out:
    print(c, v)

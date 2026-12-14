import json, glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from sklearn.metrics import roc_auc_score

root = r"F:\dataset\TQH-C2\CSV"
paths = []
for base in [root + r"\TQH-C2_labels_D\D", root + r"\TQH-C2_labels_v110"]:
    paths += glob.glob(base + r"\**\labeled.jsonl", recursive=True)

feats = ["orig_bytes", "duration", "resp_bytes"]
rows = []
for p in sorted(paths):
    cell = p.split("\\")[-2]
    rs = [json.loads(l) for l in open(p, encoding="utf-8")]
    y = np.array([1 if r["label"] == "malicious_c2" else 0 for r in rs])
    if y.sum() == 0 or y.sum() == len(y):
        continue
    aucs = []
    for f in feats:
        x = np.array([np.log1p(max(r.get(f) or 0, 0)) for r in rs])
        try:
            a = roc_auc_score(y, x)
        except Exception:
            a = 0.5
        aucs.append(max(a, 1 - a))
    import re
    m = re.search(r"_i(\d+)_j(\d+)", cell)
    interval = int(m.group(1)) if m else 0
    jitter = int(m.group(2)) if m else 0
    rows.append((cell[0], interval, jitter, cell, aucs))

order_i = {30: 0, 300: 1, 1800: 2, 3600: 3}
profiles = ["A", "B", "C", "D"]
fig, axes = plt.subplots(2, 2, figsize=(7.2, 3.9), dpi=300)
norm = Normalize(vmin=0.5, vmax=1.0)
im = None
for ax, prof in zip(axes.flat, profiles):
    sub = [r for r in rows if r[0] == prof]
    sub.sort(key=lambda r: (order_i.get(r[1], 9), r[2]))
    mat = np.array([r[4] for r in sub])
    im = ax.imshow(mat, aspect="auto", cmap="Blues", norm=norm)
    ax.set_yticks(range(len(sub)))
    ax.set_yticklabels([f"{r[1]} s / {r[2]}" for r in sub], fontsize=4.4)
    ax.set_xticks(range(3))
    ax.set_xticklabels(["orig bytes", "duration", "resp bytes"], fontsize=5.6)
    ax.set_title(f"Profile {prof}", fontsize=6.8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=3.4,
                    color="white" if v > 0.9 else "black")
fig.subplots_adjust(right=0.88, hspace=0.55, wspace=0.42)
cax = fig.add_axes([0.90, 0.16, 0.018, 0.66])
cb = fig.colorbar(im, cax=cax, ticks=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
cb.set_label("max(AUC, 1-AUC)", fontsize=5.5)
cb.ax.tick_params(labelsize=4.8)
fig.savefig(r"F:\JNCA\paper\figs_en\figS1_auc.pdf", bbox_inches="tight", dpi=400)
fig.savefig(r"F:\JNCA\paper\figs_en\figS1_auc.png", bbox_inches="tight", dpi=600)
print("ok")

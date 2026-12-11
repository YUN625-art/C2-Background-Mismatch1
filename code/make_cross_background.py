# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

bgs = ["CTU-13", "CTU-SME-11", "CIC-IDS2017"]
fixed_b0 = [0.350, 0.806, 0.050]
fixed_b1 = [0.039, 0.072, 0.011]
glrt_b0 = [0.411, 0.833, 0.050]
glrt_b1 = [0.022, 0.056, 0.017]

x = np.arange(len(bgs))
w = 0.36
fig, ax = plt.subplots(figsize=(3.5, 2.5), dpi=300)
ax.bar(x - w/2, fixed_b0, w, label="FixedLR B0", color="#0072B2")
ax.bar(x + w/2, fixed_b1, w, label="FixedLR B1", color="#56B4E9")
ax.bar(x - w/2, glrt_b0, w, bottom=fixed_b0, color="#D55E00", alpha=0.8, label="GLRT B0")
ax.bar(x + w/2, glrt_b1, w, bottom=fixed_b1, color="#E69F00", alpha=0.8, label="GLRT B1")
ax.set_xticks(x); ax.set_xticklabels(bgs, fontsize=6.5)
ax.set_ylabel("24 h detection probability", fontsize=6.5)
ax.set_ylim(0, 1.15)
ax.legend(fontsize=5.2, frameon=False, ncol=2)
ax.tick_params(labelsize=6)
fig.tight_layout()
fig.savefig(r"F:\JNCA\paper\figs_en\fig6.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(r"F:\JNCA\paper\figs_en\fig6.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
print("fig6 ok")

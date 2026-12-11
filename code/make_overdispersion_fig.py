# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

cv = [0.5, 1, 2, 4, 8, 16]
fixed_b0 = [0.0, 0.128, 0.578, 0.878, 0.961, 0.983]
fixed_b1 = [0.017, 0.033, 0.017, 0.033, 0.011, 0.0]
glrt_b0 = [0.006, 0.356, 0.794, 0.950, 0.972, 0.994]
glrt_b1 = [0.261, 0.044, 0.022, 0.022, 0.017, 0.0]

fig, ax = plt.subplots(figsize=(3.5, 2.3), dpi=300)
ax.plot(cv, fixed_b0, "o-", color="#0072B2", label="FixedLR B0")
ax.plot(cv, fixed_b1, "o-", color="#0072B2", ls="--", label="FixedLR B1")
ax.plot(cv, glrt_b0, "s-", color="#D55E00", label="GLRT B0")
ax.plot(cv, glrt_b1, "s-", color="#D55E00", ls="--", label="GLRT B1")
ax.set_xscale("log", base=2)
ax.set_xticks(cv); ax.set_xticklabels([str(c) for c in cv])
ax.set_xlabel("Injected-background gap CV")
ax.set_ylabel("24 h detection")
ax.set_ylim(0, 1)
ax.legend(fontsize=5.5, frameon=False, ncol=2)
ax.tick_params(labelsize=6)
ax.set_title(r"$\rho = 20$", fontsize=7)
fig.tight_layout(pad=0.3)
fig.savefig(r"F:\JNCA\paper\figs_en\fig10.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(r"F:\JNCA\paper\figs_en\fig10.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
print("fig10 ok")

# -*- coding: utf-8 -*-
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open(r"F:\JNCA\work\seq_stats.json", encoding="utf-8"))
groups = [
    ("B0 positive", d["B0"]["pos"]["counts"], "#0072B2"),
    ("B0 negative", d["B0"]["neg"]["counts"], "#56B4E9"),
    ("B1 positive", d["B1"]["pos"]["counts"], "#D55E00"),
    ("B1 negative", d["B1"]["neg"]["counts"], "#E69F00"),
]
fig, ax = plt.subplots(figsize=(3.5, 2.3), dpi=300)
bins = range(0, 700, 40)
for name, vals, c in groups:
    ax.hist(vals, bins=bins, alpha=0.55, label=name, color=c, edgecolor="none")
ax.set_xlabel("Events per sequence")
ax.set_ylabel("Count")
ax.legend(fontsize=5.5, frameon=False)
ax.tick_params(labelsize=6)
ax.set_title(r"$\rho = 20$, CTU-13 background", fontsize=7)
fig.tight_layout(pad=0.3)
fig.savefig(r"F:\JNCA\paper\figs_en\figS2_counts.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(r"F:\JNCA\paper\figs_en\figS2_counts.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
print("ok")

import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open(r"F:\JNCA\work\crossfit_detection_ctu.json"))
rhos = [0.2, 1.0, 5.0, 20.0]
colors = {"fixedLR": "#0072B2", "GLRT": "#009E73", "eproc": "#D55E00"}
labels = {"fixedLR": "FixedLR", "GLRT": "GLRT", "eproc": "LR mixture"}

# Figure 3: detection vs rho, B0 dashed / B1 solid
fig, ax = plt.subplots(figsize=(3.5, 2.8), dpi=300)
for m in ["fixedLR", "GLRT", "eproc"]:
    b1 = [d[f"A_rho{r}_B1"][m]["det24"] for r in rhos]
    b0 = [d[f"A_rho{r}_B0"][m]["det24"] for r in rhos]
    ax.plot(rhos, b1, "o-", color=colors[m], ms=3, lw=1.0, label=labels[m] + " B1")
    ax.plot(rhos, b0, "s--", color=colors[m], ms=2.5, lw=0.8, alpha=0.7, label=labels[m] + " B0")
ax.set_xscale("log"); ax.set_xticks(rhos); ax.set_xticklabels(["0.2", "1", "5", "20"], fontsize=6)
ax.set_xlabel(r"Background-to-C2 ratio $\rho$", fontsize=6.5)
ax.set_ylabel("Detection probability within 24 h", fontsize=6.5)
ax.tick_params(labelsize=6); ax.set_ylim(0, 1.05); ax.grid(alpha=0.25)
ax.legend(fontsize=4.6, frameon=False, ncol=2, loc="lower left")
fig.tight_layout()
fig.savefig(r"F:\JNCA\paper\figs_en\fig4.pdf", bbox_inches="tight")
fig.savefig(r"F:\JNCA\paper\figs_en\fig4.png", bbox_inches="tight", dpi=300)
plt.close(fig)

# Figure 4: cumulative detection vs window, 2x2 panels
wins = [1, 3, 6, 12, 24]
fig, axes = plt.subplots(2, 2, figsize=(3.5, 3.4), dpi=300, sharey=True)
for ax, r in zip(axes.flat, rhos):
    for m in ["fixedLR", "GLRT", "eproc"]:
        y = [d[f"A_rho{r}_B1"][m][f"det{w}"] for w in wins]
        ax.plot(wins, y, "o-", color=colors[m], ms=2.5, lw=1.0, label=labels[m])
    ax.set_title(f"$\\rho={r:g}$", fontsize=5.8)
    ax.set_xticks(wins); ax.tick_params(labelsize=5.2)
    ax.set_ylim(0, 1.05); ax.grid(alpha=0.25)
for ax in axes[:, 0]:
    ax.set_ylabel("Cumulative detection probability", fontsize=5.5)
for ax in axes[1, :]:
    ax.set_xlabel("Observation window (h)", fontsize=5.5)
axes[0, 0].legend(fontsize=4.2, frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(r"F:\JNCA\paper\figs_en\fig5.pdf", bbox_inches="tight")
fig.savefig(r"F:\JNCA\paper\figs_en\fig5.png", bbox_inches="tight", dpi=300)
plt.close(fig)
print("f3/f4 ok")

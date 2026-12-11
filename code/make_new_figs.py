# -*- coding: utf-8 -*-
"""Generate Figures 6-9 (redesigned cross-background, diagnostic heatmap,
forest plot, connected dot plot)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = r"F:\JNCA\paper\figs_en"
plt.rcParams.update({"font.size": 6, "axes.labelsize": 6.5, "axes.titlesize": 7,
                     "xtick.labelsize": 6, "ytick.labelsize": 6})

# ---------- Figure 6: dumbbell B0/B1 ----------
bgs = ["CTU-13", "CTU-SME-11", "CIC-IDS2017"]
fixed_b0 = [0.533, 0.894, 0.050]; fixed_b1 = [0.039, 0.067, 0.011]
glrt_b0 = [0.744, 0.950, 0.078]; glrt_b1 = [0.022, 0.050, 0.017]

fig, axes = plt.subplots(1, 2, figsize=(3.6, 2.0), dpi=300, sharey=True)
for ax, (b0, b1, title) in zip(axes,
                               [(fixed_b0, fixed_b1, "(a) FixedLR"), (glrt_b0, glrt_b1, "(b) GLRT")]):
    y = np.arange(len(bgs))[::-1]
    for yi, (v0, v1) in zip(y, zip(b0, b1)):
        ax.plot([v1, v0], [yi, yi], color="0.6", lw=1.2, zorder=1)
    ax.scatter(b1, y, s=18, color="#56B4E9", label="B1 (matched)", zorder=2)
    ax.scatter(b0, y, s=18, color="#0072B2", label="B0 (mismatched)", zorder=2)
    ax.set_yticks(y); ax.set_yticklabels(bgs)
    ax.set_xlim(0, 1); ax.set_xlabel("24 h detection probability")
    ax.set_title(title)
axes[0].legend(fontsize=5, frameon=False, loc="lower right")
axes[1].set_ylabel("")
fig.tight_layout(pad=0.3)
fig.savefig(OUT + r"\fig6.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(OUT + r"\fig6.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
plt.close(fig)

# ---------- Figure 7: diagnostic heatmap ----------
# rows: background x score (Count/Disp/Full), columns: rho5 B0/B1, rho20 B0/B1
data = {
    ("CTU-13", "Count"): (1.000, 0.000, 1.000, 0.000),
    ("CTU-13", "Disp"):  (0.000, 0.011, 0.000, 0.000),
    ("CTU-13", "Full"):  (0.617, 0.117, 0.533, 0.039),
    ("CTU-SME-11", "Count"): (0.994, 0.000, 1.000, 0.000),
    ("CTU-SME-11", "Disp"):  (0.000, 0.117, 0.000, 0.022),
    ("CTU-SME-11", "Full"):  (0.839, 0.022, 0.894, 0.067),
    ("CIC-IDS2017", "Count"): (1.000, 0.000, 1.000, 0.000),
    ("CIC-IDS2017", "Disp"):  (0.000, 0.000, 0.000, 0.000),
    ("CIC-IDS2017", "Full"):  (0.039, 0.028, 0.050, 0.011),
}
bg_names = ["CTU-13", "CTU-SME-11", "CIC-IDS2017"]
score_names = ["Count", "Disp", "Full"]
M = np.zeros((9, 4))
for i, bg in enumerate(bg_names):
    for j, sc in enumerate(score_names):
        M[i * 3 + j] = data[(bg, sc)]
fig = plt.figure(figsize=(3.9, 2.8), dpi=300)
ax5 = fig.add_axes([0.30, 0.13, 0.22, 0.70])
ax20 = fig.add_axes([0.56, 0.13, 0.22, 0.70])
cax = fig.add_axes([0.86, 0.17, 0.028, 0.62])
for ax, rho, panel in [(ax5, 5, M[:, :2]), (ax20, 20, M[:, 2:])]:
    im = ax.imshow(panel, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["B0", "B1"])
    ax.set_title(rf"$\rho = {rho}$", fontsize=7, pad=4)
    for i in range(9):
        for j in range(2):
            v = panel[i, j]
            ax.text(j, i, f"{v:.2f}" if v > 0 else "0", ha="center", va="center",
                    fontsize=5, color="white" if v > 0.45 else "#0b2d4a")
ax5.set_yticks(range(9))
ax5.set_yticklabels([f"{bg}  {sc}" for bg in bg_names for sc in score_names], fontsize=5.5)
ax20.set_yticks([])
cb = fig.colorbar(im, cax=cax)
cb.set_label("24 h detection", fontsize=6)
cb.ax.tick_params(labelsize=5.5)
fig.text(0.5, 0.94, "Diagnostic score comparison (B0/B1)", ha="center", fontsize=7)
fig.savefig(OUT + r"\fig7.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(OUT + r"\fig7.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
plt.close(fig)

# ---------- Figure 8: forest plot ----------
rows = [
    ("CTU-13 FixedLR", 0.533, (0.333, 0.700)),
    ("CTU-13 GLRT", 0.833, (0.667, 0.933)),
    ("CTU-SME-11 FixedLR", 0.800, (0.633, 0.933)),
    ("CTU-SME-11 GLRT", 0.867, (0.733, 0.967)),
    ("CIC-IDS2017 FixedLR", -0.033, (-0.167, 0.067)),
    ("CIC-IDS2017 GLRT", -0.033, (-0.167, 0.100)),
]
fig, ax = plt.subplots(figsize=(3.4, 2.0), dpi=300)
y = np.arange(len(rows))[::-1]
for yi, (name, dP, (lo, hi)) in zip(y, rows):
    ax.plot([lo, hi], [yi, yi], color="#0072B2", lw=1.6)
    ax.scatter([dP], [yi], s=16, color="#0072B2", zorder=3)
ax.axvline(0, color="0.4", lw=0.8, ls="--")
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows])
ax.set_xlabel(r"$\Delta P_D$ (B0 − B1)")
ax.set_xlim(-0.3, 1.05)
ax.set_title("Host-cluster bootstrap, 95% CI")
fig.tight_layout(pad=0.3)
fig.savefig(OUT + r"\fig8.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(OUT + r"\fig8.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
plt.close(fig)

# ---------- Figure 9: connected dot plot ----------
conds = ["B0", "Count-matched", "B1"]
vals = {
    ("FixedLR", 5): [0.617, 0.544, 0.117],
    ("GLRT", 5): [0.794, 0.617, 0.111],
    ("FixedLR", 20): [0.611, 0.456, 0.039],
    ("GLRT", 20): [0.783, 0.594, 0.022],
}
fig, axes = plt.subplots(2, 2, figsize=(3.8, 2.8), dpi=300, sharex=True)
panels = [("FixedLR", 5, axes[0, 0], "(a) FixedLR, ρ=5"),
          ("GLRT", 5, axes[0, 1], "(b) GLRT, ρ=5"),
          ("FixedLR", 20, axes[1, 0], "(c) FixedLR, ρ=20"),
          ("GLRT", 20, axes[1, 1], "(d) GLRT, ρ=20")]
x = np.arange(3)
for key, rho, ax, title in panels:
    v = vals[(key, rho)]
    ax.plot(x, v, "o-", color="#0072B2", lw=1.2, markersize=4)
    ax.set_xticks(x); ax.set_xticklabels(conds, fontsize=5.5)
    ax.set_ylim(0, 1); ax.set_title(title, fontsize=6.5)
    if ax.get_subplotspec().is_first_col():
        ax.set_ylabel("24 h detection")
fig.tight_layout(pad=0.4)
fig.savefig(OUT + r"\fig9.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(OUT + r"\fig9.png", bbox_inches="tight", pad_inches=0.02, dpi=300)
plt.close(fig)
print("figs 6-9 ok")

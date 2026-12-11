# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"F:\JNCA\paper\en_manuscript.md")
t = p.read_text(encoding="utf-8")

# 3.1 background stats: append two new pools
old = "The hourly-count dispersion of TQH-C2 background is therefore close to"
new = ("Two further public backgrounds were used for replication. Per-session medians for CTU-SME-11 are a Fano factor of 92.13, a lag-1 autocorrelation of 0.45 and a gap coefficient of variation of 2.52; for CIC-IDS2017 the corresponding values are 506.99, 0.00 and 21.85. "
       "The hourly-count dispersion of TQH-C2 background is therefore close to")
assert old in t
t = t.replace(old, new, 1)

# Data availability
old2 = "TQH-C2 is available from Zenodo at https://doi.org/10.5281/zenodo.23902887 under its original license."
new2 = ("TQH-C2 is available from Zenodo at https://doi.org/10.5281/zenodo.23902887 under its original license; "
        "CTU-SME-11 is available from Zenodo at https://doi.org/10.5281/zenodo.7958258; "
        "CIC-IDS2017 is available from the Canadian Institute for Cybersecurity at https://www.unb.ca/cic/datasets/ids-2017.html.")
assert old2 in t
t = t.replace(old2, new2, 1)

# contributions: add cross-background
old3 = "using cross-fitted host splits, paired confidence intervals, restricted mean survival time and block resampling."
new3 = "using cross-fitted host splits, paired confidence intervals, restricted mean survival time, block resampling and cross-background replication with three benign background pools."
assert old3 in t
t = t.replace(old3, new3, 1)

p.write_text(t, encoding="utf-8")
print("ok")

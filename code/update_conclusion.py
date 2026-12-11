# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"F:\JNCA\paper\en_manuscript.md")
t = p.read_text(encoding="utf-8")

old = ("A Poisson analysis explains the direction of these effects, and the block-resampling experiment further shows that detection probabilities remain low under matched conditions at high background-to-C2 ratios. "
       "Background construction and null estimation should therefore be reported explicitly. The findings are limited to profile A of TQH-C2 and the semi-synthetic conditions considered here; the magnitude of these effects in operational networks remains unknown.")
new = ("A Poisson analysis explains the direction of these effects, and the block-resampling experiment further shows that detection probabilities remain low under matched conditions at high background-to-C2 ratios. "
       "Cross-background replication confirms the effect with CTU-13 and CTU-SME-11 backgrounds but not with the strongly overdispersed CIC-IDS2017 background, and a count-matched control indicates that the count cue dominates at high background ratios while temporal structure matters at lower ratios. "
       "Background construction, null estimation and the temporal structure of the background pool should therefore be reported explicitly. The findings are limited to profile A of TQH-C2 and the semi-synthetic conditions considered here; the magnitude of these effects in operational networks remains unknown.")
assert old in t
t = t.replace(old, new, 1)
p.write_text(t, encoding="utf-8")
print("ok")

# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"F:\JNCA\paper\en_manuscript.md")
t = p.read_text(encoding="utf-8")

sec = r"""
### 6.6 Cross-background replication and count-bias control

The results so far use background resampled from CTU-13. To test whether the protocol effect depends on that particular background, we rebuilt the background pool from two further public sources: CTU-SME-11 [@CTUSME11], an enterprise-style capture whose benign flows span eleven devices over seven days, and CIC-IDS2017 [@CICIDS2017], whose benign working-hours traffic is strongly overdispersed. We repeated the cross-fitted B0/B1 experiment with each pool at ρ = 20; Figure 6 and Table 8 report the 24 h detection probabilities.

![Figure 6](figs_en/fig6.png)

**Figure 6. Cross-background B0/B1 detection at ρ = 20.** CTU-13, CTU-SME-11 and CIC-IDS2017 denote the benign gap pool used for background injection.

**Table 8. Cross-background B0/B1 detection at ρ = 20 (24 h detection; FAR = empirical false-alarm proportion).**

| Background | FixedLR B0 | FixedLR B1 | FixedLR FAR | GLRT B0 | GLRT B1 | GLRT FAR |
|---|---|---|---|---|---|---|
| CTU-13 | 0.350 | 0.039 | 0.022 / 0.023 | 0.411 | 0.022 | 0.022 / 0.020 |
| CTU-SME-11 | 0.806 | 0.072 | 0.022 / 0.020 | 0.833 | 0.056 | 0.022 / 0.020 |
| CIC-IDS2017 | 0.050 | 0.011 | 0.022 / 0.021 | 0.050 | 0.017 | 0.022 / 0.022 |

The CTU-13 and CTU-SME-11 pools reproduce a large B0/B1 gap, while the CIC-IDS2017 pool does not: its background is so bursty that the injected background under B0 no longer provides a clean rate or count cue, and detection stays low under both protocols. This shows that the magnitude of the background-mismatch effect depends on the temporal structure of the background, not only on its rate.

To separate the count cue from temporal structure, we added a count-matched control. Under B0, positives receive CTU-13 background as before; negatives receive a background injected at the same rate but drawn from the CIC-IDS2017 pool, so the two classes have the same expected event count but different temporal structure.

**Table 9. Count-matched control (24 h detection; FAR = empirical false-alarm proportion).**

| ρ | Condition | FixedLR det. | FixedLR FAR | GLRT det. | GLRT FAR |
|---|---|---|---|---|---|
| 5 | B0 (unmatched) | 0.617 | 0.023 | 0.828 | 0.026 |
| 5 | Count-matched | 0.706 | 0.023 | 0.856 | 0.026 |
| 5 | B1 (matched) | 0.117 | 0.021 | 0.111 | 0.022 |
| 20 | B0 (unmatched) | 0.533 | 0.023 | 0.744 | 0.026 |
| 20 | Count-matched | 0.000 | 0.021 | 0.000 | 0.024 |
| 20 | B1 (matched) | 0.039 | 0.022 | 0.022 | 0.020 |

At ρ = 20, matching the expected event count removes nearly all of the B0 inflation: detection falls from 0.533/0.744 to 0.000. At ρ = 5, in contrast, the inflation persists under count matching (0.706/0.856), which indicates that a temporal-structure cue, rather than a pure count cue, is still available at lower background intensities. The count-matched condition is a diagnostic control, not a proposed deployment configuration, because it assumes that an alternative background pool can be selected without knowing the C2 events.

"""

anchor = "\n\n## 7. Discussion"
assert anchor in t
t = t.replace(anchor, sec + anchor, 1)
p.write_text(t, encoding="utf-8")
print("ok")

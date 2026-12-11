# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"F:\JNCA\paper\en_manuscript.md")
t = p.read_text(encoding="utf-8")

old8 = """**Table 8. Cross-background B0/B1 detection at ρ = 20 (24 h detection; FAR = empirical false-alarm proportion).**

| Background | FixedLR B0 | FixedLR B1 | FixedLR FAR | GLRT B0 | GLRT B1 | GLRT FAR |
|---|---|---|---|---|---|---|
| CTU-13 | 0.350 | 0.039 | 0.022 / 0.023 | 0.411 | 0.022 | 0.022 / 0.020 |
| CTU-SME-11 | 0.806 | 0.072 | 0.022 / 0.020 | 0.833 | 0.056 | 0.022 / 0.020 |
| CIC-IDS2017 | 0.050 | 0.011 | 0.022 / 0.021 | 0.050 | 0.017 | 0.022 / 0.022 |"""

new8 = """**Table 8. Cross-background B0/B1 detection at ρ = 20 (24 h detection; each cell: B0 / B1, with FAR in parentheses).**

| Background | FixedLR | GLRT |
|---|---|---|
| CTU-13 | 0.350 / 0.039 (0.022 / 0.023) | 0.411 / 0.022 (0.022 / 0.020) |
| CTU-SME-11 | 0.806 / 0.072 (0.022 / 0.020) | 0.833 / 0.056 (0.022 / 0.020) |
| CIC-IDS2017 | 0.050 / 0.011 (0.022 / 0.021) | 0.050 / 0.017 (0.022 / 0.022) |"""

assert old8 in t
t = t.replace(old8, new8, 1)

old9 = """**Table 9. Count-matched control (24 h detection; FAR = empirical false-alarm proportion).**

| ρ | Condition | FixedLR det. | FixedLR FAR | GLRT det. | GLRT FAR |
|---|---|---|---|---|---|
| 5 | B0 (unmatched) | 0.617 | 0.023 | 0.828 | 0.026 |
| 5 | Count-matched | 0.706 | 0.023 | 0.856 | 0.026 |
| 5 | B1 (matched) | 0.117 | 0.021 | 0.111 | 0.022 |
| 20 | B0 (unmatched) | 0.533 | 0.023 | 0.744 | 0.026 |
| 20 | Count-matched | 0.000 | 0.021 | 0.000 | 0.024 |
| 20 | B1 (matched) | 0.039 | 0.022 | 0.022 | 0.020 |"""

new9 = """**Table 9. Count-matched control (24 h detection; FAR in parentheses).**

| ρ | Condition | FixedLR | GLRT |
|---|---|---|---|
| 5 | B0 (unmatched) | 0.617 (0.023) | 0.828 (0.026) |
| 5 | Count-matched | 0.706 (0.023) | 0.856 (0.026) |
| 5 | B1 (matched) | 0.117 (0.021) | 0.111 (0.022) |
| 20 | B0 (unmatched) | 0.533 (0.023) | 0.744 (0.026) |
| 20 | Count-matched | 0.000 (0.021) | 0.000 (0.024) |
| 20 | B1 (matched) | 0.039 (0.022) | 0.022 (0.020) |"""

assert old9 in t
t = t.replace(old9, new9, 1)
p.write_text(t, encoding="utf-8")
print("ok")

# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"F:\JNCA\paper\en_manuscript.md")
t = p.read_text(encoding="utf-8")

t = t.replace(
    "# Background Mismatch in Sequential C2 Detection: An Information-Theoretic and Empirical Study",
    "# Reliable Evaluation of Sequential C2 Detection under Background Heterogeneity: Disentangling Count, Temporal, and Null-Model Biases",
    1)

# add cross-background sentence to abstract (after S3 oracle sentence, before retrospective)
old = "Using an oracle benign-only pre-window yielded 0.6–7.8% matched and 45.0–98.3% mismatched detection."
new = ("Using an oracle benign-only pre-window yielded 0.6–7.8% matched and 45.0–98.3% mismatched detection. "
       "Cross-background replication with CTU-SME-11 and CIC-IDS2017 shows that the effect depends on the temporal structure of the background, and a count-matched control separates the count cue from timing.")
assert old in t
t = t.replace(old, new, 1)

p.write_text(t, encoding="utf-8")
print("ok")

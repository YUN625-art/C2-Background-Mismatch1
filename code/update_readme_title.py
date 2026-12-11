# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"F:\JNCA\GitHub\README.md")
t = p.read_text(encoding="utf-8")
t = t.replace("Background Mismatch in Sequential C2 Detection", "Reliable Evaluation of Sequential C2 Detection under Background Heterogeneity")
t = t.replace("> **Background Mismatch in Sequential C2 Detection: An Information-Theoretic and Empirical Study**",
              "> **Reliable Evaluation of Sequential C2 Detection under Background Heterogeneity: Disentangling Count, Temporal, and Null-Model Biases**")
t = t.replace("| CIC-IoT2023 | Canadian Institute for Cybersecurity, <https://www.unb.ca/cic/datasets/iotdataset-2023.html> |",
              "| CIC-IoT2023 | Canadian Institute for Cybersecurity, <https://www.unb.ca/cic/datasets/iotdataset-2023.html> |\n| CTU-SME-11 | Zenodo, DOI [10.5281/zenodo.7958258](https://doi.org/10.5281/zenodo.7958258) |\n| CIC-IDS2017 | Canadian Institute for Cybersecurity, <https://www.unb.ca/cic/datasets/ids-2017.html> |")
p.write_text(t, encoding="utf-8")
print("ok")

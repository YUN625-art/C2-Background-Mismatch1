# -*- coding: utf-8 -*-
from docx import Document

files = [r"F:\JNCA\paper\Cover_Letter.docx", r"F:\JNCA\paper\CoSec_Submission\Cover_Letter.docx"]
new_title = "Reliable Evaluation of Sequential C2 Detection under Background Heterogeneity: Disentangling Count, Temporal, and Null-Model Biases"

for f in files:
    d = Document(f)
    for p in d.paragraphs:
        s = p.text
        if s.startswith("We would like to submit our manuscript entitled"):
            for r in p.runs:
                r.text = ""
            p.runs[0].text = f"We would like to submit our manuscript entitled {new_title} for consideration in Journal of Network and Computer Applications."
        elif "Computers & Security" in s:
            p.text = s.replace("Computers & Security", "Journal of Network and Computer Applications")
        elif s.startswith("Our results are based on six statistical detectors"):
            p.text = ("Our results are based on six statistical detectors, fixed-window neural baselines, a count-only reference, cross-fitted host splits, three benign background pools (CTU-13, CTU-SME-11, CIC-IDS2017), a count-matched control and multiple observation horizons. "
                      "The manuscript also reports a protocol audit of eight representative C2/beaconing papers.")
        elif s.startswith("Rather than proposing another machine-learning detector"):
            p.text = ("Rather than proposing another machine-learning detector, the manuscript develops a reproducible evaluation framework for sequential network intrusion detection: it disentangles count bias, temporal background mismatch and null-model estimation bias, and validates the resulting protocol across datasets. "
                      "We believe this perspective is relevant to the readership of Journal of Network and Computer Applications.")
    d.save(f)
print("ok")

# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"F:\JNCA\paper\latex\references.bib")
t = p.read_text(encoding="utf-8")
add = r"""
@misc{CTUSME11,
  author = {Bendl, {\v{S}}. and Valeros, V. and Garcia, S.},
  title = {{CTU-SME-11: a labeled dataset with real benign and malicious network traffic mimicking a small medium-size enterprise environment}},
  year = {2023},
  howpublished = {Zenodo dataset},
  doi = {10.5281/zenodo.7958258},
}

@inproceedings{CICIDS2017,
  author = {Sharafaldin, I. and Lashkari, A.H. and Ghorbani, A.A.},
  title = {{Toward generating a new intrusion detection dataset and intrusion traffic characterization}},
  year = {2018},
  booktitle = {Proc. 4th Int. Conf. Information Systems Security and Privacy (ICISSP)},
  pages = {108--116},
  doi = {10.5220/0006639801080116},
}
"""
p.write_text(t.rstrip() + "\n\n" + add.strip() + "\n", encoding="utf-8")
print("ok")

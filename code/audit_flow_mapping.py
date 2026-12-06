import json, glob, os, csv
import numpy as np
from collections import defaultdict
from datetime import datetime

def load_cell(path):
    rows=[json.loads(l) for l in open(path,encoding='utf-8')]
    return rows

cases = [
 ("A","A_i3600_j70", r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110\A\A_i3600_j70\labeled.jsonl"),
 ("A","A_i1800_j70", r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110\A\A_i1800_j70\labeled.jsonl"),
 ("A","A_i300_j0",  r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_v110\A\A_i300_j0\labeled.jsonl"),
 ("D","D_i3600_j70", r"F:\dataset\TQH-C2\CSV\TQH-C2_labels_D\D\D_i3600_j70\labeled.jsonl"),
]
for prof, cell, p in cases:
    rows=load_cell(p)
    c2=[r for r in rows if r['label']=='malicious_c2']
    hosts=defaultdict(list)
    for r in c2:
        hosts[r['orig_h']].append(r['ts'])
    per_host=[len(v) for v in hosts.values()]
    gaps=[]
    for h,v in hosts.items():
        v=sorted(v)
        if len(v)>=2:
            g=np.diff(v); gaps.extend(g.tolist())
    gaps=np.array(gaps)
    print(f"{cell}: C2flows={len(c2)} victims={len(hosts)} flows/victim={np.mean(per_host):.1f} "
          f"gap_med={np.median(gaps):.0f}s gap_p10={np.percentile(gaps,10):.0f} gap_p90={np.percentile(gaps,90):.0f}")
    # top gap modes
    vals,counts=np.unique(np.round(gaps/10)*10,return_counts=True)
    top=vals[np.argsort(-counts)[:5]]
    print("   top gap modes(s):", top.tolist())

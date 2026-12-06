import json, glob
import numpy as np
from sklearn.metrics import roc_auc_score

root=r"F:\dataset\TQH-C2\CSV"
paths=[]
for base in [root+r"\TQH-C2_labels_D\D", root+r"\TQH-C2_labels_v110"]:
    paths += glob.glob(base+r"\**\labeled.jsonl", recursive=True)

feats=['orig_bytes','resp_bytes','duration','orig_pkts','resp_pkts']
out=[]
for p in sorted(paths):
    cell=p.split("\\")[-2]
    rs=[json.loads(l) for l in open(p,encoding='utf-8')]
    y=np.array([1 if r['label']=='malicious_c2' else 0 for r in rs])
    if y.sum()==0 or y.sum()==len(y): continue
    aucs={}
    for f in feats:
        x=np.array([np.log1p(max(r.get(f) or 0,0)) for r in rs])
        try: aucs[f]=roc_auc_score(y,x)
        except Exception: aucs[f]=np.nan
    best=max(aucs,key=lambda k: abs(aucs[k]-0.5))
    out.append((cell, len(rs), int(y.sum()), round(aucs['orig_bytes'],3), round(aucs['duration'],3),
                round(aucs['resp_bytes'],3), best, round(abs(aucs[best]-0.5)+0.5,3)))
out.sort()
print(f"{'cell':16s} {'n':>6s} {'c2':>5s} {'AUC_ob':>7s} {'AUC_dur':>8s} {'AUC_rb':>7s} {'best':>10s} {'AUC*':>6s}")
for r in out:
    print(f"{r[0]:16s} {r[1]:6d} {r[2]:5d} {r[3]:7.3f} {r[4]:8.3f} {r[5]:7.3f} {r[6]:>10s} {r[7]:6.3f}")
aucs=np.array([r[7] for r in out])
print("cells",len(out),"median best AUC",np.median(aucs),"frac>0.95",(aucs>0.95).mean())

import json, glob, os
from datetime import datetime
root=r"F:\dataset\TQH-C2\CSV"
man={}
for f in glob.glob(root+r"\**\manifest.json",recursive=True):
    m=json.load(open(f,encoding='utf-8'))
    s=datetime.fromisoformat(m['start_utc'].replace('Z','+00:00')); e=datetime.fromisoformat(m['end_utc'].replace('Z','+00:00'))
    man[m['capture_id']]=(e-s).total_seconds()/3600

paths=[]
for base in [root+r"\TQH-C2_labels_v110", root+r"\TQH-C2_labels_D\D"]:
    paths += glob.glob(base+r"\**\labeled.jsonl", recursive=True)

tot_use=0; tot_all=0; rows=[]
for p in sorted(paths):
    cell=p.split("\\")[-2]
    rs=[json.loads(l) for l in open(p,encoding='utf-8')]
    hosts=set(r['orig_h'] for r in rs)
    cid=rs[0].get('capture_id')
    dur=man.get(cid,0)
    hd=len(hosts)*dur/24
    rows.append((cell,len(hosts),round(dur,1),round(hd,1)))
    tot_all+=hd
    if cell[0] in 'AC' and int(cell.split('_i')[1].split('_')[0])>=1800 or (cell[0] in 'AC' and int(cell.split('_i')[1].split('_')[0])==300):
        tot_use+=hd
for r in rows: print(r)
print("total host-days all cells",round(tot_all,1))
print("total host-days A/C",round(tot_use,1))

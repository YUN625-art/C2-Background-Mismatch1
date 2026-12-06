"""CTU-13 surrogate test with a FIXED scenario window (boundary-consistent) + BH/BY."""
import csv, glob, json, os
import numpy as np
from collections import defaultdict
from datetime import datetime

files=sorted(glob.glob(r'F:\dataset\CTU-13-Dataset\**\*.binetflow',recursive=True))
chan=defaultdict(list); win={}
for f in files:
    scen=os.path.basename(os.path.dirname(f))
    rows=[]
    with open(f,errors='ignore') as fh:
        for row in csv.DictReader(fh):
            if 'CC' not in row['Label']: continue
            try: t=datetime.strptime(row['StartTime'].strip(),'%Y/%m/%d %H:%M:%S.%f').timestamp()
            except Exception: continue
            rows.append((t,row['SrcAddr'].strip(),row['DstAddr'].strip(),row['Dport'].strip()))
    if not rows: continue
    ts=[r[0] for r in rows]
    win[scen]=(min(ts),max(ts))
    for t,s,d,p in rows:
        chan[(scen,s,d,p)].append(t)

rng=np.random.default_rng(20261203)
S=1000
items=[]
for key,v in chan.items():
    scen=key[0]; a,b=win[scen]
    v=[t for t in v if a<=t<=b]
    if len(v)>=16: items.append((key,np.sort(np.array(v)),a,b))
print("channels",len(items),flush=True)

def maxZ(T,Pgrid):
    ph=2*np.pi*np.outer(T,1.0/Pgrid)
    c=np.cos(ph).sum(0); s=np.sin(ph).sum(0)
    return float((len(T)*((c*c+s*s)/(len(T)**2))).max())

ps=[]
for idx,(key,T,a,b) in enumerate(items):
    span=b-a
    Pgrid=np.logspace(np.log10(10),np.log10(max(20,span)),60)
    obs=maxZ(T,Pgrid)
    null=np.empty(S)
    for s in range(S):
        null[s]=maxZ(np.sort(rng.uniform(a,b,len(T))),Pgrid)
    p=(1+(null>=obs).sum())/(1+S)
    ps.append(p)
    print(idx,len(T),round(p,4),flush=True)

ps=np.array(ps); m=len(ps)
def bh(p,q=0.05):
    o=np.argsort(p); thr=np.arange(1,m+1)/m*q; passed=p[o]<=thr
    sig=np.zeros(m,bool)
    if passed.any():
        k=np.max(np.where(passed)[0]); sig[o[:k+1]]=True
    return sig
def by(p,q=0.05):
    o=np.argsort(p); c=np.sum(1/np.arange(1,m+1)); thr=np.arange(1,m+1)/m*q/c; passed=p[o]<=thr
    sig=np.zeros(m,bool)
    if passed.any():
        k=np.max(np.where(passed)[0]); sig[o[:k+1]]=True
    return sig
sb=bh(ps); sy=by(ps)
print("raw<0.05",(ps<0.05).sum(),"BH",sb.sum(),"BY",sy.sum(),"of",m)
print("p quartiles",np.percentile(ps,[10,25,50,75,90]).round(4))
json.dump({"p":ps.tolist(),"bh":sb.tolist(),"by":sy.tolist(),"n":m,
           "raw":int((ps<0.05).sum())},open(r"F:\JNCA\work\ctu_surrogate_fixedwin.json","w"))

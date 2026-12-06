import math
import numpy as np
from scipy.stats import poisson
from scipy.optimize import brentq

def D(r): return (r+1)*math.log(1+1/r)-1
def kl(p,q): return p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))
def kl_inv(c,q=0.02):
    if c<=0: return q
    if c>=kl(1-1e-12,q): return 1.0
    return brentq(lambda p: kl(p,q)-c, q+1e-12, 1-1e-12)
a=0.02; T=24*3600; i=1800; n=48
print('rho  TI(nat)  c  exact_power  KL_bound')
for r in [0.2,1,5,20]:
    TI=n*D(r)
    l0=n*r; l1=n*(r+1)
    c=1
    while poisson.sf(c-1,l0)>a: c+=1
    p=poisson.sf(c-1,l1)
    print(f"{r:4} {TI:8.3f} {c:4d} {p:10.4f} {kl_inv(TI):10.4f}")
print('kl values at 50/80/90/95/100%:', [round(kl(p,0.02),4) for p in [0.5,0.8,0.9,0.95,0.999999]])

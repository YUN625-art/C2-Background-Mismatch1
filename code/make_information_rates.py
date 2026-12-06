import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
mu=np.linspace(0.01,20,300)
Iu=(2+mu)*np.log(2+mu)-(1+mu)
Im=(2+mu)*np.log((2+mu)/(1+mu))-1
fig,ax=plt.subplots(figsize=(3.5,2.6),dpi=300)
ax.plot(mu,Iu,label="Mismatched $I_{unm}$",color="#D55E00",lw=1.1)
ax.plot(mu,Im,label="Matched $I_{mat}$",color="#0072B2",lw=1.1)
ax.set_yscale("log"); ax.set_xlabel("Injected background rate $\\mu$ (events/h)",fontsize=6.5)
ax.set_ylabel("Information rate (nat/h)",fontsize=6.5)
ax.tick_params(labelsize=5.5); ax.grid(alpha=0.25)
ax.legend(fontsize=5,frameon=False)
fig.tight_layout()
fig.savefig(r"F:\JNCA\paper\figs_en\fig3.pdf",bbox_inches="tight")
fig.savefig(r"F:\JNCA\paper\figs_en\fig3.png",bbox_inches="tight",dpi=300)
print("ok")

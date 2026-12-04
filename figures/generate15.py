from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
from financial_platform.chapter15 import gbm_paths, simulate_npv

out=Path(__file__).resolve().parent
p=gbm_paths(100,.06,.2,1,48,24,2026)
t=np.linspace(0,1,49)
fig,ax=plt.subplots(figsize=(6.4,3.4))
ax.plot(t,p.T,alpha=.24,linewidth=.8,color='#527d99')
ax.plot(t,100*np.exp(.06*t),color='#16324A',linewidth=2,label='Analytical mean')
ax.set(xlabel='Time (years)',ylabel='Asset price (USD)'); ax.legend(frameon=False);ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(out/'ch15_paths.pdf');plt.close(fig)
x=simulate_npv(100000,[60000]*2,[[1e8,4e7],[4e7,1e8]],.1,50000,2026)
fig,ax=plt.subplots(figsize=(6.4,3.4))
ax.hist(x/1000,bins=55,density=True,color='#527d99',alpha=.75,label='Simulated density')
u=np.linspace(x.min()/1000,x.max()/1000,400)
ax.plot(u,norm.pdf(u,4.132231404958671,14.527599860534663),color='#16324A',label='Analytical density')
ax.axvline(0,color='#8B641F',linestyle='--',label='Break-even');ax.set(xlabel='NPV (USD thousands)',ylabel='Density');ax.legend(frameon=False);ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(out/'ch15_npv.pdf');plt.close(fig)

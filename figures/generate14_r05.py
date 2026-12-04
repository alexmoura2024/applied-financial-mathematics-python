import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
from financial_platform.chapter14 import normal_tail
x=np.linspace(-40,60,501); d=norm(-.25,10).pdf(x); v,e=np.array(normal_tail(.0005,.02,500000,.95))/1000
fig,ax=plt.subplots(figsize=(6,3));ax.plot(x,d);ax.fill_between(x,d,where=x>=v,alpha=.3);ax.axvline(v,ls='--',label='VaR 95%');ax.axvline(e,ls=':',label='ES 95%');ax.set(xlabel='Daily loss (thousand BRL)',ylabel='Density');ax.legend();fig.tight_layout();fig.savefig('figures/ch14_normal_tail.pdf');plt.close(fig)
x=np.linspace(30,80,100); y=-100+(x-10)/1.1+(x-10)/1.1**2
fig,ax=plt.subplots(figsize=(6,3));ax.plot(x,y);ax.axhline(0,color='gray');ax.scatter([48,60,70],[-100+(r-10)/1.1+(r-10)/1.1**2 for r in [48,60,70]]);ax.set(xlabel='Annual revenue (thousand BRL)',ylabel='NPV (thousand BRL)');fig.tight_layout();fig.savefig('figures/ch14_revenue.pdf');plt.close(fig)

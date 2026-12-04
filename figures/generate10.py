import matplotlib.pyplot as plt
import numpy as np
r=np.linspace(.06,.24,401)
v=-100+230/(1+r)-132/(1+r)**2
fig,ax=plt.subplots(figsize=(6,3.2)); ax.plot(r*100,v); ax.axhline(0,color='gray',lw=.8); ax.scatter([10,20],[0,0]); ax.set(xlabel='Effective discount rate (%)',ylabel='NPV (thousands of USD)'); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig('figures/irr_profile.pdf'); plt.close(fig)
r=np.linspace(0,.5,501); fig,ax=plt.subplots(figsize=(6,3.2)); ax.plot(r*100,-100+140/(1+r),label='A: early receipt',color='#16324A'); ax.plot(r*100,-100+170/(1+r)**2,label='B: late receipt',linestyle='--',color='#8B641F'); ax.axhline(0,color='gray',lw=.8); k=170/140-1; ax.scatter([100*k],[-100+140/(1+k)]); ax.set(xlabel='Hurdle rate (%)',ylabel='NPV (thousands of USD)'); ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig('figures/irr_crossover.pdf'); plt.close(fig)

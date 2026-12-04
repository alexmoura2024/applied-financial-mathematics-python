from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from financial_platform.chapter07 import perpetuity_pv
out = Path(__file__).parent
fig, axes = plt.subplots(2, 1, figsize=(7.5, 3.1), sharex=True)
for ax, dates, title, color in zip(axes,[range(1,7),range(6)],['Ordinary annuity: payments at period end','Annuity due: payments at period beginning'],['#16324A','#8B641F']):
    ax.axhline(0,color='black',lw=.8)
    for t in dates: ax.annotate('',xy=(t,.8),xytext=(t,0),arrowprops=dict(arrowstyle='-|>',color=color,lw=1.8))
    ax.set(xlim=(-.35,6.35),ylim=(-.2,1.1),yticks=[],title=title)
    for s in ax.spines.values(): s.set_visible(False)
axes[-1].set(xticks=range(7),xlabel='Period')
fig.tight_layout();fig.savefig(out/'annuity_timeline.pdf');plt.close(fig)
g=np.linspace(0,.075,151)
fig,ax=plt.subplots(figsize=(7.2,3.5));ax.plot(100*g,[perpetuity_pv(1200,.08,growth=float(x)) for x in g],color='#086A70',lw=2)
ax.scatter([2.5],[1200/.055],color='#8B641F');ax.set(xlabel='Annual growth (%)',ylabel='PV (hypothetical USD)',title='Growing perpetuity: first payment $1,200, discount rate 8%');ax.grid(alpha=.25);fig.tight_layout();fig.savefig(out/'perpetuity_sensitivity.pdf');plt.close(fig)

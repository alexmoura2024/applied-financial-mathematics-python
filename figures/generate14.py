import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
x=np.linspace(0,1,501)
mu=.08+.06*x
fig,ax=plt.subplots(figsize=(6,3.6))
for rho in [-.5,.2,1]:
    vol=np.sqrt(x*x*.22**2+(1-x)**2*.1**2+2*x*(1-x)*rho*.22*.1)
    ax.plot(100*vol,100*mu,ls={-.5:'--',.2:'-.',1:':'}[rho],color={-.5:'#16324A',.2:'#8B641F',1:'#555555'}[rho],label=f'Correlation {rho:g}')
    if rho==.2:
        w=.0056/.0496
        t=np.linspace(w,1,300)
        v=np.sqrt(t*t*.22**2+(1-t)**2*.1**2+2*t*(1-t)*rho*.22*.1)
        ax.plot(100*v,100*(.08+.06*t),label='Efficient segment (0.2)',lw=2.5,color='#086A70')
ax.set(xlabel='Volatility (%)',ylabel='Expected return (%)'); ax.grid(alpha=.2); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(Path(__file__).with_name('ch14_frontier.pdf'))

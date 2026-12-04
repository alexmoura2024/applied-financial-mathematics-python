from pathlib import Path
import math
import matplotlib.pyplot as plt
from financial_platform.chapter03 import nominal_to_effective
m=[1,2,4,6,12,24,52,365,1000]
fig,ax=plt.subplots(figsize=(6.6,3.2))
ax.semilogx(m,[100*nominal_to_effective(.12,k) for k in m],marker='o',color='#086A70',label='Discrete compounding')
ax.axhline(100*math.expm1(.12),color='#8B641F',ls='--',label='Continuous limit')
ax.set(xlabel='Compounding periods per year (log scale)',ylabel='Effective annual rate (%)');ax.grid(alpha=.25);ax.legend();fig.tight_layout()
fig.savefig(Path(__file__).parent/'compounding_frequency.pdf');plt.close(fig)

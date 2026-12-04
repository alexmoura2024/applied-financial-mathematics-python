from pathlib import Path
import matplotlib.pyplot as plt
from financial_platform.chapter06 import deflate_series, plot_purchasing_power
p=Path(__file__).parent
fig,_=plot_purchasing_power(deflate_series([100000,108000,116000],[100,105,112]))
fig.savefig(p/'nominal_real_revenue.pdf'); plt.close(fig)
months=list(range(13)); fig,ax=plt.subplots(figsize=(7,3.6))
ax.plot(months,[100*(1.01**t-1) for t in months],label='Exact cumulative inflation')
ax.plot(months,months,'--',label='Sum of monthly rates')
ax.set(xlabel='Month',ylabel='Cumulative inflation (%)'); ax.grid(alpha=.25); ax.legend(); fig.tight_layout()
fig.savefig(p/'inflation_accumulation.pdf'); plt.close(fig)

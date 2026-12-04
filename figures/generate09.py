from financial_platform.chapter09 import npv,plot_npv
import matplotlib.pyplot as plt
import numpy as np
f=[-195000,50000,55000,60000,65000,105000]
fig,ax=plot_npv(f,.12)
for bar in ax.containers[0]: bar.set_facecolor('#16324A')
for bar in ax.containers[1]:
    bar.set_facecolor('#E5E5E5'); bar.set_edgecolor('#16324A'); bar.set_hatch('///'); bar.set_linewidth(.5)
ax.legend(); fig.savefig('figures/npv_contributions.pdf'); plt.close(fig)
k=np.linspace(.04,.24,101)
fig,ax=plt.subplots(figsize=(7.2,3.2)); ax.plot(100*k,[npv(f,x) for x in k]); ax.axhline(0,color='black',lw=.7); ax.set(xlabel='Annual discount rate (%)',ylabel='NPV (USD)'); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig('figures/npv_sensitivity.pdf'); plt.close(fig)

from financial_platform.chapter01 import CashFlow,plot_cash_flows
fig,_=plot_cash_flows([CashFlow(0,-120000)]+[CashFlow(t,50000) for t in range(1,4)],title="Project cash flows"); fig.savefig("figures/npv_timeline.pdf"); plt.close(fig)

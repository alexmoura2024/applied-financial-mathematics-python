from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from financial_platform.chapter01 import CashFlow, plot_cash_flows
folder = Path(__file__).resolve().parent
fig, ax = plot_cash_flows([CashFlow(0,-8000),CashFlow(1,9600)],folder/'cash_flow.pdf',"Investor's cash flow")
plt.close(fig)
rates = np.linspace(0,.25,251)
fig,ax=plt.subplots(figsize=(7,3.6))
ax.plot(100*rates,25000/(1+rates)**8,color='#086A70',lw=2)
ax.set_xlabel('Effective rate per period (%)'); ax.set_ylabel('Present value (USD)'); ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(folder/'pv_sensitivity.pdf');plt.close(fig)

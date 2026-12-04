import matplotlib.pyplot as plt
from financial_platform.chapter08 import schedule
for field,name,ylabel in [('closing','loan_balances','Outstanding principal'),('payment','loan_payments','Regular payment')]:
    fig,ax=plt.subplots(figsize=(7,3.3))
    for system,label in [('constant_principal','Constant principal (SAC)'),('fixed_payment','Fixed payment (Price)')]:
        rows=schedule(120000,.01,24,system=system)
        x=[r['period'] for r in rows]; y=[r[field] for r in rows]
        if field=='closing': x.insert(0,0); y.insert(0,120000)
        ax.plot(x,y,label=label,linestyle='-' if system=='constant_principal' else '--',
                color='#16324A' if system=='constant_principal' else '#8B641F')
    ax.set(xlabel='Month',ylabel=ylabel+' (USD)');ax.grid(alpha=.2);ax.legend();fig.tight_layout();fig.savefig(f'figures/{name}.pdf');plt.close(fig)

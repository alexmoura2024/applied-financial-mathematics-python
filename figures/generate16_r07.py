from financial_platform.chapter16 import brazilian_projects
import matplotlib.pyplot as plt
from pathlib import Path
p=brazilian_projects();fig,ax=plt.subplots(figsize=(6.4,3.3))
for label,s in [('SAC','constant_principal'),('Price','fixed_payment')]:
    ax.plot(range(1,13),p['credit'][s]['outflows'],marker='o' if label=='SAC' else 's',linestyle='-' if label=='SAC' else '--',color='#16324A' if label=='SAC' else '#8B641F',label=label)
ax.set(xlabel='Payment month',ylabel='Scheduled payment (BRL)',xticks=range(1,13));ax.legend();ax.grid(alpha=.2);fig.tight_layout();fig.savefig(Path(__file__).with_name('ch16_credit_r07.pdf'));plt.close(fig)

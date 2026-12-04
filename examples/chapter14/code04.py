import csv
import matplotlib.pyplot as plt
from financial_platform.chapter14 import (
    normal_tail, historical_var, expected_shortfall,
    backtest_exceptions, scenario_summary)
losses = list(range(1,21))
r = [-x for x in losses]
print(historical_var(r,.9), expected_shortfall(r,.9))
print(backtest_exceptions([3,5,7,2],[4,4,7,1]))
print(scenario_summary([-30,10,50],[.2,.5,.3]))
rows = [(a,*normal_tail(.0005,.02,500000,a))
        for a in (.95,.99)]
with open('cap14_risk.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['confidence','VaR_BRL','ES_BRL'])
    w.writerows(rows)
fig, ax=plt.subplots()
ax.plot([x[0] for x in rows],[x[1] for x in rows],'o-',label='VaR')
ax.plot([x[0] for x in rows],[x[2] for x in rows],'s-',label='ES')
ax.set(xlabel='Confidence',ylabel='Daily loss (BRL)')
ax.legend(); fig.tight_layout()
fig.savefig('cap14_risk.png',dpi=150); plt.close(fig)

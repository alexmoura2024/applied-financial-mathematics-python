import csv
import matplotlib.pyplot as plt
from financial_platform.chapter10 import all_irrs, audit_irr, mirr, npv_profile
f = [-100,230,-132]
roots = all_irrs(f)
for r in roots:
    print(audit_irr(f,r))
print('NPV at 15%:', npv_profile(f,[.15])[0][1])
print('MIRR:', mirr(f,.08,.12))
with open('cap10_rates.csv','w',newline='') as out:
    w=csv.writer(out); w.writerow(['rate','npv_thousand_usd'])
    w.writerows(npv_profile(f,[0,.10,.15,.20,.30]))
profile=npv_profile(f,[i/1000 for i in range(301)])
fig,ax=plt.subplots(); ax.plot(*zip(*profile)); ax.axhline(0)
ax.scatter(roots,[0]*len(roots)); ax.set(xlabel='Rate (decimal)',ylabel='NPV (thousand USD)')
fig.tight_layout(); fig.savefig('cap10_irr.png'); plt.close(fig)

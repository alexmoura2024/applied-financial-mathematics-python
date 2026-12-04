# Run from the project root. BRL millions; shares in millions.
import csv
import matplotlib.pyplot as plt
from financial_platform.chapter13 import (
    audit_equity, per_share_sensitivity)
f = [80,90,100]
base = audit_equity(f,.12,.03,200,50,100)
print(base)
rates, growths = [.10,.12,.14], [.02,.04]
rows = per_share_sensitivity(f,rates,growths,200,50,100)
with open('cap13_scenarios.csv','w',newline='') as out:
    w = csv.writer(out)
    w.writerow(['WACC','growth','BRL_per_share'])
    w.writerows((k,g,v) for k,row in zip(rates,rows)
                for g,v in zip(growths,row))
for k,row in zip(rates,rows):
    plt.plot(growths,row,marker='o',label=f'WACC {k:.0%}')
plt.xlabel('Terminal growth (decimal)')
plt.ylabel('BRL per share'); plt.legend(); plt.tight_layout()
plt.savefig('cap13_scenarios.png',dpi=180); plt.close()

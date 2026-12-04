import csv
from datetime import date
import matplotlib.pyplot as plt
from math import expm1, log1p

dates = [date(2026,1,5), date(2026,1,6),
         date(2026,1,8)]  # Jan 7: fictional holiday
DI = [0.110, 0.111, 0.112]  # annual decimals
C, p, balance = 100000.0, 1.10, 100000.0
rows = []
for day, rate in zip(dates, DI):
    balance *= 1 + p*expm1(log1p(rate)/252)
    rows.append([day.isoformat(), rate, balance])
with open('di_ch04.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['date', 'annual_DI', 'balance_usd'])
    w.writerows(rows)
plt.plot([1,2,3], [r[2] for r in rows], marker='o')
plt.xlabel('Business day')
plt.ylabel('Balance (USD)')
plt.tight_layout()
plt.savefig('di_ch04.png', dpi=180)
plt.show()
print(f'Accumulated factor: {balance/C:.9f}')

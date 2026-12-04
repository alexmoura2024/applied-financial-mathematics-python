import csv
import matplotlib.pyplot as plt

principal, rate, months = 40000.0, 0.02, 5
periods = list(range(months + 1))
simple = [principal*(1+rate*t) for t in periods]
compound = [principal*(1+rate)**t for t in periods]
with open('accumulation.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['month', 'simple', 'compound'])
    writer.writerows(zip(periods, simple, compound))
plt.plot(periods, simple, 'o-', label='Simple')
plt.plot(periods, compound, 's-', label='Compound')
plt.xlabel('Months'); plt.ylabel('Balance (USD)')
plt.grid(alpha=.25); plt.legend(); plt.tight_layout()
plt.savefig('accumulation.png', dpi=180)
plt.show()

import csv
import matplotlib.pyplot as plt

C, monthly, annual = 50000, .011, .135
ma = C * (1 + monthly)**12
mb = C * (1 + annual)
with open('chapter03_rates.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['alternative', 'future_value_usd'])
    w.writerows([['Monthly', ma], ['Annual', mb]])
plt.bar(['1.1% monthly', '13.5% annual'], [ma, mb])
plt.ylabel('Future value (USD)')
plt.title('Same capital and 12-month horizon')
plt.tight_layout()
plt.savefig('chapter03_rates.png', dpi=180)
plt.show()
print(f"Monthly alternative advantage: ${ma-mb:,.2f}")

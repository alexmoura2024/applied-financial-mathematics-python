# Run from the extracted project root.
import csv
import matplotlib.pyplot as plt
from financial_platform.chapter11 import compare_126bd
rows = compare_126bd()
with open('ch11_scenarios.csv','w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
for row in rows:
    print(row['product'], row['inflation'], row['real'])
labels = [f"{r['product']} / {r['inflation']:.0%}" for r in rows]
plt.bar(labels, [100*r['real'] for r in rows])
plt.ylabel('Real return (%)')
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig('ch11_scenarios.png',dpi=150)
plt.close()

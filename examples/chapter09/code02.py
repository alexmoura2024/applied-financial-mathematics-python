# Code 9B: run from the project root
from financial_platform.chapter09 import audit, export_csv, plot_npv
import matplotlib.pyplot as plt
flows = [-195000, 50000, 55000, 60000, 65000, 105000]
result = audit(flows, .12)
print(f"Audited NPV: ${result['npv']:,.2f}")
print('Verified:', result['verified'])
export_csv(result['rows'], 'npv_ch09.csv')
fig, _ = plot_npv(flows, .12, 'npv_ch09.png')
plt.close(fig)

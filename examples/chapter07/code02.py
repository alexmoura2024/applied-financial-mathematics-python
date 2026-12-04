from financial_platform.chapter07 import (
    level_summary, export_schedule, plot_schedule,
    implied_rate, level_pv)
import matplotlib.pyplot as plt

r = level_summary(1500, 12, .01)
print(f"PV: ${r['pv']:,.2f}")
print(f"Nominal total: ${r['nominal_total']:,.2f}")
assert abs(r['pv']-r['pv_formula']) < 1e-7
export_schedule(r['rows'], 'annuity_ch07.csv')
fig, _ = plot_schedule(r['rows'], 'annuity_ch07.png')
plt.close(fig)
i = implied_rate(12000, 1150, 12, lower=0, upper=1)
assert abs(level_pv(1150,i,12)-12000) < .01
print(f'Monthly implied rate: {100*i:.4f}%')
print(f'Effective annual rate: {100*((1+i)**12-1):.4f}%')

from financial_platform.chapter08 import (
    simulate, compare_scenarios, export_schedule, plot_comparison)
import matplotlib.pyplot as plt
z = simulate(120000, .01, 24, extras={6:15000})
print(f"Interest: ${z['interest']:,.2f}")
print('Periods:', z['periods'])
export_schedule(z['rows'], 'loan_ch08.csv')
c = compare_scenarios(120000, .01, 24, extras={6:15000})
export_schedule(c, 'scenarios_ch08.csv')
fig, _ = plot_comparison(c, 'comparison_ch08.png')
plt.close(fig)

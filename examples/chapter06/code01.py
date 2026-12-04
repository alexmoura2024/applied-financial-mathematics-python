# Standalone calculation: decimal inflation rates.
rates = [.004, .008, -.003, .006]
factor = 1.0
for inflation in rates:
    factor *= 1 + inflation
print(f'Cumulative inflation: {(factor-1)*100:.4f}%')
salary_initial, salary_final = 5000, 5200
inflation = .06
real_salary = salary_final / (1 + inflation)
real_change = (salary_final / salary_initial) / (1 + inflation) - 1
print(f'Base-date salary: ${real_salary:,.2f}')
print(f'Real salary change: {100*real_change:.4f}%')

from math import expm1, log1p

payment, n, i = 1500.0, 12, 0.01
factor = n if i == 0 else -expm1(-n*log1p(i))/i
pv_formula = payment * factor
pv_sum = sum(payment/(1+i)**t for t in range(1,n+1))
print(f'PV by formula: ${pv_formula:,.2f}')
print(f'PV by sum: ${pv_sum:,.2f}')
assert abs(pv_formula-pv_sum) < 1e-7

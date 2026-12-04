from financial_platform.chapter12 import bond_price, yield_to_maturity, risk_measures, stress_test
p = bond_price(1000, .08, 5, .10)
print(f'Price: {p:.2f}; YTM: {yield_to_maturity(1000,.08,5,p):.6%}')
print(risk_measures(1000, .08, 5, .10))
print(stress_test(1000, .08, 5, .10, .01))

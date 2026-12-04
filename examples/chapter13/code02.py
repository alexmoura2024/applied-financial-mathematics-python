from financial_platform.chapter13 import wacc, enterprise_value, equity_value, sensitivity_matrix
k = wacc(60, 40, .12, .06, .25)
f = [10, 12, 14]  # millions of dollars
v = enterprise_value(f, k, .03)
print('WACC, EV, equity:', k, v, equity_value(v, 40, 5))
for row in sensitivity_matrix(f, [.08, .09, .10], [.02, .03, .04]):
    print(row)

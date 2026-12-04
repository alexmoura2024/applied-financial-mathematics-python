from financial_platform.chapter14 import (
    historical_var, expected_shortfall, stress_test)
returns = [-.12, -.04, .01, .03, .07]
print('VaR:', historical_var(returns, .8))
print('ES:', expected_shortfall(returns, .8))
print('Stress return:', stress_test([.6, .4], [-.2, -.05]))

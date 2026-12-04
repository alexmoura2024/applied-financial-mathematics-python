# Standalone, hypothetical annual effective DI.
capital, rate, days = 10000, .12, 21
increment = (1 + rate)**(1/252) - 1
for p in (1, 1.05):
    factor = (1 + p*increment)**days
    print(f'{p:.0%} DI: gain {capital*(factor-1):.2f}')

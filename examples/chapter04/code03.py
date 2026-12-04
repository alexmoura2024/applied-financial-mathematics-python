from datetime import date
from financial_platform.chapter04 import sofr_factor
# Illustrative rates, not actual market observations.
start, end = date(2026,1,9), date(2026,1,13)
observations = [(start, .04), (date(2026,1,12), .041)]
f = sofr_factor(start, end, [], observations)
print(f'Factor: {f:.9f}; USD interest: {100000*(f-1):.2f}')

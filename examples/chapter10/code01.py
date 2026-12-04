# Standalone quadratic example, in thousands of USD.
from math import sqrt
f = [-100., 230., -132.]
a, b, c = f[2], f[1], f[0]
delta = b*b-4*a*c
rates = sorted(1/q-1 for q in [(-b+s*sqrt(delta))/(2*a)
                               for s in (-1,1)] if q>0)
for r in rates:
    residual = sum(v/(1+r)**t for t,v in enumerate(f))
    print(f'{r:.2%}; residual: {residual:.9f} thousand USD')
assert len(rates)==2

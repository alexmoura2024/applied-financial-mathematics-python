from statistics import mean, stdev, NormalDist
from math import exp, sqrt, pi
r = [.01, -.02, .03, 0.]
print('Monthly mean, volatility:', mean(r), stdev(r))
for a in (.95, .99):
    z = NormalDist().inv_cdf(a)
    phi = exp(-z*z/2)/sqrt(2*pi)
    print(a, 500000*(-.0005+.02*z),
          500000*(-.0005+.02*phi/(1-a)))

# Standalone example, hypothetical BRL per share.
d1, ke, g = 5., .12, .04
assert ke > g > -1
print(f'Gordon: BRL {d1/(ke-g):.2f}')
d = [4*1.10**t for t in (1, 2, 3)]
ke, g = .15, .04
tv = d[-1]*(1+g)/(ke-g)
pv_d = sum(x/(1+ke)**t for t,x in enumerate(d,1))
pv_tv = tv/(1+ke)**len(d)
print(f'Two-stage DDM: BRL {pv_d+pv_tv:.2f}')
print(f'Terminal share: {pv_tv/(pv_d+pv_tv):.2%}')

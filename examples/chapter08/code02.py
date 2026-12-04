from math import expm1, log1p
L, i, n = 120000., .01, 24
p = L*i/(-expm1(-n*log1p(i))) if i else L/n
j_sac = i*L*(n+1)/2
j_price = n*p-L
print(f'First SAC payment: ${L/n+i*L:,.2f}')
print(f'Fixed payment: ${p:,.2f}')
print(f'SAC interest: ${j_sac:,.2f}')
print(f'Price interest: ${j_price:,.2f}')
assert j_price > j_sac  # i > 0 and n > 1

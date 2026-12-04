from financial_platform.chapter08 import schedule, audit
L, i, n = 120000, .01, 24
for system in ('fixed_payment', 'constant_principal'):
    rows = schedule(L, i, n, system=system)
    print(system, audit(rows, L, i))
rows = schedule(L, i, n, extras={6:15000})
print('Prepayment:', audit(rows, L, i))

# Hypothetical USD; 3 periods of 30 days.
N, n, days = 100_000, 3, 90
A = N / 1.02**n - 900
B = N * (1 - .018*n) - 300
for name, net in [('A', A), ('B', B)]:
    cost = N/net - 1
    annual = (N/net)**(365/days) - 1
    print(name, f'${net:,.2f}', f'cost={cost:.4%}',
          f'annual equivalent={annual:.4%}')

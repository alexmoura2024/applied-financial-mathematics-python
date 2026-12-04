principal, rate, months = 40000.0, 0.02, 5
simple = principal * (1 + rate * months)
compound = principal * (1 + rate)**months
print(f'Simple: ${simple:,.2f}')
print(f'Compound: ${compound:,.2f}')

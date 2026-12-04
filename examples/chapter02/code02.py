principal, rate, months = 40000.0, 0.02, 5
simple = principal * (1 + rate * months)
compound = principal * (1 + rate)**months
print(f'Simple balance: ${simple:,.2f}')
print(f'Compound balance: ${compound:,.2f}')
print(f'Simple interest: ${simple-principal:,.2f}')
print(f'Compound interest: ${compound-principal:,.2f}')
print(f'Difference: ${compound-simple:,.2f}')

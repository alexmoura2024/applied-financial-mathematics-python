from math import expm1, log1p

effective_annual = 0.15
monthly = expm1(log1p(effective_annual) / 12)
nominal_annual = 0.18
effective = expm1(12 * log1p(nominal_annual / 12))
print(f"Equivalent monthly rate: {monthly:.4%}")
print(f"Effective annual rate: {effective:.4%}")
print(f"Force equivalent to 12% effective: {log1p(.12):.4%}")

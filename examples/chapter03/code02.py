from math import expm1, log1p, isfinite

def equivalent(i, source, target):
    if not all(map(isfinite, (i, source, target))):
        raise ValueError("Finite inputs required")
    if i <= -1 or source <= 0 or target <= 0:
        raise ValueError("Invalid rate or duration")
    return expm1(log1p(i) * (target / source))

monthly = equivalent(.15, 12, 1)
annual = equivalent(monthly, 1, 12)
j, m = .18, 12
print(f"Equivalent monthly: {monthly:.4%}")
print(f"Reconstructed annual: {annual:.4%}")
print(f"Effective annual: {expm1(m*log1p(j/m)):.4%}")

from math import log


def calculate(pv=None, fv=None, i=None, n=None):
    if sum(x is None for x in (pv, fv, i, n)) != 1:
        raise ValueError("Specify exactly one unknown")
    if pv is None:
        if fv <= 0 or i <= -1 or n < 0:
            raise ValueError("Invalid inputs")
        return fv / (1+i)**n
    if fv is None:
        if pv <= 0 or i <= -1 or n < 0:
            raise ValueError("Invalid inputs")
        return pv * (1+i)**n
    if pv <= 0 or fv <= 0:
        raise ValueError("Invalid principal or amount")
    if i is None:
        if n <= 0: raise ValueError("n must be positive")
        return (fv/pv)**(1/n) - 1
    if i <= -1 or i == 0: raise ValueError("Invalid rate")
    term = log(fv/pv) / log(1+i)
    if term < 0: raise ValueError("Negative term")
    return term

print("FV:", calculate(pv=8000, i=0.20, n=1))
print("PV:", calculate(fv=9600, i=0.20, n=1))
print(f"Rate (%): {100*calculate(pv=8000, fv=9600, n=1):.2f}")
print("Term:", calculate(pv=8000, fv=9600, i=0.20))

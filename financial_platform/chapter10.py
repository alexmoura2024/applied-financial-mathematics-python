"""IRR tools for ordinary-scale periodic cash flows; numerical roots are candidates."""
import math
import numpy as np
from .chapter09 import flows, npv
from .chapter01 import implied_rate


def all_irrs(values, tol=1e-7):
    f = flows(values)
    if not any(f):
        raise ValueError('Identically zero NPV: every admissible rate is a root')
    scale = max(map(abs, f))
    roots = np.polynomial.polynomial.polyroots(np.array(f)/scale)
    out = []
    for q in roots:
        if abs(q.imag) <= tol*max(1, abs(q.real)) and q.real > 0:
            r = 1/q.real-1
            if r > -1 and math.isfinite(r):
                terms = [x*q.real**t for t,x in enumerate(f)]
                if abs(math.fsum(terms)) <= tol*sum(map(abs,terms)):
                    if not any(math.isclose(r,s,rel_tol=tol,abs_tol=tol) for s in out):
                        out.append(r)
    return sorted(out)


def irr(values):
    f = flows(values)
    if f[0]>=0 or any(x<0 for x in f[1:]) or not any(x>0 for x in f[1:]):
        raise ValueError('Use conventional investment flows or inspect all_irrs')
    receipts = [(t,x) for t,x in enumerate(f[1:],1) if x>0]
    if len(receipts)==1:
        t,x=receipts[0]
        return implied_rate(-f[0],x,t)
    # Bisection in log accumulation factor; monotonic NPV.
    def sign(y):
        terms = [math.log(x)-t*y for t,x in enumerate(f[1:],1) if x>0]
        m = max(terms)
        return m+math.log(math.fsum(math.exp(z-m) for z in terms))-math.log(-f[0])
    lo,hi=-1.,1.
    while sign(lo)<0: lo*=2
    while sign(hi)>0: hi*=2
    for _ in range(100):
        mid=(lo+hi)/2
        if sign(mid)>0: lo=mid
        else: hi=mid
    r=math.expm1((lo+hi)/2)
    if r<=-1 or not math.isfinite(r): raise ArithmeticError('Rate not representable')
    return r


def mirr(values, finance_rate, reinvest_rate):
    f=flows(values); n=len(f)-1
    if n<1 or not all(math.isfinite(k) and k>-1 for k in (finance_rate,reinvest_rate)):
        raise ValueError('Invalid horizon or rates')
    pv=-npv([min(0,x) for x in f],finance_rate)
    fv=math.fsum(max(0,x)*(1+reinvest_rate)**(n-t) for t,x in enumerate(f))
    if pv<=0 or fv<=0: raise ValueError('Both signs required')
    return implied_rate(pv,fv,n)


def xirr(values, dates):
    f=flows(values); d=tuple(dates)
    if len(d)!=len(f) or len(d)<2 or any(b<=a for a,b in zip(d,d[1:])):
        raise ValueError('Strictly increasing aligned dates required')
    if f[0]>=0 or any(x<0 for x in f[1:]) or not any(x>0 for x in f[1:]):
        raise ValueError('Conventional cash flows required')
    times=[(x-d[0]).days/365 for x in d]
    if any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError("Dates must advance by whole days")
    receipts=[(t,x) for t,x in zip(times[1:],f[1:]) if x>0]
    if len(receipts)==1:
        t,x=receipts[0]
        return implied_rate(-f[0],x,t)
    def sign(y):
        terms=[math.log(x)-t*y for t,x in zip(times[1:],f[1:]) if x>0]
        m=max(terms)
        return m+math.log(math.fsum(math.exp(z-m) for z in terms))-math.log(-f[0])
    lo,hi=-1.,1.
    while sign(lo)<0: lo*=2
    while sign(hi)>0: hi*=2
    for _ in range(100):
        mid=(lo+hi)/2
        if sign(mid)>0: lo=mid
        else: hi=mid
    r=math.expm1((lo+hi)/2)
    if r<=-1 or not math.isfinite(r): raise ArithmeticError('Rate not representable')
    return r


def incremental_irr(a,b):
    a,b=flows(a),flows(b)
    if len(a)!=len(b): raise ValueError('Aligned horizons required')
    return all_irrs([y-x for x,y in zip(a,b)])

crossover_rate=incremental_irr


def npv_profile(values,rates):
    f=flows(values)
    return [(r,npv(f,r)) for r in rates]


def audit_irr(values,rate):
    f=flows(values)
    residual=npv(f,rate)
    scale=npv([abs(x) for x in f],rate)
    return dict(rate=rate,residual=residual,relative_residual=abs(residual)/scale if scale else 0.)

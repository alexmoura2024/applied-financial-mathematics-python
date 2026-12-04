"""Annual, regular, option-free bond cash flows; valuation on coupon dates."""
import math
from .chapter01 import _finite, _rate, implied_rate

def cashflows(face, coupon, years):
    face,coupon=(_finite(x,'input') for x in (face,coupon))
    if face<=0 or coupon<0 or not isinstance(years,int) or years<1:
        raise ValueError('Positive face and integer maturity; nonnegative coupon')
    return tuple(face*coupon+(face if t==years else 0) for t in range(1,years+1))

def bond_price(face,coupon,years,yield_rate):
    y=_rate(yield_rate)
    return math.fsum(c/(1+y)**t for t,c in enumerate(cashflows(face,coupon,years),1))

def yield_to_maturity(face,coupon,years,price):
    price=_finite(price,'price')
    if price<=0: raise ValueError('Positive price required')
    cashflows(face,coupon,years)
    # Bracket in log(1+y), avoiding a fixed arbitrary yield cap.
    def pv(z):
        try: return math.fsum(c*math.exp(-t*z) for t,c in enumerate(cashflows(face,coupon,years),1) if c)
        except OverflowError: return math.inf
    lo,hi=-1.,1.
    while pv(lo)<price: lo*=2
    while pv(hi)>price: hi*=2
    for _ in range(120):
        mid=(lo+hi)/2
        if pv(mid)>price: lo=mid
        else: hi=mid
    return _rate(math.expm1((lo+hi)/2))

def spot_discount(rate,t):
    if not isinstance(t,int) or t<0: raise ValueError('Nonnegative integer time')
    return (1+_rate(rate))**(-t)

def forward_rate(d_start,d_end,years=1):
    a,b=(_finite(x,'discount') for x in (d_start,d_end))
    years=_finite(years,'interval')
    if min(a,b)<=0 or years<=0: raise ValueError('Positive discounts and interval')
    return implied_rate(b,a,years)

def bootstrap_curve(face,coupons,prices):
    coupons,prices=tuple(coupons),tuple(prices)
    if not coupons or len(coupons)!=len(prices): raise ValueError('Aligned annual maturities')
    discounts=[]
    for n,(c,p) in enumerate(zip(coupons,prices),1):
        cf=cashflows(face,c,n); p=_finite(p,'price')
        d=(p-math.fsum(x*z for x,z in zip(cf[:-1],discounts)))/cf[-1]
        if not math.isfinite(d) or d<=0: raise ValueError('Nonpositive discount factor')
        discounts.append(d)
    return tuple(discounts)

def risk_measures(face,coupon,years,yield_rate):
    y=_rate(yield_rate); cf=cashflows(face,coupon,years)
    v=[c/(1+y)**t for t,c in enumerate(cf,1)]; p=math.fsum(v)
    mac=math.fsum(t*x for t,x in enumerate(v,1))/p
    conv=math.fsum(t*(t+1)*x for t,x in enumerate(v,1))/(p*(1+y)**2)
    return dict(price=p,macaulay=mac,modified=mac/(1+y),convexity=conv)

def stress_test(face,coupon,years,yield_rate,shock):
    m=risk_measures(face,coupon,years,yield_rate)
    new=bond_price(face,coupon,years,yield_rate+shock)
    return dict(exact=new/m['price']-1,linear=-m['modified']*shock,
                quadratic=-m['modified']*shock+.5*m['convexity']*shock**2)


def zero_price_252(face, days, annual_yield):
    """Single payment, integer business-day term supplied by the caller."""
    face = _finite(face, 'face')
    if face <= 0 or isinstance(days, bool) or not isinstance(days, int) or days < 0:
        raise ValueError('Positive face and nonnegative integer business days')
    return face * math.exp(-days / 252 * math.log1p(_rate(annual_yield)))


def price_spot(payments, times, spots):
    """Positive fixed cash flows at strictly increasing positive year fractions."""
    cf, t, s = tuple(payments), tuple(times), tuple(spots)
    if not cf or len(cf) != len(t) or len(t) != len(s):
        raise ValueError('Nonempty aligned cash flows, times and spots')
    cf = tuple(_finite(x, 'payment') for x in cf)
    t = tuple(_finite(x, 'time') for x in t)
    s = tuple(_rate(x) for x in s)
    if min(cf) < 0 or not any(cf) or min(t) <= 0 or any(b <= a for a,b in zip(t,t[1:])):
        raise ValueError('Nonnegative payments, at least one positive; increasing positive times')
    return math.fsum(c * math.exp(-n * math.log1p(y)) for c,n,y in zip(cf,t,s))


def interpolate_spot(t1, s1, t2, s2, t):
    """Linear interpolation of annual effective spot rates; no extrapolation."""
    t1,t2,t = (_finite(x,'time') for x in (t1,t2,t))
    s1,s2 = _rate(s1),_rate(s2)
    if not 0 < t1 < t2 or not t1 <= t <= t2:
        raise ValueError('Positive ordered knots and interior interpolation time')
    return s1 + (s2-s1)*(t-t1)/(t2-t1)


def dv01(face, coupon, years, annual_yield, quantity=1):
    """Positive loss magnitude per upward 1 bp; central difference, per position."""
    y = _rate(annual_yield)
    q = _finite(quantity, 'quantity')
    if q < 0: raise ValueError('Nonnegative quantity required')
    h = .0001
    return q*(bond_price(face,coupon,years,y-h)-bond_price(face,coupon,years,y+h))/2


def curve_shock(payments, times, spots, shocks):
    """Reprice with additive vertex shocks, all in decimal annual rates."""
    cf,t,s,h = map(tuple,(payments,times,spots,shocks))
    p = price_spot(cf,t,s)
    if len(h) != len(s): raise ValueError('One shock per spot')
    new = price_spot(cf,t,[_rate(y)+_finite(d,'shock') for y,d in zip(s,h)])
    return dict(price=p, shocked_price=new, change=new-p, relative=new/p-1)

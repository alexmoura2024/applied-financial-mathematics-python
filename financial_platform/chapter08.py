"""Fixed nonnegative effective rates, equal periods, extras after regular payment.
Educational model, not contractual rounding or statutory APR/CET.
"""
import math
from collections.abc import Mapping
from .chapter01 import _finite, _principal, CashFlow, net_present_value
from .chapter07 import _integer, payment_for_loan, export_schedule


def _nonnegative(x, name):
    x = _finite(x, name)
    if x < 0: raise ValueError(f'{name} must be nonnegative')
    return x


def schedule(principal, rate, n, *, system='fixed_payment', extras=None,
             strategy='shorten_term'):
    L, i, n = _principal(principal), _nonnegative(rate, 'rate'), _integer(n, minimum=1)
    if system not in ('constant_principal', 'fixed_payment'):
        raise ValueError('Unknown amortization system')
    if strategy not in ('shorten_term', 'reduce_payment'):
        raise ValueError('Unknown prepayment strategy')
    if extras is None: extras = {}
    if not isinstance(extras, Mapping): raise ValueError('Extras must be a mapping')
    extras = {_integer(t, 'extra date', 1): _nonnegative(x, 'extra') for t,x in extras.items()}
    if any(t > n for t in extras): raise ValueError('Extra date outside original term')
    balance = L
    quota = L/n
    p = payment_for_loan(L, i, n) if system == 'fixed_payment' else None
    rows = []
    for t in range(1, n+1):
        opening = balance
        interest = _finite(opening*i, 'interest')
        planned = quota if system == 'constant_principal' else p-interest
        if planned <= 0: raise ArithmeticError('Principal reduction not representable')
        a = min(opening, planned)
        # Close only a rounding-scale residual, never a material balance.
        if t == n and not math.isclose(a, opening, rel_tol=1e-9, abs_tol=L*1e-12):
            raise ArithmeticError('Final payment does not settle balance')
        if opening-a <= 32*math.ulp(L) or t == n: a = opening
        regular = _finite(interest+a, 'payment')
        e = min(extras.get(t, 0.0), opening-a)
        balance = opening-a-e
        rows.append(dict(period=t, opening=opening, interest=interest,
                         principal=a, payment=regular, extra=e,
                         outflow=_finite(regular+e, 'outflow'), closing=balance))
        if balance == 0: break
        if e > 0 and strategy == 'reduce_payment':
            if system == 'fixed_payment': p = payment_for_loan(balance, i, n-t)
            else: quota = balance/(n-t)
    audit(rows, L, i)
    return rows


def audit(rows, principal, rate):
    L, i = _principal(principal), _nonnegative(rate, 'rate')
    rows = list(rows)
    if not rows: raise ValueError('Empty schedule')
    previous = L
    def check(a,b):
        if not math.isclose(a,b,rel_tol=1e-10,abs_tol=L*1e-10):
            raise ArithmeticError(f'Schedule identity failed: {a} != {b}')
    for t,r in enumerate(rows,1):
        if r['period'] != t: raise ArithmeticError('Nonconsecutive periods')
        b,j,a,p,e,d,c = [_nonnegative(r[k],k) for k in ('opening','interest','principal','payment','extra','outflow','closing')]
        check(b,previous); check(j,b*i); check(p,j+a); check(d,p+e); check(c,b-a-e)
        if c>b: raise ArithmeticError('Balance increased')
        previous=c
    check(previous,0)
    interest=math.fsum(r['interest'] for r in rows)
    extra=math.fsum(r['extra'] for r in rows)
    paid=math.fsum(r['outflow'] for r in rows)
    check(math.fsum(r['principal']+r['extra'] for r in rows),L)
    check(paid,L+interest)
    pv=net_present_value([CashFlow(r['period'],r['outflow']) for r in rows],i)
    check(pv,L)
    return dict(periods=len(rows),interest=interest,extra=extra,total=paid,pv=pv,closing=previous)


def implied_cost(net_proceeds, outflows):
    L = _principal(net_proceeds)
    ps = [_nonnegative(x,'outflow') for x in outflows]
    if not ps or not any(ps): raise ValueError('Positive payments required')
    # Preserve the sign of the undiscounted residual, even near equality.
    gap=math.fsum([*ps, -L])
    if gap < 0: raise ValueError('No nonnegative root')
    if gap == 0: return 0.0
    def f(i):
        # Stable near zero: subtract the discount loss from the initial gap.
        # At larger rates use direct discounted flows to avoid cancellation.
        log=math.log1p(i)
        if i < 0.01:
            return math.fsum([gap, *(p*math.expm1(-t*log) for t,p in enumerate(ps,1))])
        return math.fsum([*(p*math.exp(-t*log) for t,p in enumerate(ps,1)), -L])
    lo,hi=0.,1.
    while f(hi)>0:
        hi*=2
        if hi>1e12: raise ArithmeticError('Root outside numerical range')
    # Require accuracy relative to the initial gap as well as the principal.
    tol=min(1e-12*L, 1e-10*gap)
    for _ in range(1100):
        mid=lo+(hi-lo)/2; val=f(mid)
        if mid>0 and abs(val)<=tol: return mid
        if mid==lo or mid==hi:
            if mid>0 and abs(val)<=max(tol, 4*math.ulp(gap)): return mid
            break
        if val>0: lo=mid
        else: hi=mid
    raise ArithmeticError('Cost root not resolved')


def simulate(principal, rate, n, *, fee=0, insurance=0, **kwargs):
    L=_principal(principal); F=_nonnegative(fee,'fee'); S=_nonnegative(insurance,'insurance')
    if F>=L: raise ValueError('Fee must be smaller than principal')
    rows=schedule(L,rate,n,**kwargs)
    result=audit(rows,L,rate)
    outflows=[_finite(r['outflow']+S,'total cash outflow') for r in rows]
    # With no fees or insurance the audited schedule has the contractual PV.
    # Do not infer a spurious rate from binary rounding of its cash flows.
    cost=_nonnegative(rate, 'rate') if F==0 and S==0 else implied_cost(L-F,outflows)
    return dict(rows=rows,**result,net_proceeds=L-F,outflows=outflows,
                implied_rate=cost,annual_equivalent=math.expm1(12*math.log1p(cost)))


def compare_scenarios(principal, rate, n, *, extras=None):
    result=[]
    for system in ('constant_principal','fixed_payment'):
        for scenario in ('baseline','shorten_term','reduce_payment'):
            z=simulate(principal,rate,n,system=system,
                       extras=None if scenario=='baseline' else extras,
                       strategy='shorten_term' if scenario=='baseline' else scenario)
            result.append(dict(system=system,scenario=scenario,periods=z['periods'],
                               first_payment=z['rows'][0]['payment'],interest=z['interest'],
                               total=z['total'],pv=z['pv'],extra=z['extra']))
    return result


def grace_balance(principal, rate, months, *, mode):
    L,i,c=_principal(principal),_nonnegative(rate,'rate'),_integer(months)
    if mode=='capitalized': return _finite(L*math.exp(c*math.log1p(i)),'balance'),[0.]*c
    if mode=='interest_only': return L,[_finite(L*i,'interest')]*c
    if mode=='waived': return L,[0.]*c
    raise ValueError('Unknown grace mode')


def plot_comparison(rows, destination=None):
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(7,3.6))
    ax.bar(range(len(rows)),[r['interest'] for r in rows])
    ax.set_xticks(range(len(rows)),[('SAC' if r['system']=='constant_principal' else 'Price')+'\n'+r['scenario'].replace('_',' ') for r in rows],fontsize=8)
    ax.set_ylabel('Total interest (hypothetical USD)');ax.grid(axis='y',alpha=.2)
    fig.tight_layout()
    if destination: fig.savefig(destination,dpi=200)
    return fig,ax

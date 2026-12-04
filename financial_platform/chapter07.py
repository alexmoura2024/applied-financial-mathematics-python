"""Deterministic annuities: integer periods, decimal effective rates, no fees.
Not a contractual settlement engine. Valuation amounts use signed cash flows.
"""
import math
import csv
from pathlib import Path
from .chapter01 import CashFlow, net_present_value, _finite, _rate, _principal


def _integer(n, name='n', minimum=0):
    if isinstance(n, bool) or not isinstance(n, int) or n < minimum:
        raise ValueError(f'{name}: expected integer >= {minimum}')
    return n


def _timing(timing):
    if timing not in ('ordinary', 'due'):
        raise ValueError('timing must be ordinary or due')
    return timing


def _exp(x):
    try:
        return _finite(math.exp(x), 'factor')
    except OverflowError as exc:
        raise ValueError('factor outside numeric range') from exc


def _expm1(x):
    try:
        return math.expm1(x)
    except OverflowError as exc:
        raise ValueError('factor outside numeric range') from exc


def pv_factor(n, rate):
    n, i = _integer(n), _rate(rate)
    if n == 0 or i == 0:
        return float(n)
    return _finite(-_expm1(-n*math.log1p(i))/i, 'PV factor')


def fv_factor(n, rate):
    n, i = _integer(n), _rate(rate)
    if n == 0 or i == 0:
        return float(n)
    return _finite(_expm1(n*math.log1p(i))/i, 'FV factor')


def level_schedule(payment, n, *, timing='ordinary', deferral=0):
    p, n = _finite(payment, 'payment'), _integer(n)
    c, timing = _integer(deferral, 'deferral'), _timing(timing)
    first = c + (timing == 'ordinary')
    return [CashFlow(first+k, p) for k in range(n)]


def level_pv(payment, rate, n, *, timing='ordinary', deferral=0):
    p, i = _finite(payment, 'payment'), _rate(rate)
    c, timing = _integer(deferral, 'deferral'), _timing(timing)
    a = pv_factor(n, i)
    if n == 0 or p == 0:
        return 0.0
    shift = _exp(((timing == 'due')-c)*math.log1p(i))
    return _finite(p*a*shift, 'PV')


def payment_for_loan(principal, rate, n, *, timing='ordinary', deferral=0):
    L, n = _principal(principal), _integer(n, minimum=1)
    a = level_pv(1, rate, n, timing=timing, deferral=deferral)
    if a <= 0:
        raise ValueError('PV factor not representable as positive')
    return _finite(L/a, 'payment')


def growing_pv(first, rate, growth, n):
    p, i, g = _finite(first, 'first payment'), _rate(rate), _rate(growth)
    n = _integer(n)
    if n == 0 or p == 0:
        return 0.0
    if i == g:
        return _finite(p*n/(1+i), 'PV')
    delta = (g-i)/(1+i)
    # log1p preserves the near-equal case; use log difference near -1.
    log_ratio = math.log1p(delta) if delta > -0.5 and math.isfinite(delta) else math.log1p(g)-math.log1p(i)
    return _finite(-p*_expm1(n*log_ratio)/(i-g), 'PV')


def perpetuity_pv(first, rate, *, growth=0):
    p, i, g = _principal(first), _rate(rate), _rate(growth)
    if i <= g:
        raise ValueError('Perpetuity requires discount rate > growth')
    return _finite(p/(i-g), 'PV')


def implied_rate(principal, payment, n, *, timing='ordinary', deferral=0,
                 lower=-0.5, upper=1.0, monetary_tolerance=1e-8):
    L, p = _principal(principal), _principal(payment)
    n, c = _integer(n, minimum=1), _integer(deferral, 'deferral')
    timing = _timing(timing)
    lo, hi = _rate(lower), _rate(upper)
    tol = _principal(monetary_tolerance)
    if not lo < hi:
        raise ValueError('Invalid bracket')
    if timing == 'due' and c == 0 and n == 1:
        raise ValueError('Single immediate payment cannot identify a rate')
    def f(i):
        return level_pv(p, i, n, timing=timing, deferral=c)-L
    fl, fh = f(lo), f(hi)
    if abs(fl) <= tol: return lo
    if abs(fh) <= tol: return hi
    if fl < 0 or fh > 0:
        raise ValueError('No root in the stated bracket')
    for _ in range(200):
        mid = lo + (hi-lo)/2
        fm = f(mid)
        if abs(fm) <= tol:
            return mid
        if mid == lo or mid == hi:
            break
        if fm > 0: lo = mid
        else: hi = mid
    raise ArithmeticError('Requested monetary tolerance not attained')


def evaluate_flows(flows, rate, *, focal_date=0):
    i, target = _rate(rate), _integer(focal_date, 'focal date')
    flows = list(flows)
    if not flows:
        raise ValueError('Provide cash flows')
    rows = []
    for flow in flows:
        if not isinstance(flow, CashFlow) or not flow.period.is_integer():
            raise ValueError('Expected CashFlow objects at integer dates')
        t, p = int(flow.period), flow.amount
        factor = _exp(-t*math.log1p(i))
        rows.append(dict(period=t, payment=p, discount_factor=factor,
                         present_value=_finite(p*factor, 'PV'),
                         focal_value=_finite(p*_exp((target-t)*math.log1p(i)), 'focal value')))
    pv = _finite(math.fsum(r['present_value'] for r in rows), 'PV')
    fv = _finite(math.fsum(r['focal_value'] for r in rows), 'focal value')
    if not math.isclose(pv, net_present_value(flows, i), rel_tol=1e-9, abs_tol=1e-7):
        raise ArithmeticError('Chapter 1 reconciliation failed')
    return dict(pv=pv, focal_value=fv, focal_date=target, rows=rows)


def level_summary(payment, n, rate, *, timing='ordinary', deferral=0):
    flows = level_schedule(payment, n, timing=timing, deferral=deferral)
    result = evaluate_flows(flows, rate, focal_date=n+deferral)
    formula = level_pv(payment, rate, n, timing=timing, deferral=deferral)
    if not math.isclose(result['pv'], formula, rel_tol=1e-9, abs_tol=1e-7):
        raise ArithmeticError('Schedule and formula disagree')
    result.update(pv_formula=formula, nominal_total=_finite(flows[0].amount*n, 'nominal total'))
    return result


def export_schedule(rows, destination):
    rows = [dict(r) for r in rows]
    if not rows or any(set(r) != set(rows[0]) for r in rows):
        raise ValueError('Empty or inconsistent schedule')
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    return path


def plot_schedule(rows, destination=None):
    import matplotlib.pyplot as plt
    rows = list(rows)
    if not rows: raise ValueError('Empty schedule')
    t = [r['period'] for r in rows]
    p = [r['payment'] for r in rows]
    pv = [r['present_value'] for r in rows]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.vlines(t, 0, p, color='#16324A', alpha=.7)
    ax.scatter(t, p, label='Payment', color='#16324A')
    ax.scatter(t, pv, label='Present value', marker='s', color='#086A70')
    ax.set(xlabel='Period', ylabel='Hypothetical USD', title='Payment schedule and discounted values')
    ax.axhline(0, color='black', lw=.6); ax.legend(); ax.grid(alpha=.2)
    fig.tight_layout()
    if destination is not None:
        fig.savefig(destination, dpi=200)
    return fig, ax

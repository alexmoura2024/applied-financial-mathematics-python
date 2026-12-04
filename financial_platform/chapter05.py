"""Receivables: decimal rates, explicit periods/dates, no regulatory CET/APR."""
from math import log1p, expm1, exp, log, fsum, isfinite
from datetime import date
import csv
from financial_platform.chapter01 import (_finite, _principal, _term,
                                           _positive_result, implied_rate, _log_ratio)
from financial_platform.chapter04 import year_fraction

METHODS = ('rational_simple', 'commercial_simple', 'rational_compound', 'commercial_compound')


def discounted_value(face, rate, periods, method):
    n, i, t = _principal(face), _finite(rate, 'rate'), _term(periods)
    if i < 0: raise ValueError('Nonnegative discounts only')
    if method == 'rational_simple': exponent = -log1p(i*t)
    elif method == 'commercial_simple':
        if i*t >= 1: raise ValueError('Nonpositive discount factor')
        exponent = log1p(-i*t)
    elif method == 'rational_compound': exponent = -t*log1p(i)
    elif method == 'commercial_compound':
        if i >= 1: raise ValueError('Discount must be below 100%')
        exponent = t*log1p(-i)
    else: raise ValueError('Unknown discount method')
    return _positive_result(n, exponent)


def simple_interest_equivalent(d, periods):
    d, t = _finite(d, 'discount rate'), _term(periods)
    if d < 0 or t == 0 or d*t >= 1: raise ValueError('Invalid simple discount or term')
    return _finite(d/(1-d*t), 'equivalent rate')


def evaluate_proposal(name, face, periods, start, end, method, rate, fee=0, tax=0):
    face = _principal(face)
    periods = _term(periods)
    years = year_fraction(start, end, 'ACT/365F')
    if periods <= 0 or years <= 0: raise ValueError('Positive term required')
    fee, tax = _finite(fee, 'fee'), _finite(tax, 'tax')
    if min(fee, tax) < 0: raise ValueError('Negative fee or tax')
    pv = discounted_value(face, rate, periods, method)
    net = _principal(pv-fee-tax)
    return dict(name=str(name), face=face, periods=periods, start=start.isoformat(),
                end=end.isoformat(), method=method, rate=float(rate), fee=fee, tax=tax,
                discounted=pv, net=net, cost=face-net,
                term_rate=implied_rate(net, face, 1), annual_rate=implied_rate(net, face, years))


def rank_proposals(proposals):
    rows = [evaluate_proposal(**p) for p in proposals]
    if not rows: raise ValueError('At least one proposal required')
    keys = ('face', 'periods', 'start', 'end')
    if any(any(r[k] != rows[0][k] for k in keys) for r in rows):
        raise ValueError('Require identical face, term and dates for controlled ranking')
    return sorted(rows, key=lambda r: -r['net'])


def export_comparison(rows, path):
    rows = list(rows)
    if not rows: raise ValueError('No rows to export')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def plot_comparison(rows, path=None):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6,3))
    ax.bar([r['name'] for r in rows], [r['net'] for r in rows])
    ax.set_ylabel('Net proceeds (hypothetical USD)'); fig.tight_layout()
    if path: fig.savefig(path)
    return fig, ax


def annual_payment_rate(net, payments):
    """Positive future payments (days, amount); ACT/365F; solve in log-rate.
    Reject nonrepresentable roots and large residuals instead of silently clipping.
    """
    net = _principal(net)
    rows = [(_term(d), _principal(p)) for d,p in payments]
    if not rows or any(d <= 0 for d,p in rows): raise ValueError('Positive dated payments required')
    if len(rows) == 1:
        d, p = rows[0]
        return implied_rate(net, p, d/365)
    terms = [(d/365, _log_ratio(net, p)) for d,p in rows]
    def residual(x):
        z = [a-t*x for t,a in terms]
        m = max(z)
        return m+log(fsum(exp(v-m) for v in z))
    lo, hi = -1., 1.
    for _ in range(100):
        if residual(lo) >= 0 and residual(hi) <= 0: break
        if residual(lo) < 0: lo *= 2
        if residual(hi) > 0: hi *= 2
    else: raise ValueError('Unable to bracket root')
    for _ in range(160):
        mid = (lo+hi)/2
        if residual(mid)>0: lo=mid
        else: hi=mid
    try: r=expm1((lo+hi)/2)
    except OverflowError as exc: raise ValueError('Rate outside numeric range') from exc
    if not isfinite(r) or r<=-1 or abs(residual(log1p(r)))>1e-10:
        raise ValueError('Root not representable to required accuracy')
    return r

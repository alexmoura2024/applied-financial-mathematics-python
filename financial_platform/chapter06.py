"""Inflation and purchasing power. Decimal rates; aligned, hypothetical series."""
import csv
import math
from pathlib import Path
from .chapter01 import _finite, _principal, _rate, CashFlow, net_present_value


def _valid(x, label):
    return _finite(x, label)


def price_index(rates, initial=100.):
    initial = _principal(initial)
    rows = [dict(period=0, rate=0., factor=1., index=initial, cumulative=0.)]
    logs = []
    for t, rate in enumerate(rates, 1):
        rate = _rate(rate)
        logs.append(math.log1p(rate))
        try:
            log_factor = math.fsum(logs)
            factor = math.exp(log_factor)
            cumulative = math.expm1(log_factor)
        except OverflowError as exc:
            raise ValueError('Index outside numerical range') from exc
        idx = _principal(initial * factor)
        rows.append(dict(period=t, rate=rate, factor=factor, index=idx,
                         cumulative=_rate(cumulative)))
    if len(rows) == 1:
        raise ValueError('At least one inflation observation required')
    return rows


def cumulative_inflation(rates):
    return price_index(rates)[-1]['cumulative']


def real_return(nominal, inflation):
    i, p = _rate(nominal), _rate(inflation)
    # Algebraically equivalent to (1+i)/(1+p)-1; avoids cancellation near zero.
    return _rate((i-p)/(1+p))


def nominal_from_real(real, inflation):
    r, p = _rate(real), _rate(inflation)
    return _rate(math.fsum([r, p, r*p]))


def _aligned(values, indices):
    v = [_valid(x, 'amount') for x in values]
    p = [_principal(x) for x in indices]
    if not v or len(v) != len(p):
        raise ValueError('Nonempty aligned sequences required')
    return v, p


def deflate_series(values, indices, base=0):
    v, p = _aligned(values, indices)
    if type(base) is not int or not 0 <= base < len(p):
        raise ValueError('Invalid base position')
    return [dict(period=t, nominal=y, index=q, base=base, base_index=p[base],
                 real=_valid(y*(p[base]/q), 'real amount'))
            for t,(y,q) in enumerate(zip(v,p))]


def purchasing_power(capital, nominal, inflation):
    c = _principal(capital)
    r = real_return(nominal, inflation)
    return dict(nominal_amount=_valid(c*(1+_rate(nominal)), 'nominal amount'),
                real_amount=_valid(c*(1+r), 'real amount'), real_rate=r)


def nominal_real_pv(real_flows, indices, real_rate):
    """Same deterministic discounting assumptions; regular periods 0,...,T."""
    values, prices = _aligned(real_flows, indices)
    r = _rate(real_rate)
    rows = []
    for t, (v, p) in enumerate(zip(values, prices)):
        try:
            f = _principal(p/prices[0]); d = _principal((1+r)**t)
            nd = _principal(d*f); n = _valid(v*f, 'nominal flow')
            rows.append(dict(period=t, real_flow=v, nominal_flow=n,
                             real_factor=d, nominal_factor=nd,
                             real_pv=_valid(v/d,'PV'), nominal_pv=_valid(n/nd,'PV')))
        except (OverflowError, ZeroDivisionError) as exc:
            raise ValueError('Discount factors outside numerical range') from exc
    a = math.fsum(x['real_pv'] for x in rows)
    b = math.fsum(x['nominal_pv'] for x in rows)
    reference = net_present_value([CashFlow(t,v) for t,v in enumerate(values)],r)
    if not math.isclose(a,reference,rel_tol=1e-10,abs_tol=1e-8):
        raise ArithmeticError('Chapter 1 integration check failed')
    if not math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8):
        raise ArithmeticError('Nominal-real consistency check failed')
    return dict(real_pv=a,nominal_pv=b,difference=b-a,rows=rows)


def export_series(rows,path):
    rows = list(rows)
    if not rows or any(set(x)!=set(rows[0]) for x in rows):
        raise ValueError('Nonempty rectangular rows required')
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return path


def plot_purchasing_power(rows,path=None):
    import matplotlib.pyplot as plt
    rows=list(rows)
    if not rows: raise ValueError('No observations')
    fig,ax=plt.subplots(figsize=(7,4))
    ax.plot([x['period'] for x in rows],[x['nominal'] for x in rows],marker='o',label='Nominal')
    ax.plot([x['period'] for x in rows],[x['real'] for x in rows],marker='s',label='Base-date purchasing power')
    ax.set(xlabel='Period',ylabel='USD (hypothetical)'); ax.grid(alpha=.25); ax.legend(); fig.tight_layout()
    if path is not None: fig.savefig(path,dpi=170)
    return fig,ax

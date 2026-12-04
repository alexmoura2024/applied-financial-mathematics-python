"""Periodic investment valuation. Hypothetical cash flows, not advice."""
import csv
import math
from pathlib import Path
from .chapter01 import CashFlow, net_present_value, _finite, _rate
from .chapter07 import pv_factor


def flows(values):
    f = tuple(_finite(x, 'cash flow') for x in values)
    if not f:
        raise ValueError('Empty cash flows')
    return f


def npv(values, rate):
    return net_present_value([CashFlow(t, x) for t, x in enumerate(flows(values))], rate)


def audit(values, rate):
    f, k = flows(values), _rate(rate)
    rows = []
    for t, x in enumerate(f):
        d = math.exp(-t * math.log1p(k))
        rows.append(dict(period=t, cash_flow=x, discount_factor=d,
                         present_value=_finite(x*d, 'PV')))
    result = math.fsum(r['present_value'] for r in rows)
    reference = npv(f, k)
    if not math.isclose(result, reference, rel_tol=1e-10, abs_tol=1e-7):
        raise ArithmeticError('NPV reconciliation failed')
    return dict(npv=result, rows=rows, verified=True)


def variable_npv(values, rates):
    f, ks = flows(values), tuple(_rate(k) for k in rates)
    if len(ks) != len(f)-1:
        raise ValueError('One rate per interval required')
    acc, terms = 0., [f[0]]
    for x, k in zip(f[1:], ks):
        acc += math.log1p(k)
        terms.append(_finite(x*math.exp(-acc), 'PV'))
    return _finite(math.fsum(terms), 'NPV')


def compare_projects(a, b, rate):
    a, b = flows(a), flows(b)
    if len(a) != len(b):
        raise ValueError('Use aligned horizons')
    inc = tuple(y-x for x, y in zip(a, b))
    av, bv, dv = (npv(f, rate) for f in (a,b,inc))
    if not math.isclose(bv-av, dv, abs_tol=1e-6, rel_tol=1e-10):
        raise ArithmeticError('Incremental NPV reconciliation failed')
    return dict(npv_a=av, npv_b=bv, incremental=inc, incremental_npv=dv)


def equivalent_annual_value(values, rate):
    f = flows(values)
    if len(f) < 2:
        raise ValueError('At least one future period required')
    return npv(f, rate)/pv_factor(len(f)-1, rate)


def sensitivity(values, rates):
    f = flows(values)
    result = [(k, npv(f, k)) for k in rates]
    if not result:
        raise ValueError('At least one rate required')
    return result


def expected_npv(scenarios, rate):
    s = [(_finite(p,'probability'), flows(f)) for p,f in scenarios]
    if not s or any(not 0<=p<=1 for p,f in s):
        raise ValueError('Invalid probabilities')
    if not math.isclose(math.fsum(p for p,f in s),1,rel_tol=0,abs_tol=1e-12):
        raise ValueError('Probabilities must sum to one')
    if len({len(f) for p,f in s}) != 1:
        raise ValueError('Align horizons')
    weighted = math.fsum(p*npv(f,rate) for p,f in s)
    mean = [math.fsum(p*f[t] for p,f in s) for t in range(len(s[0][1]))]
    if not math.isclose(weighted,npv(mean,rate),abs_tol=1e-7,rel_tol=1e-10):
        raise ArithmeticError('Scenario reconciliation failed')
    return weighted


def payback(values, rate=0):
    f, k = flows(values), _rate(rate)
    if f[0]>=0 or any(x<0 for x in f[1:]):
        raise ValueError('Conventional cash flows required')
    remaining = -f[0]
    for t,x in enumerate(f[1:],1):
        pv = x*math.exp(-t*math.log1p(k))
        if pv>=remaining and pv>0:
            return t, t-1+remaining/pv
        remaining -= pv
    return None, None


def fcff(ebit, tax, depreciation, capex, delta_nwc):
    e,t,d,c,w = [_finite(x,'FCFF input') for x in (ebit,tax,depreciation,capex,delta_nwc)]
    if not 0<=t<=1 or d<0 or c<0:
        raise ValueError('Invalid tax, depreciation or CAPEX')
    return _finite(e*(1-t)+d-c-w, 'FCFF')


def export_csv(rows, destination):
    rows = list(rows)
    if not rows or any(set(r)!=set(rows[0]) for r in rows):
        raise ValueError('Empty or inconsistent rows')
    p = Path(destination); p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',newline='',encoding='utf-8-sig') as out:
        writer = csv.DictWriter(out,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    return p


def plot_npv(values, rate, destination=None):
    import matplotlib.pyplot as plt
    r = audit(values,rate)['rows']; t = [x['period'] for x in r]
    fig,ax = plt.subplots(figsize=(8,4))
    ax.bar([x-.18 for x in t],[x['cash_flow'] for x in r],.36,label='Cash flow')
    ax.bar([x+.18 for x in t],[x['present_value'] for x in r],.36,label='Present value')
    ax.axhline(0,color='black',lw=.8); ax.set(xlabel='Year',ylabel='USD'); ax.legend(); fig.tight_layout()
    if destination: fig.savefig(destination,dpi=180)
    return fig,ax

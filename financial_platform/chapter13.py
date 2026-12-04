"""Annual hypothetical equity and operating-asset valuation models."""
from .chapter01 import _finite, _rate
from .chapter09 import npv

def terminal_value(next_flow, rate, growth):
    f, k, g = _finite(next_flow, 'flow'), _rate(rate), _rate(growth)
    if k <= g or f < 0:
        raise ValueError('Require rate > growth and nonnegative terminal flow')
    return _finite(f / (k-g), 'terminal value')

def gordon_growth(next_dividend, cost_equity, growth):
    return terminal_value(next_dividend, cost_equity, growth)

def enterprise_value(flows, rate, growth):
    f = tuple(_finite(x, 'flow') for x in flows)
    if not f: raise ValueError('Explicit forecast required')
    tv = terminal_value(f[-1]*(1+_rate(growth)), rate, growth)
    return npv((0, *f[:-1], f[-1]+tv), rate)

def multistage_ddm(dividends, cost_equity, growth):
    d = tuple(_finite(x, 'dividend') for x in dividends)
    if any(x < 0 for x in d): raise ValueError('Negative dividend')
    return enterprise_value(d, cost_equity, growth)

def fcff(ebit, tax, depreciation, capex, change_nwc):
    e,t,d,c,w = (_finite(x,'input') for x in (ebit,tax,depreciation,capex,change_nwc))
    if not 0<=t<=1 or min(d,c)<0: raise ValueError('Invalid tax or expenditure')
    return _finite(e*(1-t)+d-c-w, 'FCFF')

def fcfe(net_income, depreciation, capex, change_nwc, net_borrowing):
    i,d,c,w,b = (_finite(x,'input') for x in (net_income,depreciation,capex,change_nwc,net_borrowing))
    if min(d,c)<0: raise ValueError('Negative expenditure or depreciation')
    return _finite(i+d-c-w+b,'FCFE')

def wacc(equity, debt, cost_equity, cost_debt, tax):
    e,d,t = (_finite(x,'input') for x in (equity,debt,tax))
    ke,kd = _rate(cost_equity), _rate(cost_debt)
    if min(e,d)<0 or max(e,d)<=0 or not 0<=t<=1: raise ValueError('Invalid weights or tax')
    # Normalize before adding or multiplying: market values may be very large.
    scale = max(e,d)
    e,d = e/scale,d/scale
    return _finite((e/(e+d))*ke+(d/(e+d))*kd*(1-t),'WACC')

def equity_value(ev, debt, excess_cash=0, other_claims=0):
    v,d,c,o = (_finite(x,'input') for x in (ev,debt,excess_cash,other_claims))
    if min(d,c,o)<0: raise ValueError('Negative bridge input')
    return _finite(v-d+c-o,'equity value')

def sensitivity_matrix(flows, rates, growths):
    f,gs=tuple(flows),tuple(growths)
    return tuple(tuple(enterprise_value(f,k,g) if _rate(k)>_rate(g) else None for g in gs) for k in rates)


def valuation_breakdown(flows, rate, growth):
    """Explicit and terminal PV, with algebraic share (None for zero EV)."""
    f = tuple(_finite(x, 'flow') for x in flows)
    if not f:
        raise ValueError('Explicit forecast required')
    k, g = _rate(rate), _rate(growth)
    tv = terminal_value(f[-1]*(1+g), k, g)
    explicit = npv((0, *f), k)
    terminal_pv = npv((0, *([0]*(len(f)-1)), tv), k)
    total = enterprise_value(f, k, g)
    return {'explicit_pv': explicit, 'terminal': tv,
            'terminal_pv': terminal_pv, 'value': total,
            'terminal_share': terminal_pv/total if total else None,
            'residual': total-explicit-terminal_pv}


def audit_equity(flows, rate, growth, debt, cash, shares):
    """All monetary totals and share counts must use matching scales."""
    n = _finite(shares, 'shares')
    if n <= 0:
        raise ValueError('Positive share count required')
    out = valuation_breakdown(flows, rate, growth)
    eq = equity_value(out['value'], debt, cash)
    return {**out, 'equity': eq, 'per_share': _finite(eq/n, 'per share')}


def per_share_sensitivity(flows, rates, growths, debt, cash, shares):
    f, gs = tuple(flows), tuple(growths)
    return tuple(tuple(audit_equity(f,k,g,debt,cash,shares)['per_share']
                       if _rate(k)>_rate(g) else None for g in gs)
                 for k in rates)

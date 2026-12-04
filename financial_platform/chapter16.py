"""Integrated educational cases. Amounts are in a single hypothetical currency."""
import math
import numpy as np
from .chapter01 import _finite
from .chapter03 import equivalent_rate
from .chapter06 import cumulative_inflation
from .chapter08 import simulate
from .chapter09 import npv
from .chapter10 import irr
from .chapter11 import settle
from .chapter12 import bond_price, stress_test
from .chapter13 import enterprise_value, equity_value, wacc
from .chapter14 import minimum_variance, expected_return, portfolio_volatility
from .chapter15 import simulate_npv, summarize, downside_summary


def savings_plan(initial, contributions, annual_rate, annual_inflation):
    """End-of-month deposits; annual effective rates converted to months."""
    b = _finite(initial, 'initial')
    if b < 0:
        raise ValueError('Negative initial savings')
    c = tuple(_finite(x, 'deposit') for x in contributions)
    if not c or min(c) < 0:
        raise ValueError('Nonempty nonnegative deposits required')
    i = equivalent_rate(annual_rate, 1, 1/12)
    pi = equivalent_rate(annual_inflation, 1, 1/12)
    balances = [b]
    for x in c:
        b = _finite(b*(1+i)+x, 'balance')
        balances.append(b)
    inflation = cumulative_inflation([pi]*len(c))
    return dict(balances=balances, nominal=b, real=b/(1+inflation),
                deposits=initial+math.fsum(c), monthly_rate=i)


def financing_case(principal, monthly_rate, months, fee=0, budget=None):
    """Compare SAC and fixed payments, including a fee withheld at origination."""
    if budget is not None and _finite(budget, 'budget') < 0:
        raise ValueError('Negative budget')
    result = {}
    for system in ('constant_principal', 'fixed_payment'):
        s = simulate(principal, monthly_rate, months, fee=fee, system=system)
        peak = max(s['outflows'])
        result[system] = dict(peak=peak, total=s['total'], interest=s['interest'],
                              net_proceeds=s['net_proceeds'], annual_cost=s['annual_equivalent'],
                              affordable=None if budget is None else peak <= budget)
    return result


def investment_case(initial, means, covariance, rate, paths, seed):
    """Conventional expected flows; deterministic NPV and stochastic downside."""
    m = tuple(means)
    if initial <= 0 or not m or min(m) <= 0:
        raise ValueError('Require positive outlay and expected inflows')
    f = (-initial, *m)
    samples = simulate_npv(initial, m, covariance, rate, paths, seed)
    return dict(npv=npv(f, rate), irr=irr(f), **summarize(samples),
                **downside_summary(samples))


def valuation_case(principal, rates, tax, fee, inflation, face, coupon,
                   years, yield_rate, shock, flows, equity, debt, ke, kd,
                   corporate_tax, growth, excess_cash=0):
    """Separate deposit, bond, and corporate valuations; no cross-asset ranking."""
    deposit = settle(principal, rates, tax, fee, inflation)
    price = bond_price(face, coupon, years, yield_rate)
    k = wacc(equity, debt, ke, kd, corporate_tax)
    ev = enterprise_value(flows, k, growth)
    return dict(deposit=deposit, bond_price=price,
                bond_stress=stress_test(face,coupon,years,yield_rate,shock),
                wacc=k, enterprise_value=ev,
                equity_value=equity_value(ev,debt,excess_cash))


def portfolio_case(mu, covariance, capital, paths, seed):
    """Long-only minimum variance; one-period normal simple returns."""
    capital = _finite(capital,'capital')
    if capital <= 0 or isinstance(paths, bool) or not isinstance(paths, (int,np.integer)) or paths < 2:
        raise ValueError('Positive capital and at least two paths required')
    w = minimum_variance(covariance)
    mean = expected_return(w,mu)
    sd = portfolio_volatility(w,covariance)
    # Simulating the scalar portfolio is equivalent under joint normality.
    pnl = capital*np.random.default_rng(seed).normal(mean,sd,paths)
    return dict(weights=w.tolist(), expected_return=mean, volatility=sd,
                expected_pnl=capital*mean, **summarize(pnl), **downside_summary(pnl))


def brazilian_projects():
    """Four restored R45 cases; independent BRL scenarios, not real quotes."""
    from .chapter06 import real_return
    from .chapter12 import zero_price_252
    from .chapter13 import audit_equity, per_share_sensitivity
    credit = {s: simulate(120000,.015,12,fee=2400,system=s)
              for s in ('constant_principal','fixed_payment')}
    for v in credit.values():
        v['cash_headroom'] = {str(b): [b-p for p in v['outflows']]
                              for b in (11000,12000)}
    flows = (-170000,55000,65000,125000)
    adverse = (-170000,49500,58500,117000)
    investment = dict(flows=flows, adverse_flows=adverse, npv=npv(flows,.12),
                      npv_14=npv(flows,.14), adverse_npv=npv(adverse,.12))
    pi = cumulative_inflation([.004,.005,-.001,.003])
    fixed_income = dict(inflation=pi, real_return=real_return(.02,pi),
                        price_12=zero_price_252(1000,504,.12),
                        price_13=zero_price_252(1000,504,.13))
    company = audit_equity([50000,54000,58000],.105,.035,120000,0,10000)
    company['sensitivity'] = per_share_sensitivity([50000,54000,58000],
                            [.095,.105,.115],[.025,.035,.045],120000,0,10000)
    company['adverse_per_share'] = audit_equity([45000,48600,52200],.105,.035,120000,0,10000)['per_share']
    return dict(credit=credit, investment=investment, fixed_income=fixed_income, company=company)


def audit_synthetic_macro(path):
    """Validate a strictly normalized synthetic CSV; hash the exact bytes read.

    This parser cannot authenticate provenance. The caller must establish that
    the input is synthetic; this function never certifies official observations.
    """
    import csv, io, hashlib, re
    from pathlib import Path
    raw = Path(path).read_bytes()
    reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
    columns = ['month','ipca_monthly_pct','di_annual_hypothetical_pct']
    if next(reader,None) != columns:
        raise ValueError('Unexpected CSV schema or units')
    rows = []; previous = None
    for row in reader:
        if len(row)!=3 or not re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])',row[0]):
            raise ValueError('Malformed row or month')
        y,mo=map(int,row[0].split('-')); serial=y*12+mo
        if y==0 or (previous is not None and serial!=previous+1):
            raise ValueError('Months must be ordered, unique and contiguous')
        previous=serial
        ipca,di=(_finite(float(x),'percentage') for x in row[1:])
        if min(ipca,di)<=-100: raise ValueError('Nonpositive accumulation factor')
        rows.append((row[0],ipca,di))
    if len(rows)!=12: raise ValueError('Require twelve consecutive months')
    return dict(origin='synthetic (caller-declared, not authenticated)',
                sha256=hashlib.sha256(raw).hexdigest(), observations=len(rows),
                start=rows[0][0], end=rows[-1][0], columns=columns,
                inflation=cumulative_inflation([r[1]/100 for r in rows]),
                mean_di_quote_pct=math.fsum(r[2] for r in rows)/len(rows))


def export_brazilian_dossier(source, destination):
    """Export scenario results and provenance together; no network calls."""
    import csv,json,platform
    from pathlib import Path
    p=Path(destination); p.mkdir(parents=True,exist_ok=True)
    data=audit_synthetic_macro(source)
    cases=brazilian_projects()
    report=dict(classification='hypothetical educational cases', currency='BRL',
                versions=dict(python=platform.python_version(),numpy=np.__version__),
                projects=cases, data=data,
                assumptions=dict(credit=dict(principal=120000,monthly_rate=.015,months=12,fee=2400),
                    investment=dict(equipment=150000,working_capital=20000,operating_flows=[55000,65000,80000],disposal=25000,recovery=20000,annual_rate=.12),
                    fixed_income=dict(monthly_inflation=[.004,.005,-.001,.003],nominal_four_month_return=.02,face=1000,years=2,spot_rates=[.12,.13]),
                    company=dict(fcff=[50000,54000,58000],wacc=.105,growth=.035,net_debt=120000,shares=10000)),
                limitations='No official observations, taxes or regulatory CET; DI quote mean is not realized return.')
    (p/'audit.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    with (p/'indicators.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['indicator','value','unit','period','classification'])
        for name,value,unit,period in [('price_monthly_cost',cases['credit']['fixed_payment']['implied_rate'],'fraction','month'),('project_npv',cases['investment']['npv'],'BRL','date zero'),('four_month_inflation',cases['fixed_income']['inflation'],'fraction','four months'),('company_per_share',cases['company']['per_share'],'BRL/share','date zero'),('synthetic_12_month_inflation',data['inflation'],'fraction','twelve months')]:
            w.writerow([name,value,unit,period,'hypothetical'])
    return report

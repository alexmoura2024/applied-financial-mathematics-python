"""Hypothetical bullet investments; maturity settlement, no default."""
import math
from .chapter01 import _finite, _rate
from .chapter06 import real_return

def _factor(rates):
    rates = tuple(_rate(r) for r in rates)
    if not rates:
        raise ValueError('At least one period required')
    return math.prod(1+r for r in rates)

def settle(principal, rates, tax=0, fee=0, inflation=None):
    p, tax, fee = (_finite(x, 'input') for x in (principal,tax,fee))
    if p<=0 or not 0<=tax<=1 or fee<0:
        raise ValueError('Invalid principal, tax or fee')
    rates=tuple(rates)
    gross=_finite(p*_factor(rates),'gross')
    levy=tax*max(gross-p,0)
    net=_finite(gross-levy-fee,'net')
    if net<=0: raise ValueError('Nonpositive proceeds')
    result=dict(gross=gross,tax=levy,fee=fee,net=net,nominal=net/p-1,
                annualized=math.expm1(math.log(net/p)/len(rates)))
    if inflation is not None:
        inflation=tuple(inflation)
        if len(inflation)!=len(rates): raise ValueError('Align periods')
        result['real']=real_return(result['nominal'],_factor(inflation)-1)
    return result

def indexed_rates(inflation, real_rates):
    a,b=tuple(inflation),tuple(real_rates)
    if len(a)!=len(b) or not a: raise ValueError('Align periods')
    return tuple(_rate((1+_rate(x))*(1+_rate(y))-1) for x,y in zip(a,b))

def break_even_exempt(principal,rates,tax=0,fee=0):
    return settle(principal,rates,tax,fee)['annualized']

def expected_credit_proceeds(promised,recovery,probability):
    p,r,q=(_finite(x,'input') for x in (promised,recovery,probability))
    if not 0<=r<=p or not 0<=q<=1: raise ValueError('Invalid credit scenario')
    return (1-q)*p+q*r

# Brazilian market conventions; all scenarios are hypothetical.
from .chapter04 import di_factor
from numbers import Integral

def business_factor(rate, days):
    if isinstance(days, bool) or not isinstance(days, Integral) or days < 0:
        raise ValueError('Expected nonnegative integer business days')
    return math.exp(days/252*math.log1p(_rate(rate)))

def daily_percent_factor(observations, multiplier=1):
    p = _finite(multiplier, 'multiplier')
    if p < 0: raise ValueError('Negative multiplier')
    logs = []
    for v in observations:
        raw = _finite(v, 'daily percent')/100
        if raw <= -1: raise ValueError('Nonpositive underlying daily factor')
        inc = _finite(raw*p, 'scaled daily increment')
        if inc <= -1: raise ValueError('Nonpositive daily factor')
        logs.append(math.log1p(inc))
    return math.exp(math.fsum(logs))

def zero_coupon_price(face, rate, days):
    face = _finite(face, 'face')
    if face <= 0: raise ValueError('Positive face required')
    return face/business_factor(rate, days)

def compare_126bd(principal=10000, days=126, fixed=.12, di=.12,
                  multiplier=1.05, inflations=(.02,.05)):
    principal = _finite(principal, 'principal')
    if principal <= 0: raise ValueError('Positive principal required')
    fixed_factor = business_factor(fixed, days)
    floating_factor = di_factor([di]*days, multiplier)
    return [dict(product=name, days=days, principal=principal,
                 annual_rate=rate, di_multiplier=p, inflation=pi,
                 gross=principal*f, nominal=f-1,
                 real=real_return(f-1, pi), real_amount=principal*f/(1+pi),
                 nature='SIMULATED')
            for pi in tuple(_rate(x) for x in inflations)
            for name,f,rate,p in [('Fixed',fixed_factor,fixed,None),
                                  ('DI-linked',floating_factor,di,multiplier)]]

SGS_UNITS = {432:'percent/year',11:'percent/day',12:'percent/day',433:'percent/month'}

def audit_sgs_snapshot(csv_path, json_path):
    """Validate a local teaching schema, not authenticity or completeness.
    CSV columns date (ISO date), value (percentage as published).
    JSON: series, unit, start, end, source, url, collected_at, nature.
    """
    import csv, json
    from datetime import date, datetime, timedelta
    from urllib.parse import urlparse, parse_qs
    from pathlib import Path
    m = json.loads(Path(json_path).read_text(encoding='utf-8'))
    s = m['series']
    if type(s) is not int or s not in SGS_UNITS or m['unit'] != SGS_UNITS[s]:
        raise ValueError('Series/unit mismatch')
    start,end = date.fromisoformat(m['start']),date.fromisoformat(m['end'])
    t = datetime.fromisoformat(m['collected_at'].replace('Z','+00:00'))
    if start>end or t.utcoffset()!=timedelta(0) or t.date()<end:
        raise ValueError('Invalid dates or collection timezone')
    u=urlparse(m['url']); q=parse_qs(u.query)
    if (m['source']!='BCB/SGS' or m['nature']!='OBSERVED' or
        u.scheme!='https' or u.netloc!='api.bcb.gov.br' or
        u.path!=f'/dados/serie/bcdata.sgs.{s}/dados' or
        q.get('formato')!=['csv'] or
        q.get('dataInicial')!=[start.strftime('%d/%m/%Y')] or
        q.get('dataFinal')!=[end.strftime('%d/%m/%Y')]):
        raise ValueError('Invalid provenance fields')
    with open(csv_path, newline='', encoding='utf-8') as f:
        rows=[(date.fromisoformat(r['date']),_finite(float(r['value']),'value'))
              for r in csv.DictReader(f)]
    dates=[d for d,v in rows]
    if not dates or dates!=sorted(set(dates)) or dates[0]<start or dates[-1]>end:
        raise ValueError('Empty, duplicate, unordered or out-of-range dates')
    return m,rows

"""Explicit calendars and illustrative DI/SOFR accumulation models.
Rates are decimal, not percent. No official calendar is inferred.
"""
from datetime import date, timedelta
from math import expm1, log1p, fsum
from financial_platform.chapter01 import _finite, _rate, _principal, _positive_result


def _dates(start, end):
    if type(start) is not date or type(end) is not date or end < start:
        raise ValueError('Expected ordered date objects')
    return start, end


def year_fraction(start, end, convention):
    start, end = _dates(start, end)
    days = (end-start).days
    if convention == 'ACT/360': return days/360
    if convention == 'ACT/365F': return days/365
    if convention == '30E/360':
        return (360*(end.year-start.year)+30*(end.month-start.month)
                +min(end.day,30)-min(start.day,30))/360
    raise ValueError('Unknown day-count convention')


def business_dates(start, end, holidays):
    start, end = _dates(start, end)
    if holidays is None: raise ValueError('Explicit holidays required')
    holidays = tuple(holidays)
    if any(type(d) is not date for d in holidays):
        raise ValueError('Holidays must be dates')
    holidays = set(holidays)
    return [d for k in range((end-start).days)
            if (d:=start+timedelta(days=k)).weekday()<5 and d not in holidays]


def dated_value(principal, rate, start, end, convention, *, compound):
    p = _principal(principal)
    t = year_fraction(start,end,convention)
    if compound: return _positive_result(p,t*log1p(_rate(rate)))
    factor = 1+_finite(rate,'simple rate')*t
    if factor<=0: raise ValueError('Nonpositive simple factor')
    return _positive_result(p,log1p(factor-1))


def di_factor(rates, multiplier=1):
    p = _finite(multiplier,'multiplier')
    if p<0: raise ValueError('Negative multiplier')
    logs=[]
    for r in rates:
        inc=p*expm1(log1p(_rate(r))/252)
        if not inc>-1: raise ValueError('Nonpositive daily factor')
        logs.append(log1p(inc))
    return _positive_result(1,fsum(logs))


def dated_di_factor(start,end,holidays,observations,multiplier=1):
    expected=business_dates(start,end,holidays)
    rows=list(observations)
    if [d for d,r in rows]!=expected:
        raise ValueError('Missing, duplicate or unordered DI dates')
    return di_factor((r for d,r in rows),multiplier)


def sofr_factor(start,end,holidays,observations):
    """Simplified in-arrears ACT/360 model, business-day start required.
    Each observed rate covers calendar days until next business day/end.
    No lookback, lockout, observation shift, spread or rounding.
    """
    expected=business_dates(start,end,holidays)
    rows=list(observations)
    if start!=end and (not expected or expected[0]!=start):
        raise ValueError('Start must be an eligible business day')
    if [d for d,r in rows]!=expected:
        raise ValueError('Missing, duplicate or unordered SOFR dates')
    logs=[]
    for (d,r), nxt in zip(rows,expected[1:]+[end]):
        inc=_finite(r,'SOFR annualized simple rate')*(nxt-d).days/360
        if not inc>-1: raise ValueError('Nonpositive accrual factor')
        logs.append(log1p(inc))
    return _positive_result(1,fsum(logs))

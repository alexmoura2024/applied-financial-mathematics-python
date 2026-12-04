"""Rate equivalence: constant decimal effective rates, homogeneous periods.
No regulatory APR/CET calculation or market data is implied.
"""
import csv
import math
from pathlib import Path
from financial_platform.chapter01 import _finite, _principal, _rate, _term, future_value, implied_rate, _positive_result


def _duration(x):
    x = _finite(x, 'duration')
    if x <= 0:
        raise ValueError('Duration must be positive')
    return x


def _frequency(m):
    m = _duration(m)
    if not m.is_integer():
        raise ValueError('Compounding frequency must be a positive integer')
    return int(m)


def _expm1(x):
    try:
        return _rate(math.expm1(x))
    except OverflowError as exc:
        raise ValueError('Rate outside representable range') from exc


def equivalent_rate(rate, source_duration, target_duration):
    return _expm1(math.log1p(_rate(rate)) * (_duration(target_duration)/_duration(source_duration)))


def proportional_rate(rate, source_duration, target_duration):
    return _finite(_finite(rate, 'rate') * (_duration(target_duration)/_duration(source_duration)), 'proportional rate')


def nominal_to_effective(nominal, frequency):
    m = _frequency(frequency)
    return _expm1(m * math.log1p(_rate(_finite(nominal, 'nominal rate')/m)))


def effective_to_nominal(effective, frequency):
    m = _frequency(frequency)
    return _finite(m * _expm1(math.log1p(_rate(effective))/m), 'nominal rate')


def effective_to_force(effective):
    return math.log1p(_rate(effective))


def force_to_effective(force):
    return _expm1(_finite(force, 'force'))


def fractional_values(principal, rate, periods):
    p, i, n = _principal(principal), _rate(rate), _term(periods)
    k = math.floor(n)
    alpha = n-k
    return (future_value(p, i, n), _positive_result(p, k*math.log1p(i) + math.log1p(alpha*i)))


def single_payment_cost(principal, withheld_fee, repayment, periods=1):
    p, f = _principal(principal), _finite(withheld_fee, 'fee')
    if not 0 <= f < p:
        raise ValueError('Fee must lie between zero and principal (exclusive)')
    return implied_rate(p-f, repayment, _duration(periods))


def compare_investments(principal, rate_a, duration_a, rate_b, duration_b, horizon):
    h = _term(horizon)
    return (future_value(principal, rate_a, h/_duration(duration_a)),
            future_value(principal, rate_b, h/_duration(duration_b)))


def export_comparison(principal, destination):
    a,b = compare_investments(principal,.011,1,.135,12,12)
    path = Path(destination); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['alternative','future_value_usd']); w.writerows([('Monthly',a),('Annual',b)])
    return path

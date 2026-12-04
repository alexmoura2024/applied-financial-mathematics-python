"""Constant nonnegative rate, positive principal, whole periods, no interim flows."""
import csv
import math
from pathlib import Path
from financial_platform.chapter01 import _principal, _finite, _term, future_value, implied_rate


def _inputs(principal, rate, periods):
    p, i, n = _principal(principal), _finite(rate, 'rate'), _term(periods)
    if i < 0 or not n.is_integer():
        raise ValueError('Expected a nonnegative rate and whole periods')
    return p, i, int(n)


def accumulated_value(principal, rate, periods, regime='compound'):
    p, i, n = _inputs(principal, rate, periods)
    if regime == 'compound':
        return future_value(p, i, n)
    if regime == 'simple':
        return _finite(p * (1 + i*n), 'accumulated value')
    raise ValueError('Unknown accumulation regime')


def accumulation_table(principal, rate, periods, regime='compound'):
    p, i, n = _inputs(principal, rate, periods)
    if regime not in ('simple', 'compound'):
        raise ValueError('Unknown accumulation regime')
    if n > 100000:
        raise ValueError('Table limited to 100,000 periods')
    rows = []
    previous = p
    for t in range(n+1):
        balance = accumulated_value(p, i, t, regime)
        rows.append((t, balance, balance-previous, balance-p))
        previous = balance
    return rows


def export_table(rows, destination):
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['period','balance','period_interest','total_interest'])
        w.writerows(rows)
    return path


def plot_comparison(principal, rate, periods, destination=None):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 3.5))
    for regime, marker in [('simple','o'),('compound','s')]:
        rows = accumulation_table(principal, rate, periods, regime)
        ax.plot([r[0] for r in rows], [r[1] for r in rows],
                label=regime.title(), marker=marker if periods <= 12 else None)
    ax.set(xlabel='Periods', ylabel='Accumulated value (USD)')
    ax.grid(alpha=.25); ax.legend(); fig.tight_layout()
    if destination:
        path = Path(destination); path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=200)
    return fig, ax

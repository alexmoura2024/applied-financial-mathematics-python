from datetime import date, timedelta
from financial_platform.chapter05 import (
    rank_proposals, export_comparison, plot_comparison)
start = date(2026, 1, 5)
base = dict(face=100000, periods=3, start=start,
            end=start+timedelta(days=90))
A = dict(base, name='A', method='rational_compound',
         rate=.02, fee=900)
B = dict(base, name='B', method='commercial_simple',
         rate=.018, fee=300)
rows = rank_proposals([A, B])
for p in rows:
    print(p['name'], f"${p['net']:,.2f}")
export_comparison(rows, 'comparison_ch05.csv')
fig, ax = plot_comparison(rows, 'comparison_ch05.png')

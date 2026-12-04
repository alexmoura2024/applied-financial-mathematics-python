from financial_platform.chapter06 import (
    deflate_series, export_series, plot_purchasing_power)

revenues = [100000, 108000, 116000]
indices = [100, 105, 112]  # aligned periods
rows = deflate_series(revenues, indices)
for row in rows:
    print(row['period'], f"${row['real']:,.2f}")
export_series(rows, 'real_revenue_ch06.csv')
fig, ax = plot_purchasing_power(rows, 'real_revenue_ch06.png')

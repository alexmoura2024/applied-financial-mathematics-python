from datetime import date
start, end = date(2026, 1, 31), date(2026, 3, 31)
days = (end - start).days
conv = (360*(end.year-start.year)
        + 30*(end.month-start.month)
        + min(end.day, 30)-min(start.day, 30))
C, rate = 100000.0, 0.14
for name, tau in [('ACT/360', days/360),
                  ('ACT/365F', days/365),
                  ('30E/360', conv/360)]:
    print(name, f'USD {C*(1+rate*tau):,.2f}')

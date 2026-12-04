from financial_platform.chapter15 import (
    simulate_npv, summarize, downside_summary,
)

npv = simulate_npv(
    100000, [60000, 60000],
    [[10000**2, .4*10000**2],
     [.4*10000**2, 10000**2]],
    .10, 50000, seed=2026,
)
print('NPV:', summarize(npv))
print('Risk:', downside_summary(npv))

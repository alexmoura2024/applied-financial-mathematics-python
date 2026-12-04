from financial_platform.chapter15 import (
    productive_benchmark, simulate_productive, summarize,
    downside_summary, wilson_interval,
)
import numpy as np
x = simulate_productive(10000, seed=2026)
print('Analytical BRL:', productive_benchmark())
print('Simulation:', summarize(x))
print('Risk:', downside_summary(x))
print('Wilson:', wilson_interval(int(np.sum(x < 0)), len(x)))
print('Alternative correlation:', productive_benchmark(-.5))

from financial_platform.chapter15 import (
    gbm_paths, gbm_moments, summarize,
    antithetic_terminal,
)

paths = gbm_paths(100, .06, .20, 1, 12,
                  20000, seed=2026)
print(summarize(paths[:, -1]))
print('Exact mean and variance:',
      gbm_moments(100, .06, .20, 1))
pairs = antithetic_terminal(
    100, .06, .20, 1, 10000, seed=2026)
print('Antithetic:', summarize(pairs))

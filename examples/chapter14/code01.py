from financial_platform.chapter14 import (
    expected_return, portfolio_volatility, minimum_variance,
    maximum_sharpe)
mu = [.14, .08]
cov = [[.0484, .0044], [.0044, .01]]
for w in ([.5, .5], minimum_variance(cov),
          maximum_sharpe(mu, cov, .03)):
    print(w, expected_return(w, mu),
          portfolio_volatility(w, cov))

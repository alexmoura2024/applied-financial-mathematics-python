from financial_platform.chapter16 import valuation_case, portfolio_case

print('Valuations:', valuation_case(10000,[.10,.10],.15,30,
      [.04,.05],1000,.08,5,.10,.01,[10e6,12e6,14e6],
      60e6,40e6,.12,.06,.25,.03,5e6))
print('Portfolio:', portfolio_case([.14,.08],
      [[.0484,.0044],[.0044,.01]],100000,50000,2026))

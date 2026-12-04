from financial_platform.chapter16 import savings_plan, financing_case, investment_case

print('Savings:', savings_plan(5000, [500]*24, .08, .04))
print('Financing:', financing_case(120000, .01, 24, 1000, 6000))
print('Project:', investment_case(100000, [60000,60000],
      [[1e8,4e7],[4e7,1e8]], .10, 50000, 2026))

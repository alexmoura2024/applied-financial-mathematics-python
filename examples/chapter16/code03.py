# Run from the project root, with PYTHONPATH=.
from financial_platform.chapter16 import brazilian_projects
p = brazilian_projects()
for name, v in p['credit'].items():
    print(name, v['interest'], v['implied_rate'])
print('NPV (BRL):', p['investment']['npv'])
print('Inflation:', p['fixed_income']['inflation'])
print('BRL/share:', p['company']['per_share'])

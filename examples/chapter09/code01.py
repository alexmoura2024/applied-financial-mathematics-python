# Code 9A: NPV from first principles
flows = [-195000, 50000, 55000, 60000, 65000, 105000]
k = 0.12  # effective annual discount rate
parts = [cf/(1+k)**t for t, cf in enumerate(flows)]
npv = sum(parts)
for t, (cf, pv) in enumerate(zip(flows, parts)):
    print(f'Year {t}: cash={cf:,.2f}; PV={pv:,.2f}')
print(f'NPV: ${npv:,.2f}')
assert abs(npv-37083.8302237349) < 0.01

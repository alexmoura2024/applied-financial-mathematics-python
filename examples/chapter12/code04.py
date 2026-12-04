from financial_platform.chapter12 import (
    bond_price, risk_measures, dv01, curve_shock, stress_test)
flows, times, spots = [70,70,1070], [1,2,3], [.09,.10,.11]
print(risk_measures(1000,.07,3,.11))
print('DV01, 500 bonds:', dv01(1000,.07,3,.11,500))
for shocks in ([0,.02,0],[.02]*3):
    print(curve_shock(flows,times,spots,shocks))
print(stress_test(1000,.07,3,.11,.02))

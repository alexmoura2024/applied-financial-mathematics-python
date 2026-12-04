from financial_platform.chapter12 import bootstrap_curve, forward_rate
D = bootstrap_curve(1000, [.04,.05,.06], [1000,1000,1000])
for t,d in enumerate(D,1):
    print(t, d, d**(-1/t)-1)
print('Forward 1 to 2:', forward_rate(*D[:2]))

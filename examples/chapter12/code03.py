# Standalone example: annual effective rates in decimal.
flows, times = [70, 70, 1070], [1, 2, 3]
spots = [.09, .10, .11]
flat = sum(c/(1+.11)**t for c,t in zip(flows,times))
curve = sum(c/(1+s)**t for c,t,s in zip(flows,times,spots))
print(f'Flat: {flat:.2f}; spot: {curve:.2f}')
assert curve > flat

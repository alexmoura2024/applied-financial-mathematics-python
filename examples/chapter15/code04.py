import csv
import numpy as np
import matplotlib.pyplot as plt
from financial_platform.chapter15 import (
    productive_benchmark, convergence_study,
)
b = productive_benchmark()
x = np.random.default_rng(2027).normal(
    b['mean'], b['sd'], 50000)
rows = convergence_study(x)
with open('cap15_convergence.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader(); writer.writerows(rows)
plt.figure(figsize=(6,3.1))
plt.errorbar([r['n'] for r in rows],
             [r['mean'] for r in rows],
             yerr=[1.96*r['standard_error'] for r in rows], fmt='o-')
plt.axhline(b['mean'], linestyle='--', label='Analytical mean')
plt.xscale('log'); plt.xlabel('Replications'); plt.ylabel('NPV (BRL)')
plt.legend(); plt.tight_layout()
plt.savefig('cap15_convergence.png', dpi=160)
plt.savefig('figures/ch15_brazil_convergence.pdf'); plt.close()
print(rows)

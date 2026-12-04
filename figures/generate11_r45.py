from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
out=Path(__file__).parent
n=np.arange(253); d=1.12**(1/252)-1
for p,style,color in [(1,'-','#16324A'),(1.05,'--','#8B641F')]:
    plt.plot(n,100*((1+p*d)**n-1),label=f'{p:.0%} of DI',linestyle=style,color=color)
plt.xlabel('Business days');plt.ylabel('Accumulated return (%)');plt.legend();plt.grid(alpha=.2);plt.tight_layout();plt.savefig(out/'di_accumulation.pdf');plt.close()
y=np.linspace(.06,.22,161);plt.plot(100*y,1000/(1+y));plt.xlabel('Annual market yield (%)');plt.ylabel('Price (monetary units)');plt.grid(alpha=.2);plt.tight_layout();plt.savefig(out/'zero_coupon_market.pdf');plt.close()

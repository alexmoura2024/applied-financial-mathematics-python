from financial_platform.chapter02 import plot_comparison
import matplotlib.pyplot as plt
for p,n in [(10000,36),(40000,5)]:
    fig,_=plot_comparison(p,.02,n,f'figures/accumulation{n}.pdf')
    plt.close(fig)

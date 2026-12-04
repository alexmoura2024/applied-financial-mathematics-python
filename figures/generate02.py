from financial_platform.chapter02 import plot_comparison
import matplotlib.pyplot as plt
for p,n in [(10000,36),(40000,5)]:
    fig,ax=plot_comparison(p,.02,n)
    ax.lines[1].set_linestyle('--')
    ax.lines[0].set_color('#16324A'); ax.lines[1].set_color('#8B641F')
    ax.legend(); fig.savefig(f'figures/accumulation{n}.pdf')
    plt.close(fig)

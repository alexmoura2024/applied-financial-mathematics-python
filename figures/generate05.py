import matplotlib.pyplot as plt
from financial_platform.chapter05 import discounted_value, METHODS
x=range(1,13)
fig,ax=plt.subplots(figsize=(6.3,3.2))
for method,style in zip(METHODS,['-','--','-.',':']):
    ax.plot(x,[discounted_value(10000,.024,n,method) for n in x],style,label=method.replace('_',' ').title())
ax.set(xlabel='Months',ylabel='Present value (USD)');ax.legend(fontsize=8);ax.grid(alpha=.2);fig.tight_layout();fig.savefig('figures/discount_comparison.pdf');plt.close(fig)
fig,ax=plt.subplots(figsize=(6,2.5)); vals=[100000/1.02**3-900,94300]; ax.barh(['A','B'],vals);ax.set(xlabel='Net proceeds (USD)',xlim=(0,110000));
for i,v in enumerate(vals): ax.text(v+1000,i,f'{v:,.2f}',va='center',fontsize=9)
fig.tight_layout();fig.savefig('figures/receivables_proposals.pdf')

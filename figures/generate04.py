import matplotlib.pyplot as plt
from datetime import date
from financial_platform.chapter04 import year_fraction
names=['ACT/360','ACT/365F','30E/360']
values=[100000*.14*year_fraction(date(2026,1,31),date(2026,3,31),n) for n in names]
fig,ax=plt.subplots(figsize=(6.2,3.1)); bars=ax.bar(names,values,color=['#16324a','#086a70','#8b641f']);ax.bar_label(bars,fmt='%.2f',padding=4);ax.set_ylim(0,2700);ax.set_ylabel('Simple interest (USD)');fig.tight_layout();fig.savefig('figures/day_count_comparison.pdf');plt.close(fig)

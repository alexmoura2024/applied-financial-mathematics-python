# Synthetic data only; no network access.
from financial_platform.chapter16 import export_brazilian_dossier
r = export_brazilian_dossier('data/macro_hypothetical.csv',
                            'results_ch16')
print(r['data']['origin'], r['data']['sha256'])
print('CSV and JSON exported together.')

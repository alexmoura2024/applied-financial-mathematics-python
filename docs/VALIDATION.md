# Local validation — EN22-R01

- Baseline: verified EN21-R05 complete package, SHA-256 `f4728b46fb4bfe78a71d94ef98dc7e5fe853bee59a664cb325b02ecefe8692e9`.
- CPython 3.13.5; exact direct dependency versions in `requirements-tested.txt`.
- 784 automated tests passed in 2.73 seconds.
- 48 example scripts and 15 figure-generation scripts completed with exit status zero.
- 16 primary notebooks, 69 code cells, completed with `nbclient` and a fresh Python 3 Jupyter kernel for each notebook.
- The runner used one fresh temporary copy of the companion tree; scripts and notebooks executed sequentially in that copy. It did not prove independence of generated artifacts or external validity of financial assumptions.
- Previously stored notebook outputs were cleared from four notebooks after validation; all cell types and sources are identical to the validated inputs. No notebook code was changed.
- Local execution used hypothetical data. No real Colab runtime, network data collection, fresh dependency installation, or remote GitHub Actions run was certified.
- See `validation-results.csv` for the individual execution statuses. The 27 supplementary notebooks are planned, not included in this snapshot.

## EN22-R04
All 784 regression tests passed; new labs 20–27 executed in separate temporary working directories in fresh kernels (25 code cells). See `en22-r04-notebook-validation.csv`. Earlier CI run 47392974963 passed. Colab and optional network access are not certified.

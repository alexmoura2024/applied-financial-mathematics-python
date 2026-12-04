# Applied Financial Mathematics with Python

Companion materials for the international English edition by Alex Sander de Moura.

This is the EN22-R04 computational development snapshot, based on the EN21-R05 manuscript. It contains the 16 English financial-platform modules, chapter examples, figure-generation scripts, synthetic sample data, 16 primary notebooks, 27 supplementary notebooks, and the automated regression suite. All 27 supplementary laboratories have been adapted from the pinned Brazilian sources and executed locally; primary notebook fidelity review remains pending; see [notebook crosswalk](docs/notebook-crosswalk.csv).

## Quick start

Download the source ZIP and extract it. Open a terminal in the directory containing `financial_platform/` and `requirements.txt`.

```sh
python -m venv .venv
```

Activate the environment (`.venv\Scripts\activate` on Windows Command Prompt; `source .venv/bin/activate` on macOS/Linux), then:

```sh
python -m pip install -r requirements-tested.txt
python -m pytest -q
python tools/validate.py
```

JupyterLab is optional; install `jupyterlab` separately if needed. Alternatively, open the notebooks in an existing Jupyter interface. Run from the project root. For a chapter script, use `python -m examples.chapter02.code01` or add the project root to `PYTHONPATH` before running the script by path. `tools/validate.py` handles the working directory and import path automatically.

## Chapter materials

| Chapter | Topic | Notebook | Examples |
|---|---|---|---|
| 01 | The Time Value of Money | [Notebook](chapter01.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter01.ipynb) | [Scripts](examples/) |
| 02 | Simple and Compound Interest | [Notebook](chapter02.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter02.ipynb) | [Scripts](examples/chapter02/) |
| 03 | Effective Rates and Rate Equivalence | [Notebook](chapter03.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter03.ipynb) | [Scripts](examples/chapter03/) |
| 04 | Financial Calendars and Market Rates | [Notebook](chapter04.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter04.ipynb) | [Scripts](examples/chapter04/) |
| 05 | Discounts and Cash Flow Equivalence | [Notebook](chapter05.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter05.ipynb) | [Scripts](examples/chapter05/) |
| 06 | Inflation, Price Indices, and Real Returns | [Notebook](chapter06.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter06.ipynb) | [Scripts](examples/chapter06/) |
| 07 | Annuities and Perpetuities | [Notebook](chapter07.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter07.ipynb) | [Scripts](examples/chapter07/) |
| 08 | Loan Amortization Systems | [Notebook](chapter08.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter08.ipynb) | [Scripts](examples/chapter08/) |
| 09 | Net Present Value and Investment Analysis | [Notebook](chapter09.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter09.ipynb) | [Scripts](examples/chapter09/) |
| 10 | Internal Rate of Return and Modified IRR | [Notebook](chapter10.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter10.ipynb) | [Scripts](examples/chapter10/) |
| 11 | Fixed Income and Brazilian Market Indicators | [Notebook](chapter11.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter11.ipynb) | [Scripts](examples/chapter11/) |
| 12 | Bond Valuation and Yield Curves | [Notebook](chapter12.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter12.ipynb) | [Scripts](examples/chapter12/) |
| 13 | Equity and Corporate Valuation | [Notebook](chapter13.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter13.ipynb) | [Scripts](examples/chapter13/) |
| 14 | Financial Risk, Scenarios and Sensitivity | [Notebook](chapter14.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter14.ipynb) | [Scripts](examples/chapter14/) |
| 15 | Monte Carlo Simulation | [Notebook](chapter15.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter15.ipynb) | [Scripts](examples/chapter15/) |
| 16 | Integrated Financial Projects | [Notebook](chapter16.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/chapter16.ipynb) | [Scripts](examples/chapter16/) |

## Supplementary laboratories

- [lab01 time value](notebooks/lab01_time_value.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab01_time_value.ipynb)
- [lab02 capitalization](notebooks/lab02_capitalization.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab02_capitalization.ipynb)
- [lab03 bcb data](notebooks/lab03_bcb_data.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab03_bcb_data.ipynb)
- [lab04 equivalent rates](notebooks/lab04_equivalent_rates.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab04_equivalent_rates.ipynb)
- [lab05 calendars di](notebooks/lab05_calendars_di.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab05_calendars_di.ipynb)
- [lab06 receivables discounts](notebooks/lab06_receivables_discounts.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab06_receivables_discounts.ipynb)
- [lab07 inflation real rates](notebooks/lab07_inflation_real_rates.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab07_inflation_real_rates.ipynb)
- [lab08 payment series](notebooks/lab08_payment_series.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab08_payment_series.ipynb)
- [lab09 cash flows pandas](notebooks/lab09_cash_flows_pandas.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab09_cash_flows_pandas.ipynb)

- [lab10 sac price](notebooks/lab10_sac_price.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab10_sac_price.ipynb)
- [lab11 extra amortization cost](notebooks/lab11_extra_amortization_cost.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab11_extra_amortization_cost.ipynb)
- [lab12 npv investments](notebooks/lab12_npv_investments.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab12_npv_investments.ipynb)
- [lab13 npv scenarios](notebooks/lab13_npv_scenarios.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab13_npv_scenarios.ipynb)
- [lab14 irr methods](notebooks/lab14_irr_methods.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab14_irr_methods.ipynb)
- [lab15 mirr decisions](notebooks/lab15_mirr_decisions.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab15_mirr_decisions.ipynb)
- [lab16 bcb indicators](notebooks/lab16_bcb_indicators.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab16_bcb_indicators.ipynb)
- [lab17 fixed income bonds](notebooks/lab17_fixed_income_bonds.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab17_fixed_income_bonds.ipynb)
- [lab18 spot forward curve](notebooks/lab18_spot_forward_curve.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab18_spot_forward_curve.ipynb)
- [lab19 duration convexity](notebooks/lab19_duration_convexity.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab19_duration_convexity.ipynb)

- [lab20 dividends gordon](notebooks/lab20_dividends_gordon.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab20_dividends_gordon.ipynb)
- [lab21 fcff wacc valuation](notebooks/lab21_fcff_wacc_valuation.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab21_fcff_wacc_valuation.ipynb)
- [lab22 portfolio returns](notebooks/lab22_portfolio_returns.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab22_portfolio_returns.ipynb)
- [lab23 var es scenarios](notebooks/lab23_var_es_scenarios.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab23_var_es_scenarios.ipynb)
- [lab24 monte carlo foundations](notebooks/lab24_monte_carlo_foundations.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab24_monte_carlo_foundations.ipynb)
- [lab25 stochastic npv](notebooks/lab25_stochastic_npv.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab25_stochastic_npv.ipynb)
- [lab26 credit investment projects](notebooks/lab26_credit_investment_projects.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab26_credit_investment_projects.ipynb)
- [lab27 data fixed income valuation](notebooks/lab27_data_fixed_income_valuation.ipynb) · [Colab](https://colab.research.google.com/github/alexmoura2024/applied-financial-mathematics-python/blob/main/notebooks/lab27_data_fixed_income_valuation.ipynb)

## Google Colab

The English companion is published on GitHub. In Colab, upload the downloaded source ZIP, extract it into the runtime, and set the working directory to the extracted project root. Install required dependencies only if missing. Run the notebook cells in order. In a fresh Colab runtime, run `!git clone https://github.com/alexmoura2024/applied-financial-mathematics-python.git` followed by `%cd applied-financial-mathematics-python` in a setup cell. Install missing dependencies with `%pip install -r requirements.txt` only if needed. Actual execution in Google Colab has not yet been certified.

## Scope and provenance

- Educational examples are hypothetical unless explicitly identified otherwise; they are not market quotes or personal financial recommendations.
- Brazilian institutional examples preserve their context. The English API is intentionally separate from the Portuguese API.
- The Portuguese companion is maintained at https://github.com/alexmoura2024/matematica-financeira-python. Its `main` commit inspected for the notebook inventory is `660ddd7c9f18ec2e55124dd99f5f9c16122ff771`.
- `requirements-tested.txt` records the exact direct dependency versions tested locally, not a complete transitive lockfile. GitHub Actions runs for EN22-R02 and EN22-R03 completed successfully; EN22-R04 is subject to its own CI run.
- The manuscript and private editorial reports are intentionally excluded from this companion repository.

## Copyright

Copyright Alex Sander de Moura. Distribution and reuse licensing remain to be defined by the rights holder. Public availability does not imply unrestricted permission to redistribute.

## Local validation status

The EN22-R01 snapshot passed 784 automated tests, 48 example scripts, 15 figure-generation scripts, and 16 primary notebooks (69 code cells). See [validation notes](docs/VALIDATION.md) and [execution results](docs/validation-results.csv). This is a local development snapshot, not a release certification.


EN22-R03: 784 regression tests passed locally; supplementary labs 10–19 ran in fresh Jupyter kernels (23 code cells). The manuscript links to the repository and primary notebooks using QR codes. Live BCB retrieval and real Colab execution remain unverified.

EN22-R04: eight supplementary labs 20–27 ran in independent fresh Jupyter kernels (25 code cells); all 784 regression tests passed. Lab 27 retains its distinct source synthetic series without replacing the English sample dataset. The 43 current notebooks are now present. Offline execution only; primary fidelity, optional BCB network retrieval, Colab and print QR checks remain pending.

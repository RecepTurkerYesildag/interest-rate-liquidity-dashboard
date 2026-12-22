# Interest Rate Shock & Liquidity Gap Dashboard

A simple banking risk dashboard built with Python, SQL (SQLite), Pandas and
Streamlit. It compares interest rate exposure and contractual liquidity gaps
using an illustrative bank balance sheet.

## What it does

- Aggregates bank positions and cash flows into time buckets using SQL.
- Simulates an interest rate shock from -500 to +500 basis points.
- Estimates the annualized change in net interest income (NII).
- Calculates liquidity gaps, cumulative cash balances and funding shortfalls.
- Allows the user to adjust the opening cash buffer and export CSV results.

## Run locally

Requires Python 3.10 or newer. SQLite is included in Python.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Financial methodology

Amounts are in millions of Turkish lira (TRY).

### Interest rate risk

The 12-month repricing gap is rate-sensitive assets minus rate-sensitive
liabilities. A rate-sensitive position reprices within 365 days.

- Gap = 600 − 800 = −200 M TRY
- Shock = +200 basis points = +0.02
- Annualized change in NII = −200 × 0.02 = −4 M TRY

A negative gap means the bank's modeled liabilities reprice more than its assets
within the selected one-year window, so an upward rate shock reduces the
estimated net interest income.

### Liquidity risk

Liquidity gap = contractual cash inflows − contractual cash outflows.

| Maturity | Inflow | Outflow | Gap | Cumulative gap |
| --- | ---: | ---: | ---: | ---: |
| 0–30 days | 100 | 180 | -80 | -80 |
| 31–90 days | 150 | 200 | -50 | -130 |
| 91–180 days | 250 | 150 | 100 | -30 |
| 181–365 days | 350 | 300 | 50 | 20 |

Cash balance = opening cash buffer + cumulative gap. With an initial
100 M TRY cash buffer, the lowest modeled bucket-end balance is -30 M TRY,
indicating a peak funding shortfall of 30 M TRY even though the year-end
cumulative gap is positive.

### SQL

The SQLite database is initialized in memory from `database.sql`. SQL uses
`CASE WHEN`, `SUM`, `GROUP BY` and `ORDER BY` to aggregate the sample
positions and cash flows.

Repricing dates are distinct from contractual cash-flow dates: a floating-rate
loan can reset its interest rate before principal is repaid.

## Assumptions

- Synthetic sample schedules, not a complete accounting balance sheet.
- The interest shock is parallel and applied immediately and fully to all
  positions repricing within one year. The NII impact is annualized, not
  timing-adjusted or a forecast.
- Liquidity analysis uses contractual principal flows at bucket endpoints.
  No additional funding, behavioral runoff, intra-bucket timing, interest cash
  flows, credit losses, operating costs or hedging are modeled.
- Educational demonstration, not a regulatory liquidity measure.

## Files

- `app.py` — Streamlit dashboard
- `calculations.py` — SQL queries and financial formulas
- `database.sql` — sample bank schedules
- `test_calculations.py` — calculation tests
- `requirements.txt` — dependencies

Run tests:

```bash
python -m unittest -v
```

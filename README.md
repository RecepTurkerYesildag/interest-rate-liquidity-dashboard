# Interest Rate Shock & Liquidity Gap Dashboard

Two questions about one sample bank: what happens to net interest income if rates
move, and when does it run short of cash? Built with SQLite, Pandas and Streamlit.

## Why I built this

My background in financial risk made me want to see both risks side by side,
because a year-end total can look fine while an earlier period does not.

## What the sample data shows

**Rates.** Within one year, 600 M TRY of assets and 800 M TRY of liabilities
reprice. A +200 bp shock changes annual net interest income by (600 − 800) × 0.02 =
−4 M TRY.

**Liquidity.** The 12-month cumulative gap is +20 M TRY, yet it reaches −130 M TRY
by day 90. With a 100 M TRY cash buffer the bank is still 30 M TRY short.

Repricing dates and cash-flow dates are kept in separate tables: a floating-rate
loan can reset long before it is repaid.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Simplifications

Parallel and immediate rate shock, contractual principal flows only, no deposit
runoff, hedging or new funding. The data is synthetic and this is not a regulatory
liquidity measure.

Tests: `python -m unittest -v`

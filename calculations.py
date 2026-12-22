"""Load sample SQL data and calculate basic bank risk indicators."""

import sqlite3
from pathlib import Path

import pandas as pd

REPRICING_QUERY = """
SELECT
    CASE WHEN repricing_days <= 30 THEN '0-30 days'
         WHEN repricing_days <= 90 THEN '31-90 days'
         WHEN repricing_days <= 180 THEN '91-180 days'
         WHEN repricing_days <= 365 THEN '181-365 days'
         ELSE 'Over 365 days' END AS Bucket,
    SUM(CASE WHEN side = 'Asset' THEN amount ELSE 0 END) AS Assets,
    SUM(CASE WHEN side = 'Liability' THEN amount ELSE 0 END) AS Liabilities
FROM repricing_positions
GROUP BY Bucket
ORDER BY MIN(repricing_days);
"""

LIQUIDITY_QUERY = """
SELECT
    CASE WHEN maturity_days <= 30 THEN '0-30 days'
         WHEN maturity_days <= 90 THEN '31-90 days'
         WHEN maturity_days <= 180 THEN '91-180 days'
         WHEN maturity_days <= 365 THEN '181-365 days'
         ELSE 'Over 365 days' END AS Bucket,
    SUM(CASE WHEN direction = 'Inflow' THEN amount ELSE 0 END) AS Inflows,
    SUM(CASE WHEN direction = 'Outflow' THEN amount ELSE 0 END) AS Outflows
FROM liquidity_cashflows
WHERE maturity_days <= 365
GROUP BY Bucket
ORDER BY MIN(maturity_days);
"""


def load_data():
    """Create a temporary SQLite database from the sample SQL file."""
    sql_file = Path(__file__).with_name("database.sql")
    with sqlite3.connect(":memory:") as connection:
        connection.executescript(sql_file.read_text(encoding="utf-8"))
        repricing = pd.read_sql_query(REPRICING_QUERY, connection)
        liquidity = pd.read_sql_query(LIQUIDITY_QUERY, connection)
    connection.close()
    return repricing, liquidity


def interest_rate_gap(assets, liabilities, shock_bps):
    """Annualized full-repricing estimate; amount in million TRY."""
    gap = assets - liabilities
    change_nii = gap * shock_bps / 10000
    return gap, change_nii


def liquidity_gaps(cashflows, opening_buffer=0):
    """Contractual cash flows and running cash balance over one year."""
    result = cashflows.copy()
    result["Liquidity gap"] = result["Inflows"] - result["Outflows"]
    result["Cumulative gap"] = result["Liquidity gap"].cumsum()
    result["Cash balance"] = opening_buffer + result["Cumulative gap"]
    return result

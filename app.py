import altair as alt
import streamlit as st

from calculations import (
    REPRICING_QUERY, LIQUIDITY_QUERY, load_data,
    interest_rate_gap, liquidity_gaps,
)

def comparison_chart(data, metrics, axis_title, line=False):
    # Preserve chronological bucket order, not alphabetical order.
    chart_data = data.melt(id_vars="Bucket", value_vars=metrics,
                           var_name="Metric", value_name="Amount")
    chart = alt.Chart(chart_data).encode(
        x=alt.X("Bucket:N", sort=data["Bucket"].tolist(), title=axis_title),
        y=alt.Y("Amount:Q", title="Million TRY"),
        color="Metric:N",
        tooltip=["Bucket:N", "Metric:N", "Amount:Q"],
    )
    if line:
        chart = chart.mark_line(point=True)
    else:
        chart = chart.mark_bar().encode(xOffset="Metric:N")
    st.altair_chart(chart, width="stretch")


st.set_page_config(page_title="Interest Rate & Liquidity Dashboard", layout="wide")
st.title("Interest Rate Shock & Liquidity Gap Dashboard")
st.caption("Illustrative bank balance sheet · All amounts in million TRY")

with st.sidebar:
    st.header("Scenario assumptions")
    shock = st.slider("Interest rate shock (basis points)", -500, 500, 200, 50)
    buffer = st.number_input("Opening cash buffer (M TRY)", 0.0, 1000.0, 100.0, 10.0)
    st.caption("100 basis points = 1 percentage point.")

repricing, cashflows = load_data()
within_year = repricing[repricing["Bucket"] != "Over 365 days"]
assets = within_year["Assets"].sum()
liabilities = within_year["Liabilities"].sum()
gap, change_nii = interest_rate_gap(assets, liabilities, shock)
repricing["Repricing gap"] = repricing["Assets"] - repricing["Liabilities"]

st.header("1. Interest rate risk")
st.caption("Rate-sensitive balances repricing within the next 12 months.")
a, b, c, d = st.columns(4)
a.metric("Rate-sensitive assets", f"{assets:,.0f} M TRY")
b.metric("Rate-sensitive liabilities", f"{liabilities:,.0f} M TRY")
c.metric("Interest rate gap", f"{gap:,.0f} M TRY")
d.metric("Annualized change in NII", f"{change_nii:+,.2f} M TRY")
st.dataframe(repricing, hide_index=True, width="stretch")
comparison_chart(repricing, ["Assets", "Liabilities"], "Next repricing")
st.caption("Change in NII = (rate-sensitive assets − liabilities) × shock / 10,000. "
           "Assumes full and immediate repricing for one year; not a timing-adjusted forecast.")

st.header("2. Liquidity risk")
liquidity = liquidity_gaps(cashflows, buffer)
minimum = min(buffer, liquidity["Cash balance"].min())
shortfall = max(0, -minimum)
a, b, c = st.columns(3)
a.metric("12-month cumulative gap", f"{liquidity['Cumulative gap'].iloc[-1]:+,.0f} M TRY")
b.metric("Lowest cash balance", f"{minimum:,.0f} M TRY")
c.metric("Peak funding shortfall", f"{shortfall:,.0f} M TRY")
if shortfall > 0:
    st.warning("Contractual outflows exceed available cash in at least one maturity bucket.")
else:
    st.success("The assumed cash buffer covers all modeled bucket-end cash flows.")

st.dataframe(liquidity, hide_index=True, width="stretch")
comparison_chart(liquidity, ["Inflows", "Outflows"], "Contractual maturity")
comparison_chart(liquidity, ["Cumulative gap", "Cash balance"], "Contractual maturity", line=True)
st.download_button("Download liquidity analysis (CSV)",
                   liquidity.to_csv(index=False), "liquidity_analysis.csv", "text/csv")

with st.expander("SQL queries and methodology"):
    st.markdown("The database stores separate repricing and contractual cash-flow schedules. "
                "SQL CASE, SUM and GROUP BY aggregate the balances into maturity buckets.")
    st.code(REPRICING_QUERY, language="sql")
    st.code(LIQUIDITY_QUERY, language="sql")
    st.markdown("**Liquidity gap** = inflows − outflows. "
                "**Cash balance** = opening cash buffer + cumulative liquidity gap.")

st.caption("Educational simulation using synthetic balances. Excludes behavioral deposit runoff, "
           "credit losses, operating costs, hedging, new funding, and intra-bucket timing. "
           "The two sample schedules are illustrative risk views, not a complete accounting balance sheet.")

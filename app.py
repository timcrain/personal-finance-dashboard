'''
Execute via:
>> streamlit run app.py &

Restore requirments via:
>> python3 -m venv .venv
>> source .venv/bin/activate
>> pip install -r requirements.txt
'''
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

@st.cache_data
def download_prices(tickers, period):
    return yf.download(list(tickers), period=period, auto_adjust=True)

#
# Value History Method
#
def value_history(tickers, period, subheader, normalized = False):

    if tickers:
        prices = download_prices(tuple(tickers), period)
        if prices.empty or "Close" not in prices:
            st.warning(f"No price data found for {subheader}.")
            return pd.DataFrame()

        data = prices["Close"]
        
        if isinstance(data, pd.Series):
            data = data.to_frame(name=tickers[0])

        # Drop columns that failed entirely
        data = data.dropna(axis=1, how="all")
        if data.empty:
            st.warning(f"No price data found for {subheader}.")
            return pd.DataFrame()

        # Fill calendar mismatches, especially BTC-USD vs weekday-only tickers
        data = data.ffill().bfill()

        if normalized:
            data = data / data.iloc[0] * 100

        st.subheader(subheader)
        fig = px.line(data, x=data.index, y=data.columns)
        st.plotly_chart(fig, width='stretch')

    else:
        st.warning("Enter at least one ticker.")
        data = pd.DataFrame()
    
    return data

#
# Calculate comparable values
#
def compare_values(tickers, data, label):
    if tickers:
        if data.empty:
            st.warning(f"No return data available for {label}.")
            return pd.DataFrame()

        returns = data.pct_change().dropna()
        total_returns = (data.iloc[-1] / data.iloc[0] - 1).sort_values(ascending=False)

        st.subheader(label + " Total Return")
        st.dataframe(
            total_returns.rename(label + " Total Return").map(lambda x: f"{x:.2%}")
        )

        st.subheader(label + " Daily Return Summary")
        summary = pd.DataFrame({
            "Average Daily Return": returns.mean(),
            "Daily Volatility": returns.std(),
            "Best Day": returns.max(),
            "Worst Day": returns.min(),
        })
        st.dataframe(summary.map(lambda x: f"{x:.2%}"))
    else:
        st.warning("Enter at least one ticker.")
        returns = pd.DataFrame()

    return returns

#
# portfolio loader
#
def load_portfolio(filename="portfolio.csv"):
    try:
        portfolio = pd.read_csv(filename)
        required_columns = {
            "account",
            "ticker",
            "shares",
            "cost_basis_per_share",
            "asset_class",
            "notes",
        }

        missing = required_columns - set(portfolio.columns)
        if missing:
            st.error(f"portfolio.csv is missing columns: {missing}")
            return pd.DataFrame()

        portfolio["ticker"] = portfolio["ticker"].str.upper().str.strip()
        portfolio["shares"] = pd.to_numeric(portfolio["shares"], errors="coerce")
        portfolio["cost_basis_per_share"] = pd.to_numeric(
            portfolio["cost_basis_per_share"], errors="coerce"
        )

        return portfolio.dropna(subset=["ticker", "shares", "cost_basis_per_share"])

    except FileNotFoundError:
        st.warning("No portfolio.csv found yet.")
        return pd.DataFrame()

#
# Main Function
#
def main():

    st.set_page_config(page_title="Personal Finance Dashboard", layout="wide")

    st.title("Personal Finance Dashboard")

    # indices history
    indices_tickers = "SPY, QQQ, DIA, IWM"
    indices_input   = st.text_input("Indices", indices_tickers)

    itickers = [t.strip().upper() for t in indices_input.split(",") if t.strip()]

    # Risk/macro signals
    macro_tickers = "TLT, GLD, USO, ^VIX, BTC-USD"
    macro_input   = st.text_input("Macro/Risk", macro_tickers)
    mtickers = [t.strip().upper() for t in macro_input.split(",") if t.strip()]

    # comparable companies' history
    comp_tickers = "LUNR, FLY, RDW, YSS, RKLB, ASTS, VOYG"
    comp_input   = st.text_input("Comp Tickers", comp_tickers)
    ctickers = [t.strip().upper() for t in comp_input.split(",") if t.strip()]
    
    # comparison period
    period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=1)

    # create strip charts
    idata = value_history(itickers, period, "Indices", True)
    mdata = value_history(mtickers, period, "Macro/Risk", True)
    cdata = value_history(ctickers, period, "Comps")
    
    # calculate comparable value change
    compare_values(ctickers, cdata, "Comp")

    st.header("Portfolio")

    portfolio = load_portfolio()

    if not portfolio.empty:
        portfolio_tickers = portfolio.loc[
            portfolio["ticker"] != "USD", "ticker"
        ].unique().tolist()

        if portfolio_tickers:
            latest_price_data = download_prices(tuple(portfolio_tickers), "5d")
        else:
            latest_price_data = pd.DataFrame()

        if latest_price_data.empty or "Close" not in latest_price_data:
            latest_prices = pd.DataFrame()
        else:
            latest_prices = latest_price_data["Close"]

        if isinstance(latest_prices, pd.Series):
            latest_prices = latest_prices.to_frame(name=portfolio_tickers[0])

        if latest_prices.empty:
            current_prices = pd.Series(dtype="float64")
        else:
            current_prices = latest_prices.ffill().iloc[-1]

        portfolio["current_price"] = portfolio["ticker"].map(current_prices)
        portfolio.loc[portfolio["ticker"] == "USD", "current_price"] = 1.0

        portfolio["cost_basis"] = (
            portfolio["shares"] * portfolio["cost_basis_per_share"]
        )
        portfolio["market_value"] = portfolio["shares"] * portfolio["current_price"]
        portfolio["gain_loss"] = portfolio["market_value"] - portfolio["cost_basis"]
        portfolio["gain_loss_pct"] = portfolio["gain_loss"] / portfolio["cost_basis"]

        total_market_value = portfolio["market_value"].sum()
        total_cost_basis = portfolio["cost_basis"].sum()
        total_gain_loss = portfolio["gain_loss"].sum()

        col1, col2, col3 = st.columns(3)

        col1.metric(
        "Portfolio Value",
        f"${total_market_value:,.0f}"
        )

        col2.metric(
            "Cost Basis",
            f"${total_cost_basis:,.0f}"
        )

        col3.metric(
            "Gain / Loss",
            f"${total_gain_loss:,.0f}",
            f"{100*total_gain_loss/total_cost_basis:.1f}%"
        )

        st.subheader("Holdings")
        portfolio_display = portfolio.sort_values(
            by="market_value",
            ascending=False
        )

        st.dataframe(
            portfolio_display[[
                "account",
                "ticker",
                "shares",
                "cost_basis_per_share",
                "current_price",
                "cost_basis",
                "market_value",
                "gain_loss",
                "gain_loss_pct",
                "asset_class",
                "notes",
            ]]
        )

        st.subheader("Allocation by Ticker")
        allocation = (
            portfolio.groupby("ticker")["market_value"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )

        fig = px.pie(
            allocation,
            names="ticker",
            values="market_value",
            title="Portfolio Allocation by Ticker",
        )
        st.plotly_chart(fig, width='stretch')
        fig.update_traces(textposition="inside")
        fig.update_layout(showlegend=True)

        st.subheader("Allocation by Asset Class")
        asset_allocation = (
            portfolio.groupby("asset_class")["market_value"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )

        st.dataframe(asset_allocation)
    else:
        st.info("Create portfolio.csv to enable portfolio tracking.")

if __name__ == "__main__":
    main()

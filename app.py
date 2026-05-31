import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Personal Finance Dashboard", layout="wide")

st.title("Personal Finance Dashboard")

#default_tickers = "LUNR, SPY, QQQ, AAPL, MSFT"
default_tickers = "LUNR, FLY, QQQ, RDW, FLY, YSS, RKLB, ASTS"
tickers_input = st.text_input("Tickers", default_tickers)
period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)

tickers = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]

if tickers:
    data = yf.download(tickers, period=period, auto_adjust=True)["Close"]

    if isinstance(data, pd.Series):
        data = data.to_frame(name=tickers[0])

    st.subheader("Price History")
    fig = px.line(data, x=data.index, y=data.columns)
    st.plotly_chart(fig, use_container_width=True)

    returns = data.pct_change().dropna()
    total_returns = (data.iloc[-1] / data.iloc[0] - 1).sort_values(ascending=False)

    st.subheader("Total Return")
    st.dataframe(
        total_returns.rename("Total Return").map(lambda x: f"{x:.2%}")
    )

    st.subheader("Daily Return Summary")
    summary = pd.DataFrame({
        "Average Daily Return": returns.mean(),
        "Daily Volatility": returns.std(),
        "Best Day": returns.max(),
        "Worst Day": returns.min(),
    })
    st.dataframe(summary.map(lambda x: f"{x:.2%}"))
else:
    st.warning("Enter at least one ticker.")
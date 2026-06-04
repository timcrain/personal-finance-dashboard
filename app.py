'''
Execute via:
>> streamlit run app.py &
'''
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

#
# Value History Method
#
def value_history(tickers, period, subheader, normalized = False):

    if tickers:
        data = yf.download(tickers, period=period, auto_adjust=True)["Close"]
        
        if isinstance(data, pd.Series):
            data = data.to_frame(name=tickers[0])

        # Drop columns that failed entirely
        data = data.dropna(axis=1, how="all")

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

if __name__ == "__main__":
    main()
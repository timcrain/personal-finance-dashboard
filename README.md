# Personal Finance Dashboard

A local Streamlit dashboard for tracking market data, comparison tickers, and a simple portfolio stored in CSV form.

The app currently shows:

- Normalized index history for common market ETFs.
- Macro/risk ticker history.
- Comparable company price history and return summaries.
- Portfolio value, cost basis, gain/loss, holdings, and allocation summaries.

Market data is fetched with `yfinance`, so the app requires an internet connection when it runs.

## Run Locally

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the Streamlit app:

```bash
streamlit run app.py
```

## Portfolio Data

The app reads portfolio data from `portfolio.csv` in the project root.

Expected columns:

| Column | Description |
| --- | --- |
| `account` | Account or bucket name, such as `Brokerage`, `IRA`, or `Cash`. |
| `ticker` | Market ticker symbol. Use `USD` for cash. |
| `shares` | Number of shares or cash units held. |
| `cost_basis_per_share` | Original cost per share or `1.00` for cash. |
| `asset_class` | Asset grouping, such as `Equity`, `ETF`, or `Cash`. |
| `notes` | Optional notes for the holding. |

See `portfolio_sample.csv` for fake example holdings.

## Sensitive Data

Real portfolio data can be sensitive. Keep actual financial holdings local and avoid committing them to git.

One safe workflow is to use `portfolio_sample.csv` as a template, then maintain a private local CSV for real holdings. If you do keep using `portfolio.csv`, review changes carefully before committing.

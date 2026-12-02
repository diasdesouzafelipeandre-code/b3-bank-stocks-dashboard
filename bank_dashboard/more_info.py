import yfinance as yf

from bank_dashboard.charts import extract_data_closer


def extract_more_info(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    data = extract_data_closer(ticker)
    info = ticker.info
    market_cap = info.get("marketCap")

    return {
        "ticker": ticker.ticker,
        "name": info.get("longName") or "N/A",
        "sector": info.get("sector") or "N/A",
        "industry": info.get("industry") or "N/A",
        "country": info.get("country") or "N/A",
        "market_cap": int(market_cap) if market_cap is not None else "N/A",
        "lowest_in_3mo": float(min(data)) if data else "N/A",
        "highest_in_3mo": float(max(data)) if data else "N/A",
        "total_variation_in_3mo": (
            round((data[-1] - data[0]) / data[0] * 100, 2)
            if data and data[0] != 0
            else "N/A"
        ),
    }

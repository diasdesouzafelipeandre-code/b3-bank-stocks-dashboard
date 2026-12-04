import yfinance as yf

from bank_dashboard.charts import extract_data_close


def extract_more_info(ticker_symbol, period="3mo"):
    ticker = yf.Ticker(ticker_symbol)
    data = extract_data_close(ticker, period)
    info = ticker.info
    market_cap = info.get("marketCap")

    return {
        "ticker": ticker.ticker,
        "name": info.get("longName") or "N/A",
        "sector": info.get("sector") or "N/A",
        "industry": info.get("industry") or "N/A",
        "country": info.get("country") or "N/A",
        "market_cap": int(market_cap) if market_cap is not None else "N/A",
        "lowest_in_period": float(min(data)) if data else "N/A",
        "highest_in_period": float(max(data)) if data else "N/A",
        "total_variation_in_period": (
            round((data[-1] - data[0]) / data[0] * 100, 2)
            if data and data[0] != 0
            else "N/A"
        ),
    }

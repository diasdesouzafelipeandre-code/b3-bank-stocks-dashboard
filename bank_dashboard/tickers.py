import yfinance as yf


TICKER_SYMBOLS = (
    "ITUB3.SA",
    "BBDC3.SA",
    "BBAS3.SA",
    "BPAC11.SA",
    "SANB11.SA",
    "BRSR6.SA",
    "ABCB4.SA",
    "BMGB4.SA",
    "PINE4.SA",
)

TICKERS = tuple(yf.Ticker(symbol) for symbol in TICKER_SYMBOLS)

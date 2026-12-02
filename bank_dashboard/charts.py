from io import BytesIO

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


def extract_data_closer(ticker):
    data = ticker.history(period="3mo")
    return data["Close"].tolist()


def graphic_closer(ticker):
    close_list = extract_data_closer(ticker)
    figure = Figure()
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    axis.plot(close_list)
    axis.set_title(f"Close Prices for {ticker.ticker} in a period of 3 months")
    axis.set_xlabel("Days")
    axis.set_ylabel("Close Price")

    image = BytesIO()
    figure.savefig(image, format="png", bbox_inches="tight")
    return image.getvalue()

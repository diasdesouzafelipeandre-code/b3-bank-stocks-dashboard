from io import BytesIO

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


def extract_data_close(ticker, period="3mo"):
    data = ticker.history(period=period)
    return data["Close"].tolist()


def graphic_close(ticker, period="3mo"):
    close_list = extract_data_close(ticker, period)
    figure = Figure()
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    axis.plot(close_list)
    axis.set_title(f"Close Prices for {ticker.ticker} in a period of {period}")
    axis.set_xlabel("Days")
    axis.set_ylabel("Close Price")

    image = BytesIO()
    figure.savefig(image, format="png", bbox_inches="tight")
    return image.getvalue()

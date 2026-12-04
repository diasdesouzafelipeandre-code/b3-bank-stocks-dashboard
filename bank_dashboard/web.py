import base64
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qs,unquote, urlsplit

from requests import request

from bank_dashboard.charts import graphic_close
from bank_dashboard.more_info import extract_more_info
from bank_dashboard.tickers import TICKERS, TICKER_SYMBOLS


PACKAGE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = PACKAGE_DIR / "templates" / "index.html"
STYLESHEET_PATH = PACKAGE_DIR / "static" / "style.css"
SCRIPT_PATH = PACKAGE_DIR / "static" / "modal.js"
PERIOD_LABELS = {
    "1mo": ("1 mês", "1 month"),
    "3mo": ("3 meses", "3 months"),
    "6mo": ("6 meses", "6 months"),
    "1y": ("1 ano", "1 year"),
    "5y": ("5 anos", "5 years"),
    "max": ("Todo o histórico", "maximum available history"),
}


def build_dashboard_html(period="3mo"):
    if period not in PERIOD_LABELS:
        raise ValueError(f"Invalid period: {period}")

    cards = []
    for ticker in TICKERS:
        symbol = escape(ticker.ticker)
        image = base64.b64encode(graphic_close(ticker, period)).decode("ascii")
        cards.append(
            f'<button class="card ticker-card" type="button" '
            f'data-ticker="{symbol}" aria-haspopup="dialog">'
            f'<h2>{symbol}</h2>'
            f'<img src="data:image/png;base64,{image}" '
            f'alt="Closing price chart for {symbol}">'
            '<span class="card-hint">Click to view more information</span>'
            "</button>"
        )

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    period_options = "".join(
        f'<option value="{value}"{" selected" if value == period else ""}>'
        f"{labels[0]}</option>"
        for value, labels in PERIOD_LABELS.items()
    )
    return (
        template.replace("{{ ticker_cards }}", "".join(cards))
        .replace("{{ period_options }}", period_options)
        .replace("{period}", PERIOD_LABELS[period][1])
    )


class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        path = request.path
        if path in ("/", "/index.html"):
            period = parse_qs(request.query).get("period", ["3mo"])[0]
            if period not in PERIOD_LABELS:
                self.send_error(400, f"Invalid period: {period}")
                return
            content = build_dashboard_html(period).encode("utf-8")
            content_type = "text/html; charset=utf-8"
        elif path == "/static/style.css":
            content = STYLESHEET_PATH.read_bytes()
            content_type = "text/css; charset=utf-8"
        elif path == "/static/modal.js":
            content = SCRIPT_PATH.read_bytes()
            content_type = "text/javascript; charset=utf-8"
        elif path.startswith("/api/tickers/"):
            symbol = unquote(path.removeprefix("/api/tickers/"))
            if symbol not in TICKER_SYMBOLS:
                self.send_error(404, f"Unknown ticker: {symbol}")
                return
            period = parse_qs(request.query).get("period", ["3mo"])[0]
            if period not in PERIOD_LABELS:
                self.send_error(400, f"Invalid period: {period}")
                return
            content = json.dumps(
                extract_more_info(symbol, period), ensure_ascii=False
            ).encode("utf-8")
            content_type = "application/json; charset=utf-8"
        else:
            self.send_error(404, f"Unsupported path: {path}")
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def main():
    address = ("127.0.0.1", 8000)
    server = ThreadingHTTPServer(address, DashboardHandler)
    print(f"Dashboard available at http://{address[0]}:{address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()

import base64
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bank_dashboard.charts import graphic_closer
from bank_dashboard.more_info import extract_more_info
from bank_dashboard.tickers import TICKERS, TICKER_SYMBOLS


PACKAGE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = PACKAGE_DIR / "templates" / "index.html"
STYLESHEET_PATH = PACKAGE_DIR / "static" / "style.css"
SCRIPT_PATH = PACKAGE_DIR / "static" / "modal.js"


def build_dashboard_html():
    cards = []
    for ticker in TICKERS:
        symbol = escape(ticker.ticker)
        image = base64.b64encode(graphic_closer(ticker)).decode("ascii")
        cards.append(
            f'<button class="card ticker-card" type="button" '
            f'data-ticker="{symbol}" aria-haspopup="dialog">'
            f'<h2>{symbol}</h2>'
            f'<img src="data:image/png;base64,{image}" '
            f'alt="Gráfico de preços de fechamento de {symbol}">'
            '<span class="card-hint">Clique para ver mais informações</span>'
            "</button>"
        )

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    return template.replace("{{ ticker_cards }}", "".join(cards))


class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            content = build_dashboard_html().encode("utf-8")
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
            content = json.dumps(
                extract_more_info(symbol), ensure_ascii=False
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
    print(f"Dashboard disponível em http://{address[0]}:{address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()

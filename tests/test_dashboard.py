import json
import threading
import unittest
from unittest.mock import Mock, patch
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

import pandas as pd

from bank_dashboard import charts, more_info, web
from bank_dashboard.tickers import TICKERS


class DashboardTests(unittest.TestCase):
    def test_graphic_closer_returns_png(self):
        ticker = Mock()
        ticker.ticker = "ITUB3.SA"
        ticker.history.return_value = pd.DataFrame({"Close": [10.0, 12.5]})

        image = charts.graphic_closer(ticker)

        ticker.history.assert_called_once_with(period="3mo")
        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_dashboard_contains_a_chart_for_each_ticker(self):
        with patch.object(web, "graphic_closer", return_value=b"chart"):
            page = web.build_dashboard_html()

        self.assertEqual(page.count('class="card ticker-card"'), len(TICKERS))
        self.assertEqual(page.count("<img "), len(TICKERS))
        self.assertIn('<dialog class="modal"', page)
        self.assertIn('/static/modal.js', page)
        for ticker in TICKERS:
            self.assertIn(ticker.ticker, page)

    def test_extract_more_info_returns_market_and_price_values(self):
        ticker = Mock()
        ticker.ticker = "ITUB3.SA"
        ticker.info = {
            "longName": "Itaú Unibanco",
            "sector": "Financial Services",
            "industry": "Banks",
            "country": "Brazil",
            "marketCap": 123456,
        }

        with (
            patch.object(more_info.yf, "Ticker", return_value=ticker),
            patch.object(more_info, "extract_data_closer", return_value=[10, 15]),
        ):
            info = more_info.extract_more_info("ITUB3.SA")

        self.assertEqual(info["name"], "Itaú Unibanco")
        self.assertEqual(info["market_cap"], 123456)
        self.assertEqual(info["lowest_in_3mo"], 10.0)
        self.assertEqual(info["highest_in_3mo"], 15.0)
        self.assertEqual(info["total_variation_in_3mo"], 50.0)


class DashboardApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), web.DashboardHandler)
        cls.server_thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True,
        )
        cls.server_thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join()

    def test_ticker_api_returns_json_details(self):
        details = {"ticker": "ITUB3.SA", "name": "Itaú Unibanco"}
        with patch.object(web, "extract_more_info", return_value=details):
            with urlopen(f"{self.base_url}/api/tickers/ITUB3.SA") as response:
                body = json.loads(response.read().decode("utf-8"))

        self.assertEqual(body, details)

    def test_ticker_api_rejects_unknown_symbols(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(f"{self.base_url}/api/tickers/UNKNOWN.SA")

        self.assertEqual(error.exception.code, 404)
        error.exception.close()


if __name__ == "__main__":
    unittest.main()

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
    def test_graphic_close_returns_png(self):
        ticker = Mock()
        ticker.ticker = "ITUB3.SA"
        ticker.history.return_value = pd.DataFrame({"Close": [10.0, 12.5]})

        image = charts.graphic_close(ticker)

        ticker.history.assert_called_once_with(period="3mo")
        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_dashboard_contains_a_chart_for_each_ticker(self):
        with patch.object(web, "graphic_close", return_value=b"chart"):
            page = web.build_dashboard_html()

        self.assertEqual(page.count('class="card ticker-card"'), len(TICKERS))
        self.assertEqual(page.count("<img "), len(TICKERS))
        self.assertIn('<dialog class="modal"', page)
        self.assertIn('/static/modal.js', page)
        self.assertIn("Brazilian bank stocks", page)
        self.assertIn("Click to view more information", page)
        for ticker in TICKERS:
            self.assertIn(ticker.ticker, page)

    def test_dashboard_uses_period_for_charts_selector_and_modal_labels(self):
        with patch.object(web, "graphic_close", return_value=b"chart") as graphic:
            page = web.build_dashboard_html("1y")

        self.assertIn('<option value="1y" selected>1 ano</option>', page)
        self.assertIn("<dt>1 year low</dt>", page)
        self.assertNotIn("{period}", page)
        self.assertEqual(graphic.call_count, len(TICKERS))
        self.assertTrue(all(call.args[1] == "1y" for call in graphic.call_args_list))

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
            patch.object(more_info, "extract_data_close", return_value=[10, 15]) as extract,
        ):
            info = more_info.extract_more_info("ITUB3.SA", "6mo")

        extract.assert_called_once_with(ticker, "6mo")
        self.assertEqual(info["name"], "Itaú Unibanco")
        self.assertEqual(info["market_cap"], 123456)
        self.assertEqual(info["lowest_in_period"], 10.0)
        self.assertEqual(info["highest_in_period"], 15.0)
        self.assertEqual(info["total_variation_in_period"], 50.0)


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
        with patch.object(web, "extract_more_info", return_value=details) as extract:
            with urlopen(f"{self.base_url}/api/tickers/ITUB3.SA") as response:
                body = json.loads(response.read().decode("utf-8"))

        self.assertEqual(body, details)
        extract.assert_called_once_with("ITUB3.SA", "3mo")

    def test_ticker_api_passes_selected_period_to_details(self):
        with patch.object(web, "extract_more_info", return_value={}) as extract:
            with urlopen(f"{self.base_url}/api/tickers/ITUB3.SA?period=1y"):
                pass

        extract.assert_called_once_with("ITUB3.SA", "1y")

    def test_ticker_api_rejects_unknown_symbols(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(f"{self.base_url}/api/tickers/UNKNOWN.SA")

        self.assertEqual(error.exception.code, 404)
        error.exception.close()


if __name__ == "__main__":
    unittest.main()

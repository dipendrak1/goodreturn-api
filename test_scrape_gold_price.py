import unittest
from unittest.mock import patch

from main import format_sheet_data, get_bangalore_gold_price
from scrape_gold_price import GoldPrice, parse_gold_price


class ParseGoldPriceTests(unittest.TestCase):
    def test_extracts_date_and_24k_price(self) -> None:
        html = """
        <span id="metal-price-date">15 December 2026</span>
        <span id="24K-price">&#x20b9;12,791</span>
        """

        self.assertEqual(
            parse_gold_price(html).date,
            "15 December 2026",
        )
        self.assertEqual(
            parse_gold_price(html).price_per_gram,
            "₹12,791",
        )

    def test_reports_missing_page_fields(self) -> None:
        with self.assertRaisesRegex(ValueError, "changed its page"):
            parse_gold_price("<html><body>No price here</body></html>")

    def test_formats_sheet_data_as_csv_with_numeric_price(self) -> None:
        csv_data = format_sheet_data(
            GoldPrice(date="15 December 2026", price_per_gram="₹12,791")
        )

        self.assertEqual(
            csv_data,
            "date,city,karat,price_per_gram\n"
            "15 December 2026,Bangalore,24K,12791\n",
        )

    def test_json_response_omits_currency_and_unit(self) -> None:
        price = GoldPrice(date="15 December 2026", price_per_gram="₹12,791")

        with patch("main.load_gold_price", return_value=price):
            response = get_bangalore_gold_price()

        self.assertEqual(
            response,
            {
                "date": "15 December 2026",
                "city": "Bangalore",
                "karat": "24K",
                "price_per_gram": "₹12,791",
            },
        )


if __name__ == "__main__":
    unittest.main()

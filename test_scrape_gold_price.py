import unittest

from scrape_gold_price import parse_gold_price
from main import format_sheet_data
from scrape_gold_price import GoldPrice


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
            "date,city,karat,price_per_gram,currency,unit\n"
            "15 December 2026,Bangalore,24K,12791,INR,gram\n",
        )


if __name__ == "__main__":
    unittest.main()

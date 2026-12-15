"""Print Bangalore's current 24K gold price and the date shown by Goodreturns."""

from dataclasses import dataclass
from html.parser import HTMLParser
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


PAGE_URL = "https://www.goodreturns.in/gold-rates/bangalore.html"
TARGET_IDS = {"metal-price-date", "24K-price"}
VOID_ELEMENTS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}


@dataclass(frozen=True)
class GoldPrice:
    date: str
    price_per_gram: str


class _GoldPriceHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.values: dict[str, list[str]] = {element_id: [] for element_id in TARGET_IDS}
        self._active_id: str | None = None
        self._depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        element_id = dict(attrs).get("id")
        if self._active_id is None and element_id in TARGET_IDS:
            self._active_id = element_id
            self._depth = 1
        elif self._active_id is not None and tag not in VOID_ELEMENTS:
            self._depth += 1

    def handle_endtag(self, tag: str) -> None:
        if self._active_id is None or tag in VOID_ELEMENTS:
            return
        self._depth -= 1
        if self._depth == 0:
            self._active_id = None

    def handle_data(self, data: str) -> None:
        if self._active_id is not None:
            self.values[self._active_id].append(data)


def parse_gold_price(html: str) -> GoldPrice:
    """Extract the page's displayed date and 24K price from its HTML."""
    parser = _GoldPriceHTMLParser()
    parser.feed(html)

    date = " ".join("".join(parser.values["metal-price-date"]).split())
    price = " ".join("".join(parser.values["24K-price"]).split())
    if not date or not price:
        raise ValueError(
            "Could not find the displayed date or 24K price; "
            "Goodreturns may have changed its page."
        )

    return GoldPrice(date=date, price_per_gram=price)


def fetch_gold_price() -> GoldPrice:
    request = Request(
        PAGE_URL,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; GoldPriceReader/1.0)",
            "Accept-Language": "en",
        },
    )
    try:
        with urlopen(request, timeout=20) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            html = response.read().decode(charset, errors="replace")
    except HTTPError as error:
        raise RuntimeError(f"Goodreturns returned HTTP {error.code}.") from error
    except URLError as error:
        raise RuntimeError(f"Could not reach Goodreturns: {error.reason}") from error

    return parse_gold_price(html)


def main() -> None:
    try:
        result = fetch_gold_price()
    except (RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from error

    amount = result.price_per_gram.replace("₹", "").strip()
    print(f"{result.date}: INR {amount} per gram (24K gold, Bangalore)")


if __name__ == "__main__":
    main()

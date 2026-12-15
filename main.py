"""FastAPI endpoints for Bangalore's current 24K gold price."""

import time
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse

from scrape_gold_price import GoldPrice, fetch_gold_price


app = FastAPI(title="Bangalore Gold Price API")
CACHE_SECONDS = 900

_cached_price: GoldPrice | None = None
_cache_time = 0.0
_cache_lock = Lock()


def load_gold_price() -> GoldPrice:
    """Fetch the price, caching successful results for 15 minutes."""
    global _cached_price, _cache_time

    with _cache_lock:
        if _cached_price is not None and time.monotonic() - _cache_time < CACHE_SECONDS:
            return _cached_price

        try:
            price = fetch_gold_price()
        except (RuntimeError, ValueError) as error:
            raise HTTPException(
                status_code=502,
                detail=f"Could not retrieve the gold price: {error}",
            ) from error

        _cached_price = price
        _cache_time = time.monotonic()
        return price


def format_sheet_data(price: GoldPrice) -> str:
    """Format the result as CSV for Google Sheets IMPORTDATA."""
    amount = price.price_per_gram.replace("₹", "").replace(",", "").strip()
    try:
        numeric_amount = float(amount)
    except ValueError as error:
        raise HTTPException(
            status_code=502,
            detail="Goodreturns returned an unrecognized 24K gold price.",
        ) from error

    return (
        "date,city,karat,price_per_gram,currency,unit\n"
        f"{price.date},Bangalore,24K,{numeric_amount:g},INR,gram\n"
    )


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Bangalore Gold Price API is running"}


@app.get("/gold/bangalore")
def get_bangalore_gold_price() -> dict[str, str]:
    price = load_gold_price()
    return {
        "date": price.date,
        "city": "Bangalore",
        "karat": "24K",
        "price_per_gram": price.price_per_gram,
        "currency": "INR",
        "unit": "gram",
    }


@app.get("/gold/bangalore/sheet", response_class=PlainTextResponse)
def get_bangalore_gold_price_for_sheet() -> PlainTextResponse:
    return PlainTextResponse(
        format_sheet_data(load_gold_price()),
        media_type="text/csv; charset=utf-8",
    )

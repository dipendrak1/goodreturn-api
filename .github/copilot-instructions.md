# Project Instructions

## Purpose

This project provides a FastAPI service for the current 24K Bangalore gold rate
and its displayed date, scraped from:
`https://www.goodreturns.in/gold-rates/bangalore.html`.

## API contract

- `GET /` is a health message.
- `GET /gold/bangalore` returns JSON with `date`, `city`, `karat`, and
  `price_per_gram`. Do not add currency or unit fields unless requested.
- `GET /gold/bangalore/sheet` is intended for Google Sheets `IMPORTDATA`.
  Return exactly one headerless CSV row, in this order:
  `Bangalore 24k Physical Rate`, numeric price, displayed date.
  Example: `Bangalore 24k Physical Rate,12791,15 December 2026`
- Keep the Sheet endpoint output contract and its test synchronized.
- Successful scraped results are cached for 15 minutes.

## Development

- Keep changes focused and follow existing Python style.
- The scraper uses Python's standard library; avoid adding dependencies unless
  needed. API dependencies are listed in `requirements.txt`.
- Run tests with `python -m unittest -v`.
- Run the service locally with `uvicorn main:app --reload`.
- Rates are indicative and exclude GST and other levies.

## Deployment and Sheets

- GitHub repository: private `dipendrak1/goodreturn-api`, branch `main`.
- Render build command: `pip install -r requirements.txt`
- Render start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Render deployment status and service hostname are not recorded here; verify
  them in the Render dashboard rather than assuming a deploy succeeded.
- Sheets formula: `=IMPORTDATA("https://YOUR-SERVICE.onrender.com/gold/bangalore/sheet")`
- To return only the price from that row:
  `=INDEX(IMPORTDATA("https://YOUR-SERVICE.onrender.com/gold/bangalore/sheet"),1,2)`

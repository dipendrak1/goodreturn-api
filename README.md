# Goodreturns Bangalore Gold Price API

A small FastAPI service that reads the displayed Bangalore 24K gold price and
date from Goodreturns. The Google Sheets endpoint returns CSV with a numeric
price in INR per gram.

## Run locally

```powershell
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

Endpoints:

- `GET /` — health message
- `GET /gold/bangalore` — JSON response
- `GET /gold/bangalore/sheet` — CSV for Google Sheets `IMPORTDATA`

Successful price fetches are cached for 15 minutes.

## Deploy on Render

1. Create a **New Web Service** and connect this GitHub repository.
2. Select the `main` branch and **Python** as the runtime.
3. Set the build command to `pip install -r requirements.txt`.
4. Set the start command to `uvicorn main:app --host 0.0.0.0 --port $PORT`.
5. Choose a plan and click **Create Web Service**.
6. After deployment, test `/gold/bangalore/sheet` on the service URL.

The CSV columns are `date`, `city`, `karat`, and `price_per_gram`.

In Google Sheets, replace `YOUR-RENDER-SERVICE` with the service's hostname:

```text
=IMPORTDATA("https://YOUR-RENDER-SERVICE.onrender.com/gold/bangalore/sheet")
```

This outputs a CSV table with headers. To get only the numeric price per gram:

```text
=INDEX(IMPORTDATA("https://YOUR-RENDER-SERVICE.onrender.com/gold/bangalore/sheet"),2,4)
```

The source page describes the rates as indicative and excludes GST and other
levies.

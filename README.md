# Supply Chain Data Pipeline

A small ETL pipeline in Python. It pulls product data from a public API, cleans and validates it with pandas, and loads it into a SQLite database without creating duplicates when it runs again.

I built this to simulate a real data pipeline from start to finish. I chose a product/inventory API because it lines up with how supply data is managed in the real world. The data comes from [DummyJSON](https://dummyjson.com/products), a demo API, so the data is clean and a normal run rejects nothing. This is a learning project, not a production system.

## How it works

```
Extract  ->  Transform  ->  Load
DummyJSON    pandas         SQLite
```

### 1. Extract (`src/extract.py`)
- Calls `https://dummyjson.com/products?limit=0` with `requests` to get all 194 products in one request.
- Uses a 10-second timeout, and any request failure raises a clear error.
- Saves the raw response to `data/rawData.json` before anything is changed. That way I can go back to exactly what the API returned if something goes wrong, and I don't have to call the API again every time I debug.
- Returns the list of products to the next step.

### 2. Transform (`src/transform.py`)
- Flattens the JSON into a table with `pandas.json_normalize`.
- Keeps 14 columns that matter from a supplier's point of view: `id`, `title`, `price`, `stock`, `brand`, `sku`, `weight`, `shipping_information`, `minimum_order_quantity`, `dimensions_width`, `dimensions_height`, `dimensions_depth`, `created_at`, `updated_at`.
- Renames columns to snake_case so they work cleanly in SQL.
- Converts `created_at` and `updated_at` into real datetimes so they can be compared.
- Fills a missing `brand` with `"Unknown"` so the row is kept. About half the products have no brand, and `brand` is optional, so it shouldn't cause a rejection.
- Drops repeated `id` values, keeping the first.

**Validation rules.** A row is rejected if it breaks any of these:
- `price` must be greater than 0
- `stock` must be 0 or more
- `updated_at` must not be earlier than `created_at`
- `sku` must be unique (the first one is kept, later copies are rejected)

Rejected rows are set aside instead of silently dropped. Transform returns them separately so I can count them and see what failed.

### 3. Load (`src/load.py`)
- Creates the `products` table in `data/products.db` if it doesn't exist, with `id` as the primary key.
- Inserts with `INSERT ... ON CONFLICT(id) DO UPDATE`, so running the pipeline again updates existing rows instead of crashing or duplicating them.
- A row is only updated if the incoming `updated_at` is newer than the one already stored, so unchanged data is left alone.
- SQLite has no datetime type, so dates are stored as ISO 8601 text in UTC (for example `2026-05-23T11:27:41.868Z`).
- Returns how many rows actually changed.

## Setup and run

You need Python 3 (I built it on 3.13) and an internet connection.

```powershell
git clone https://github.com/KeillenSnider/SupplyChain-Data-Pipeline-.git
cd SupplyChain-Data-Pipeline-
python -m venv venv
venv\Scripts\Activate.ps1        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

Run it from the project root, because the file paths (`data/...`) are relative to where you run the command.

## Example output

First run, on an empty database:

```
INFO Pulled 194 products from the API
INFO Dropped 0 duplicates from the data
INFO Rejected 0 rows due to validation errors
INFO Loaded 194 rows into the database
```

Second run, right after:

```
INFO Pulled 194 products from the API
INFO Dropped 0 duplicates from the data
INFO Rejected 0 rows due to validation errors
INFO Loaded 0 rows into the database
```

The second run loads 0 rows because nothing has a newer `updated_at`, so nothing changed and nothing was duplicated. That's the idempotent load.

## How I tested it

- Ran the pipeline twice and checked the database still had 194 rows, and that the second run reported 0 changes.
- Changed a value in the database and re-ran to see the load behave correctly.
- Temporarily set one product's price to a negative number. Transform put that row in the rejected set and the rest loaded normally.

The test data is clean, so a normal run rejects nothing. There are no automated tests yet.

## Project layout

```
src/
  extract.py     pull from the API, save the raw snapshot
  transform.py   clean, validate, split into valid and rejected
  load.py        create the table, upsert rows
  main.py        runs the three steps and logs the counts
data/
  rawData.json   raw API response from the latest run
requirements.txt
```

`data/products.db` is created when you run the pipeline and is not committed.

## Limitations and what I'd add next

- Rejected rows are counted and logged, but not saved anywhere. I'd write them to a rejects table with a reason column.
- Retries for failed API calls, and scheduling (cron or GitHub Actions).
- Automated tests with pytest for the transform and validation steps.
- Moving to PostgreSQL, which has a real timestamp type.
- Moving settings (URL, file paths) into a config file or environment variables.
- Weight and dimensions have no units in the API data. With real data I'd confirm them before using them.
- With real data I'd also revisit which fields to keep, based on what the business needs.
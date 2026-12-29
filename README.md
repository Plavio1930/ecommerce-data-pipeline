# E-Commerce Data Engineering Pipeline

A personal project that takes orders from a REST API, cleans them and builds sales reports with SQL.
The order data is simulated, with errors added on purpose.

```
REST API -> bronze (raw JSON) -> silver (clean CSV) -> SQL tables -> gold (reports)
                                     \-> quarantine (rejected rows + reason)
```

## Run it

```
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (Mac / Linux)
pip install -r requirements.txt

python source/add_day.py        creates day 1 of the shop's orders
python source/api.py            starts the API; leave it running

python pipeline/run.py          in a second terminal, with .venv activated
```

Run `add_day.py` and then `run.py` again: only new and changed orders are fetched.

Start over: delete the `lake` folder, `shop.db` and `source/shop_orders.json`.

## Files

| File | Job |
|---|---|
| `source/add_day.py` | Adds a day of orders, some of them broken |
| `source/api.py` | Serves the orders and products as a REST API |
| `pipeline/extract.py` | API to bronze, incremental, with a watermark |
| `pipeline/clean.py` | Validation, missing values, duplicates |
| `pipeline/transform.py` | Loads SQLite and runs the SQL reports |
| `pipeline/storage.py` | Saves files locally or in Azure Data Lake Storage Gen2 |
| `sql/` | Table definitions and reports |
| `tests/` | Run with `python -m pytest` |

## Azure mode

`pip install -r requirements-azure.txt`, sign in with `az login`, then set
`STORAGE_MODE=azure` and `AZURE_STORAGE_ACCOUNT=<your account>`.
Orders are uploaded by Python. Azure Data Factory copies the products file.

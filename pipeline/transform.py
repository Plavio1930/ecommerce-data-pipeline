"""TRANSFORM: silver -> SQL tables -> gold (reports).

Loads the clean orders and the products into SQLite (shop.db), then saves
each report in sql/reports.sql as a CSV file in the gold folder.
The tables are rebuilt on every run, so running twice never doubles the data.
"""
import csv
import io
import json
import sqlite3
from pathlib import Path

import storage

PROJECT = Path(__file__).parent.parent
DATABASE = PROJECT / "shop.db"
SQL_FOLDER = PROJECT / "sql"


def first_value(record, names, default):
    """Return the first of these fields that has a value."""
    for name in names:
        if record.get(name) not in (None, ""):
            return record[name]
    return default


def load_products(db):
    text = storage.read_text("bronze/products/products.json")
    products = json.loads(text) if text else []
    if isinstance(products, dict):  # the API may wrap the list: {"products": [...]}
        products = products.get("products", [])

    for product in products:
        db.execute(
            "INSERT OR REPLACE INTO products VALUES (?, ?, ?)",
            (
                str(first_value(product, ["product_id", "id"], "")),
                first_value(product, ["product_name", "name", "title"], "Unknown"),
                first_value(product, ["category"], "Unknown"),
            ),
        )


def load_orders(db):
    text = storage.read_text("silver/orders.csv") or ""
    for order in csv.DictReader(io.StringIO(text)):
        db.execute(
            """INSERT INTO orders VALUES (:order_id, :customer_id, :city, :product_id,
               :quantity, :unit_price, :order_date, :status, :updated_at)""",
            order,
        )


def save_reports(db):
    """Every view in sql/reports.sql becomes one CSV file in gold."""
    views = db.execute("SELECT name FROM sqlite_master WHERE type = 'view' ORDER BY name")
    names = [row[0] for row in views]
    for name in names:
        result = db.execute(f"SELECT * FROM {name}")
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([column[0] for column in result.description])
        writer.writerows(result)
        storage.save_text(f"gold/{name}.csv", output.getvalue())
    return names


def transform():
    db = sqlite3.connect(DATABASE)
    try:
        db.executescript((SQL_FOLDER / "tables.sql").read_text(encoding="utf-8"))
        load_products(db)
        load_orders(db)
        db.executescript((SQL_FOLDER / "reports.sql").read_text(encoding="utf-8"))
        db.commit()

        count = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        names = save_reports(db)
        print(f"transform: {count} orders loaded, reports: {', '.join(names)}")
    finally:
        db.close()


if __name__ == "__main__":
    transform()

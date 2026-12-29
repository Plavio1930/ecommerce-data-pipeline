"""CLEAN: bronze -> silver (checked rows) and quarantine (rejected rows).

Three jobs: fill what can be filled, reject what is wrong, remove duplicates.
"""
import csv
import io
import json
from datetime import datetime

import storage

COLUMNS = ["order_id", "customer_id", "city", "product_id", "quantity",
           "unit_price", "order_date", "status", "updated_at"]


def fill_missing(order):
    """City is nice to have, so a missing one becomes 'Unknown'."""
    fixed = dict(order)  # a copy, so the original stays unchanged
    if not fixed.get("city"):
        fixed["city"] = "Unknown"
    return fixed


def find_problem(order):
    """Return the reason this order is bad, or None if it is good."""
    for column in COLUMNS:
        if order.get(column) in (None, ""):
            return f"missing {column}"
    if order["quantity"] <= 0:
        return "quantity must be above 0"
    if order["quantity"] > 100:
        return "quantity is above 100"
    if order["status"] not in ("placed", "delivered", "cancelled"):
        return "status is not valid"
    if order["unit_price"] < 0:
        return "unit_price is negative"
    try:
        datetime.strptime(order["order_date"], "%Y-%m-%d")
    except ValueError:
        return "order_date is not a real date"
    return None


def remove_duplicates(orders):
    """Keep one row per order_id: the one with the newest updated_at."""
    latest = {}
    for order in orders:
        order_id = order["order_id"]
        if order_id not in latest or order["updated_at"] > latest[order_id]["updated_at"]:
            latest[order_id] = order
    return list(latest.values())


def to_csv(rows, columns):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def clean_orders():
    raw = []
    for path in storage.list_files("bronze/orders"):
        raw.extend(json.loads(storage.read_text(path)))

    good = []
    bad = []
    for order in raw:
        order = fill_missing(order)
        problem = find_problem(order)
        if problem is None:
            good.append(order)
        else:
            order["problem"] = problem
            bad.append(order)

    unique = remove_duplicates(good)
    storage.save_text("silver/orders.csv", to_csv(unique, COLUMNS))
    storage.save_text("quarantine/orders.csv", to_csv(bad, COLUMNS + ["problem"]))

    counts = {"raw": len(raw), "rejected": len(bad),
              "duplicates": len(good) - len(unique), "clean": len(unique)}
    print(f"clean: {counts}")
    return counts


if __name__ == "__main__":
    clean_orders()

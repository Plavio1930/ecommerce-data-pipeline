"""EXTRACT: REST API -> bronze (raw files, exactly as received).

Incremental: we remember the newest updated_at we have seen (the "watermark")
and next time ask the API only for records changed after it.
"""
import json
import os

import requests

import storage

API_URL = os.environ.get("API_URL", "http://127.0.0.1:5050")
WATERMARK_FILE = "control/orders_watermark.json"
PAGE_SIZE = 10


def read_watermark():
    text = storage.read_text(WATERMARK_FILE)
    if text is None:
        return ""  # first run: no watermark, so everything is new
    return json.loads(text)["updated_at"]


def fetch_new_orders(watermark):
    all_orders = []
    page = 1
    while True:
        response = requests.get(
            f"{API_URL}/orders",
            params={"updated_after": watermark, "page": page, "page_size": PAGE_SIZE},
            timeout=30,
        )
        response.raise_for_status()  # stop with an error if the API failed
        data = response.json()
        all_orders.extend(data["orders"])
        if not data["has_more"]:
            break
        page = page + 1
    return all_orders


def extract_orders():
    watermark = read_watermark()
    orders = fetch_new_orders(watermark)
    if len(orders) == 0:
        print("extract: no new orders")
        return 0

    newest = max(order["updated_at"] for order in orders)
    file_name = newest.replace(":", "").replace("-", "")
    storage.save_text(f"bronze/orders/orders_{file_name}.json", json.dumps(orders, indent=2))

    # Move the watermark LAST. If saving failed above, the next run tries again.
    storage.save_text(WATERMARK_FILE, json.dumps({"updated_at": newest}))
    print(f"extract: {len(orders)} records after '{watermark or 'the beginning'}'")
    return len(orders)


def extract_products():
    # In azure mode, Azure Data Factory brings the products file instead
    if storage.MODE == "azure":
        return
    response = requests.get(f"{API_URL}/products", timeout=30)
    response.raise_for_status()
    storage.save_text("bronze/products/products.json", json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    extract_products()
    extract_orders()

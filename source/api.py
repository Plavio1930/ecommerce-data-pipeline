"""A small REST API on your own computer. It serves the shop's orders and products.

Start it with:  python source/api.py     (leave this terminal open)
Then open:      http://127.0.0.1:5050/orders?page=1&page_size=5
"""
import json
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
SOURCE_FILE = Path(__file__).parent / "shop_orders.json"

PRODUCTS = [
    {"id": 1, "title": "Wireless Mouse", "category": "electronics"},
    {"id": 2, "title": "Keyboard", "category": "electronics"},
    {"id": 3, "title": "Water Bottle", "category": "home"},
    {"id": 4, "title": "Backpack", "category": "fashion"},
    {"id": 5, "title": "T-Shirt", "category": "fashion"},
    {"id": 6, "title": "Table Lamp", "category": "home"},
    {"id": 7, "title": "Notebook Set", "category": "stationery"},
    {"id": 8, "title": "Phone Case", "category": "electronics"},
    {"id": 9, "title": "Headphones", "category": "electronics"},
    {"id": 10, "title": "Pen Pack", "category": "stationery"},
]


@app.get("/orders")
def get_orders():
    updated_after = request.args.get("updated_after", "")
    page = request.args.get("page", 1, type=int)
    page_size = request.args.get("page_size", 10, type=int)

    if SOURCE_FILE.exists():
        orders = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))["orders"]
    else:
        orders = []

    # Keep only records changed after the given time, oldest first
    matching = [o for o in orders if o["updated_at"] > updated_after]
    matching.sort(key=lambda o: (o["updated_at"], o["order_id"]))

    start = (page - 1) * page_size
    end = start + page_size
    return jsonify({
        "orders": matching[start:end],
        "page": page,
        "total": len(matching),
        "has_more": end < len(matching),
    })


@app.get("/products")
def get_products():
    return jsonify({"products": PRODUCTS, "total": len(PRODUCTS)})


if __name__ == "__main__":
    app.run(port=5050)

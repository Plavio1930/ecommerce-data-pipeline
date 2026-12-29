"""Pretends to be the shop: every run adds ONE more day of orders.

Run it once -> day 1. Run it again -> day 2. And so on.
Some records are broken on purpose, so the pipeline has something to clean.
"""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

SOURCE_FILE = Path(__file__).parent / "shop_orders.json"
FIRST_DAY = datetime(2026, 12, 1, 9, 0, 0)
CITIES = ["Chennai", "Bangalore", "Coimbatore", "Hyderabad", "Mumbai"]

# product_id -> price
PRICES = {1: 799, 2: 1499, 3: 299, 4: 2499, 5: 599,
          6: 1899, 7: 349, 8: 999, 9: 4999, 10: 199}


def load_shop():
    if SOURCE_FILE.exists():
        return json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    return {"days": 0, "orders": []}


def add_one_day(shop):
    day_number = shop["days"] + 1
    random.seed(day_number)  # same day number -> same data every time
    clock = FIRST_DAY + timedelta(days=day_number - 1)
    old_orders = list(shop["orders"])

    # 1. Twenty new orders
    new_orders = []
    for n in range(1, 21):
        clock = clock + timedelta(minutes=10)
        product_id = random.randint(1, 10)
        order = {
            "order_id": f"ORD-{day_number:03d}-{n:02d}",
            "customer_id": f"CUST-{random.randint(1, 15):03d}",
            "city": random.choice(CITIES),
            "product_id": product_id,
            "quantity": random.randint(1, 4),
            "unit_price": PRICES[product_id],
            "order_date": clock.strftime("%Y-%m-%d"),
            "status": "placed",
            "updated_at": clock.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        new_orders.append(order)

    # 2. Break a few of them on purpose
    new_orders[2]["city"] = None            # missing, but we can fill it
    new_orders[5]["customer_id"] = None     # missing, cannot be guessed
    new_orders[8]["quantity"] = -1          # impossible value
    new_orders[11]["order_date"] = "31/31/2026"  # not a real date
    new_orders.append(dict(new_orders[0]))  # exact duplicate
    new_orders.append(dict(new_orders[1]))  # exact duplicate

    # 3. Three older orders change status today
    if old_orders:
        changing_ids = random.sample(sorted({o["order_id"] for o in old_orders}), 3)
        for order_id in changing_ids:
            clock = clock + timedelta(minutes=10)
            new_status = random.choice(["delivered", "cancelled"])
            for order in old_orders:
                if order["order_id"] == order_id:
                    order["status"] = new_status
                    order["updated_at"] = clock.strftime("%Y-%m-%dT%H:%M:%S")

    shop["orders"] = old_orders + new_orders
    shop["days"] = day_number
    return shop


if __name__ == "__main__":
    shop = add_one_day(load_shop())
    SOURCE_FILE.write_text(json.dumps(shop, indent=2), encoding="utf-8")
    print(f"Day {shop['days']} added. The shop now has {len(shop['orders'])} records.")

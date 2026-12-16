"""
Generate synthetic sales data for the dbt_sales project.

Creates CSVs in data/ with a FIXED random seed so results are reproducible.

Tables:
  customers   (500 rows)  customer_id, name, email, city, created_at, updated_at
  products    (50 rows)   product_id, name, category, unit_price, updated_at
  orders      (5000 rows) order_id, customer_id, status, ordered_at, updated_at
  order_items (~12k)      order_item_id, order_id, product_id, quantity, unit_price

Messy data is intentionally included:
  - extra spaces / mixed-case in names, statuses, emails, cities
  - a few duplicate customer rows (same name, city)
Status values: placed, completed, cancelled, returned

Usage:
  python scripts/generate_data.py                # generate the full base batch
  python scripts/generate_data.py --new-batch    # add new orders + update some old ones
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
from datetime import datetime, timedelta

SEED = 42
BASE_CUSTOMERS = 500
BASE_PRODUCTS = 50
BASE_ORDERS = 5000
BASE_ORDER_ITEMS = 12000
NEW_ORDERS_PER_BATCH = 200

STATUSES = ["placed", "completed", "cancelled", "returned"]
# Weighting: completed is most common, returned/placed less so.
STATUS_WEIGHTS = [0.12, 0.66, 0.13, 0.09]
CATEGORIES = ["Electronics", "Books", "Home & Garden", "Toys", "Clothing", "Sports"]

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)

CUSTOMER_NAMES = [
    "alice johnson",
    "bob smith",
    "carol white",
    "david brown",
    "emma davis",
    "frank miller",
    "grace wilson",
    "henry moore",
    "isla taylor",
    "jack anderson",
]
CITIES = [
    "new york",
    "los angeles",
    "chicago",
    "houston",
    "phoenix",
    "philadelphia",
    "san antonio",
    "san diego",
    "dallas",
    "san jose",
]

# Track state across batches so a new batch adds *new* orders (not re-generating
# the whole set) and updates some existing ones. State lives in data/.state.json.


def load_state() -> dict:
    path = os.path.join(DATA_DIR, ".state.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {
        "next_customer_id": BASE_CUSTOMERS + 1,
        "next_product_id": BASE_PRODUCTS + 1,
        "next_order_id": BASE_ORDERS + 1,
        "next_order_item_id": BASE_ORDER_ITEMS + 1,
        "next_duplicate_customer_id": 1,
    }


def save_state(state: dict) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(os.path.join(DATA_DIR, ".state.json"), "w") as f:
        json.dump(state, f, indent=2)


def messy_name(name: str) -> str:
    """Randomly add extra spaces / mixed case to simulate dirty data."""
    r = random.random()
    if r < 0.1:
        return name.upper()
    if r < 0.2:
        return "  " + name + " "
    if r < 0.3:
        return name.title()
    return name


def messy_email(name: str) -> str:
    base = name.lower().replace(" ", ".") + "@example.com"
    r = random.random()
    if r < 0.15:
        return base.upper()
    if r < 0.25:
        return " " + base
    return base


def messy_status(status: str) -> str:
    r = random.random()
    if r < 0.08:
        return status.upper()
    if r < 0.16:
        return status.title()
    return status


def random_date(rng: random.Random, start: datetime, end: datetime) -> datetime:
    delta = end - start
    return start + rng.random() * delta


def write_csv(path: str, fieldnames: list[str], rows: list[list]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fieldnames)
        writer.writerows(rows)


def append_csv(path: str, rows: list[list]) -> None:
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)


def generate_base(rng: random.Random) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)

    # ---- Customers (with a few duplicates) ----
    customer_rows = []
    for i in range(1, BASE_CUSTOMERS + 1):
        name = messy_name(
            rng.choice(CUSTOMER_NAMES)
            + " "
            + rng.choice(["J", "K", "L", "M", "R", "S", "T"])
        )
        email = messy_email(name)
        city = rng.choice(CITIES)
        created = random_date(rng, datetime(2018, 1, 1), datetime(2024, 12, 31))
        updated = created + timedelta(days=rng.randint(0, 30))
        customer_rows.append(
            [
                i,
                name,
                email,
                city,
                created.strftime("%Y-%m-%d %H:%M:%S"),
                updated.strftime("%Y-%m-%d %H:%M:%S"),
            ]
        )
    # ~3 duplicate customer rows (same name/city, different id)
    for _ in range(3):
        src = rng.choice(customer_rows)
        dup_id = len(customer_rows) + 1
        customer_rows.append([dup_id, src[1], src[2], src[3], src[4], src[5]])
    write_csv(
        os.path.join(DATA_DIR, "customers.csv"),
        ["customer_id", "name", "email", "city", "created_at", "updated_at"],
        customer_rows,
    )

    # ---- Products ----
    product_rows = []
    for i in range(1, BASE_PRODUCTS + 1):
        cat = rng.choice(CATEGORIES)
        name = f"{cat[:3].upper()}-{i:03d} " + rng.choice(
            ["Widget", "Gadget", "Gizmo", "Doohickey", "Thingamajig"]
        )
        price = round(rng.uniform(5, 500), 2)
        updated = random_date(rng, datetime(2018, 1, 1), datetime(2024, 12, 31))
        product_rows.append(
            [i, name, cat, price, updated.strftime("%Y-%m-%d %H:%M:%S")]
        )
    write_csv(
        os.path.join(DATA_DIR, "products.csv"),
        ["product_id", "name", "category", "unit_price", "updated_at"],
        product_rows,
    )

    # ---- Orders + Order items ----
    order_rows = []
    item_rows = []
    for i in range(1, BASE_ORDERS + 1):
        cust = rng.randint(1, BASE_CUSTOMERS)
        status = messy_status(rng.choices(STATUSES, STATUS_WEIGHTS)[0])
        ordered = random_date(rng, datetime(2018, 1, 1), datetime(2024, 12, 31))
        updated = ordered + timedelta(days=rng.randint(0, 5))
        order_rows.append(
            [
                i,
                cust,
                status,
                ordered.strftime("%Y-%m-%d %H:%M:%S"),
                updated.strftime("%Y-%m-%d %H:%M:%S"),
            ]
        )
        n_items = rng.randint(1, 5)
        for _ in range(n_items):
            prod = rng.randint(1, BASE_PRODUCTS)
            qty = rng.randint(1, 5)
            price = round(rng.uniform(5, 500), 2)
            item_rows.append(
                [
                    len(item_rows) + 1,
                    i,
                    prod,
                    qty,
                    price,
                    updated.strftime("%Y-%m-%d %H:%M:%S"),
                ]
            )
    write_csv(
        os.path.join(DATA_DIR, "orders.csv"),
        ["order_id", "customer_id", "status", "ordered_at", "updated_at"],
        order_rows,
    )
    write_csv(
        os.path.join(DATA_DIR, "order_items.csv"),
        [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
            "unit_price",
            "updated_at",
        ],
        item_rows,
    )


def generate_new_batch(rng: random.Random, state: dict) -> None:
    """Add new orders and update some existing ones to test incremental + snapshots."""
    orders_path = os.path.join(DATA_DIR, "orders.csv")
    items_path = os.path.join(DATA_DIR, "order_items.csv")

    # Read existing to know how many orders/items we have
    with open(orders_path) as f:
        n_orders = sum(1 for _ in f) - 1
    with open(items_path) as f:
        n_items = sum(1 for _ in f) - 1

    # ---- Add NEW orders ----
    new_order_rows = []
    new_item_rows = []
    start_oid = state["next_order_id"]
    for i in range(NEW_ORDERS_PER_BATCH):
        oid = start_oid + i
        cust = rng.randint(1, max(state["next_customer_id"] - 1, 1))
        status = messy_status(rng.choices(STATUSES, STATUS_WEIGHTS)[0])
        ordered = random_date(rng, datetime(2024, 1, 1), datetime(2026, 12, 31))
        updated = ordered + timedelta(days=rng.randint(0, 3))
        new_order_rows.append(
            [
                oid,
                cust,
                status,
                ordered.strftime("%Y-%m-%d %H:%M:%S"),
                updated.strftime("%Y-%m-%d %H:%M:%S"),
            ]
        )
        for _ in range(rng.randint(1, 5)):
            prod = rng.randint(1, BASE_PRODUCTS)
            qty = rng.randint(1, 5)
            price = round(rng.uniform(5, 500), 2)
            new_item_rows.append(
                [
                    len(new_item_rows) + 1,
                    oid,
                    prod,
                    qty,
                    price,
                    updated.strftime("%Y-%m-%d %H:%M:%S"),
                ]
            )
    # Re-index item ids relative to existing count
    for idx, row in enumerate(new_item_rows, start=n_items + 1):
        row[0] = idx
    append_csv(orders_path, new_order_rows)
    append_csv(items_path, new_item_rows)

    # ---- Update some existing orders (bump updated_at + item updated_at) ----
    update_order_ids = rng.sample(range(1, n_orders + 1), min(40, n_orders))
    updated_ts = datetime(2026, 12, 1, 12, 0, 0).strftime("%Y-%m-%d %H:%M:%S")

    with open(orders_path) as f:
        reader = csv.reader(f)
        order_rows = list(reader)
    # Rewrite orders with updated timestamps
    updated_order_rows = [order_rows[0]]
    for row in order_rows[1:]:
        if row and row[0] and int(row[0]) in update_order_ids:
            row[4] = updated_ts
            # Flip some statuses to simulate churn
            if rng.random() < 0.3:
                row[2] = messy_status(rng.choice(STATUSES))
        updated_order_rows.append(row)
    write_csv(orders_path, order_rows[0], updated_order_rows[1:])

    # Rewrite items: bump updated_at where order_id in updated set
    with open(items_path) as f:
        reader = csv.reader(f)
        item_rows = list(reader)
    updated_item_rows = [item_rows[0]]
    for row in item_rows[1:]:
        if row and row[1] and int(row[1]) in update_order_ids:
            row[5] = updated_ts
        updated_item_rows.append(row)
    write_csv(items_path, item_rows[0], updated_item_rows[1:])

    state["next_order_id"] = start_oid + NEW_ORDERS_PER_BATCH
    state["next_order_item_id"] = n_items + len(new_item_rows) + 1
    save_state(state)


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic sales data.")
    parser.add_argument(
        "--new-batch",
        action="store_true",
        help="Add new orders and update some existing ones.",
    )
    args = parser.parse_args()

    rng = random.Random(SEED)
    state = load_state()

    if args.new_batch:
        generate_new_batch(rng, state)
        print(
            f"Applied new batch: added {NEW_ORDERS_PER_BATCH} orders + updates. Data in {DATA_DIR}"
        )
    else:
        # Fresh base generation: reset state first
        save_state(load_state())  # ensures data dir + state exists
        state = {
            "next_customer_id": BASE_CUSTOMERS + 1,
            "next_product_id": BASE_PRODUCTS + 1,
            "next_order_id": BASE_ORDERS + 1,
            "next_order_item_id": BASE_ORDER_ITEMS + 1,
            "next_duplicate_customer_id": 1,
        }
        save_state(state)
        generate_base(rng)
        print(f"Generated base data in {DATA_DIR}")


if __name__ == "__main__":
    main()

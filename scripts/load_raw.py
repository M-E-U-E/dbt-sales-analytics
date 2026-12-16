"""
Load raw CSVs (from data/) into the Postgres `raw` schema.

Safe to run repeatedly: drops and recreates the raw tables each run, then
bulk-loads via COPY. Reads connection settings from env vars (defaults match
docker-compose.yml and profiles.yml).

Usage:
  python scripts/load_raw.py
"""

from __future__ import annotations

import os
import sys

import psycopg2
from psycopg2 import sql


# Simple .env loader (keeps deps minimal; no python-dotenv required)
def load_dotenv(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip())


def get_conn():
    load_dotenv()
    return psycopg2.connect(
        host=os.environ.get("DBT_HOST", "localhost"),
        port=os.environ.get("DBT_PORT", "5433"),
        user=os.environ.get("DBT_USER", "dbt"),
        password=os.environ.get("DBT_PASSWORD", "dbt"),
        dbname=os.environ.get("DBT_DB", "dbt_sales"),
    )


DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)

# name -> (columns SQL, csv file, column order for csv)
RAW_TABLES = {
    "customers": (
        "customer_id INT PRIMARY KEY, name TEXT, email TEXT, city TEXT, "
        "created_at TIMESTAMP, updated_at TIMESTAMP",
        "customers.csv",
    ),
    "products": (
        "product_id INT PRIMARY KEY, name TEXT, category TEXT, unit_price NUMERIC(10,2), "
        "updated_at TIMESTAMP",
        "products.csv",
    ),
    "orders": (
        "order_id INT PRIMARY KEY, customer_id INT, status TEXT, "
        "ordered_at TIMESTAMP, updated_at TIMESTAMP",
        "orders.csv",
    ),
    "order_items": (
        "order_item_id INT PRIMARY KEY, order_id INT, product_id INT, "
        "quantity INT, unit_price NUMERIC(10,2), updated_at TIMESTAMP",
        "order_items.csv",
    ),
}


def main() -> int:
    conn = get_conn()
    conn.autocommit = True
    cur = conn.cursor()

    try:
        cur.execute("CREATE SCHEMA IF NOT EXISTS raw")
        print(f"Schema 'raw' ready. Loading {len(RAW_TABLES)} tables from {DATA_DIR}")

        for table, (cols, csv_name) in RAW_TABLES.items():
            csv_path = os.path.join(DATA_DIR, csv_name)
            if not os.path.exists(csv_path):
                print(
                    f"  !! {csv_name} not found at {csv_path} — run generate_data.py first"
                )
                return 1

            # Drop + recreate for idempotency (CASCADE drops dependent views)
            cur.execute(
                sql.SQL("DROP TABLE IF EXISTS raw.{} CASCADE").format(
                    sql.Identifier(table)
                )
            )
            cur.execute(
                sql.SQL("CREATE TABLE raw.{} ({})").format(
                    sql.Identifier(table), sql.SQL(cols)
                )
            )

            with open(csv_path) as f:
                # Derive column names from the CSV header (authoritative) so we
                # don't have to parse the SQL column definition.
                header = f.readline().strip().split(",")
                f.seek(0)
                cur.copy_expert(
                    sql.SQL(
                        "COPY raw.{} ({}) FROM STDIN WITH (FORMAT CSV, HEADER true)"
                    ).format(
                        sql.Identifier(table),
                        sql.SQL(", ".join('"{}"'.format(h) for h in header)),
                    ),
                    f,
                )

            cur.execute(
                sql.SQL("SELECT COUNT(*) FROM raw.{}").format(sql.Identifier(table))
            )
            count = cur.fetchone()[0]
            print(f"  {table}: loaded {count} rows")

        print("All raw tables loaded successfully.")
        return 0
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    sys.exit(main())

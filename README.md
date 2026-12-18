# Sales Analytics with dbt and PostgreSQL

[![dbt](https://img.shields.io/badge/dbt-1.12.8-orange)](https://docs.getdbt.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)](https://www.postgresql.org/)
[![Python](https://img.shields.io/badge/Python-3.12-green)](https://www.python.org/)

A complete **dbt + PostgreSQL** analytics project transforming raw sales data into tested, documented models for revenue trends, top customers, best-selling categories, and cancellation rates.

---

## Tech Stack

| Component | Version |
|-----------|---------|
| dbt Core | 1.12.8 |
| dbt-postgres | 1.11.0 |
| dbt_utils | 1.4.2 |
| PostgreSQL | 16 (Docker) |
| Python | 3.12 |
| CI | GitHub Actions |

---

## Quick Start

**Prerequisites:** Docker Desktop (Compose v2), Python 3.12+

```bash
# 1. Start PostgreSQL
docker compose -f infra/docker-compose.yml up -d

# 2. Configure (copy examples, adjust if needed)
cp .env.example .env
cp dbt/profiles.yml.example dbt/profiles.yml

# 3. Generate & load sample data (500 customers, 50 products, 5,000 orders)
python scripts/generate_data.py
python scripts/load_raw.py

# 4. Install dbt packages
cd dbt && dbt deps

# 5. Build models & run tests
cd dbt && dbt build

# 6. View docs
cd dbt && dbt docs serve --port 8080
# Open http://localhost:8080
```

**Default connection:** `localhost:5433` / `dbt_sales` / `dbt` / `dbt`

---

## Make Commands

```bash
make up        # Start PostgreSQL
make down      # Stop PostgreSQL
make data      # Generate & load sample data
make deps      # Install dbt packages
make seed      # Run dbt seed
make run       # Run dbt models
make test      # Run dbt tests
make build     # Full pipeline: deps + seed + run + test
make docs      # Generate & serve documentation
make clean     # Remove target/, dbt_packages/
make full      # Complete setup: up + data + build + docs
```

---

## Project Structure

```
dbt-sales-analytics/
├── Makefile                    # Common commands
├── README.md
├── requirements.txt            # Python deps (dbt, ruff)
├── .env.example                # Env vars template
├── .github/workflows/ci.yml    # GitHub Actions CI
├── infra/
│   └── docker-compose.yml      # PostgreSQL 16
├── dbt/                        # dbt project
│   ├── dbt_project.yml
│   ├── profiles.yml.example    # dbt profile template
│   ├── packages.yml            # dbt packages (dbt_utils)
│   ├── package-lock.yml
│   ├── models/
│   │   ├── sources.yml         # Sources + freshness
│   │   ├── schema.yml          # 31 data tests
│   │   ├── exposures.yml       # sales_dashboard exposure
│   │   ├── staging/            # Cleaned views
│   │   │   ├── stg_customers.sql
│   │   │   ├── stg_products.sql
│   │   │   ├── stg_orders.sql
│   │   │   └── stg_order_items.sql
│   │   ├── intermediate/       # Business logic
│   │   │   └── int_order_totals.sql
│   │   └── marts/              # Analytical models
│   │       ├── dim_customers.sql
│   │       ├── dim_products.sql
│   │       ├── fct_orders.sql              # Incremental (delete+insert)
│   │       ├── fct_order_items.sql
│   │       └── mart_daily_revenue.sql
│   ├── macros/
│   │   ├── assert_positive_price.sql
│   │   └── assert_positive_quantity.sql
│   └── snapshots/
│       └── products_snapshot.sql   # SCD Type 2 (updated_at)
└── scripts/
    ├── generate_data.py        # Synthetic data (SEED=42)
    └── load_raw.py             # Idempotent CSV → raw schema
```

---

## Data Models & Architecture

**Staging (Views):** `stg_customers` (deduped), `stg_products`, `stg_orders` (normalized status), `stg_order_items`

**Intermediate (Views):** `int_order_totals` — order totals (qty × price)

**Marts (Tables):** `dim_customers`, `dim_products`, `fct_orders` (incremental, `unique_key=order_id`), `fct_order_items` (line_total), `mart_daily_revenue` (excludes cancelled)

**Snapshot:** `products_snapshot` — SCD Type 2 on `updated_at`

**Exposure:** `sales_dashboard` — downstream dependency on 5 mart models

---

## Testing & Data Quality

**31 tests** covering:
- Unique keys on all primary keys
- Not null on required columns
- Accepted values (order status, product category)
- Custom macros: `assert_positive_price`, `assert_positive_quantity`
- Referential integrity (fact ↔ dimension)
- Source freshness on `orders` (warn 24h, error 48h)

```bash
cd dbt && dbt test
```

---

## Incremental Loading & Snapshots

**fct_orders** — incremental `delete+insert`:
- Unique key: `order_id`
- Filter: `updated_at > (select max(updated_at) from {{ this }})`
- Handles new orders + updates to existing

```bash
# Test incremental load
python scripts/generate_data.py --new-batch
python scripts/load_raw.py
cd dbt && dbt run --select fct_orders
```

**products_snapshot** — SCD Type 2 timestamp strategy on `updated_at`, `unique_key=product_id`

---

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`) on push/PR to `main`:
1. PostgreSQL 16 service (port 5432)
2. Install Python deps
3. Set up `dbt/profiles.yml` from the example
4. `dbt deps`
5. Generate & load sample data
6. `dbt build` (models + tests)
7. `dbt docs generate` (artifact upload)

---

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DBT_HOST` | `localhost` | PostgreSQL host |
| `DBT_PORT` | `5433` | Local Docker port (CI uses 5432) |
| `DBT_USER` | `dbt` | Database user |
| `DBT_PASSWORD` | `dbt` | Database password |
| `DBT_DB` | `dbt_sales` | Database name |
| `DBT_SCHEMA` | `raw` | Default source schema |
| `DBT_THREADS` | `4` | dbt parallelism |

---

## Reproducibility

- Fixed seed (`SEED = 42`) in `generate_data.py`
- Pinned dbt packages (`packages.yml`, `package-lock.yml`)
- Pinned Python deps (`requirements.txt`)

---

## References

- [dbt Documentation](https://docs.getdbt.com/)
- [dbt-postgres Adapter](https://github.com/dbt-labs/dbt-postgres)
- [dbt_utils Package](https://github.com/dbt-labs/dbt-utils)
- [PostgreSQL 16 Docs](https://www.postgresql.org/docs/16/)
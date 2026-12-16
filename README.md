# Sales Analytics with dbt and PostgreSQL

A complete dbt + PostgreSQL analytics project that transforms raw sales data into tested, documented models answering key business questions:

- Daily and monthly revenue trends
- Top customers by lifetime value
- Best-selling product categories
- Order cancellation rate

## Stack

- **dbt Core** 1.12.8 + **dbt-postgres** 1.11.0
- **PostgreSQL** 16 (via Docker Compose)
- **Python** 3.12 for data generation and loading
- **dbt_utils** 1.4.2 for common tests and macros
- **GitHub Actions** for CI

## Quick Start

### Prerequisites

- Docker Desktop (with Docker Compose v2)
- Python 3.12+
- dbt-core installed (`pip install -r requirements.txt`)

### 1. Start PostgreSQL

```bash
docker compose up -d
```

### 2. Configure Connection

Copy the example files and adjust if needed:

```bash
cp .env.example .env
cp profiles.yml.example profiles.yml
```

Default connection (works out of the box):
- Host: `localhost`
- Port: `5433` (mapped from container port 5432)
- Database: `dbt_sales`
- User: `dbt`
- Password: `dbt`

### 3. Generate and Load Sample Data

```bash
# Generate synthetic data (500 customers, 50 products, 5,000 orders)
python scripts/generate_data.py

# Load CSV data into PostgreSQL raw schema
python scripts/load_raw.py
```

### 4. Install dbt Dependencies

```bash
dbt deps
```

### 5. Run dbt Project

```bash
# Seed reference data (if any)
dbt seed

# Build all models and run tests
dbt build

# Generate documentation
dbt docs generate
```

### 6. View Documentation

```bash
dbt docs serve --port 8080
```

Then open http://localhost:8080

## Using Make

All common commands are available via Make:

```bash
make up        # Start PostgreSQL container
make down      # Stop PostgreSQL container
make data      # Generate and load sample data
make deps      # Install dbt packages
make seed      # Run dbt seed
make run       # Run dbt models
make test      # Run dbt tests
make build     # deps + seed + run + test (full pipeline)
make docs      # Generate and serve documentation
make clean     # Remove dbt artifacts (target/, dbt_packages/)
make full      # up + data + build + docs (complete setup)
```

## Project Structure

```
dbt-sales-analytics/
├── docker-compose.yml          # PostgreSQL 16 container
├── profiles.yml.example        # dbt profile template (commit)
├── .env.example                # Environment variables template (commit)
├── requirements.txt            # Python dependencies
├── packages.yml                # dbt packages (dbt_utils)
├── package-lock.yml            # dbt package lockfile
├── Makefile                    # Common commands
├── dbt_project.yml             # dbt project configuration
├── scripts/
│   ├── generate_data.py        # Synthetic data generator (SEED=42)
│   └── load_raw.py             # Idempotent CSV loader to raw schema
├── models/
│   ├── sources.yml             # Source definitions + freshness
│   ├── schema.yml              # 31 data tests
│   ├── exposures.yml           # sales_dashboard exposure
│   ├── staging/                # Cleaned, deduplicated views
│   │   ├── stg_customers.sql
│   │   ├── stg_products.sql
│   │   ├── stg_orders.sql
│   │   └── stg_order_items.sql
│   ├── intermediate/           # Business logic
│   │   └── int_order_totals.sql
│   └── marts/                  # Final analytical models
│       ├── dim_customers.sql
│       ├── dim_products.sql
│       ├── fct_orders.sql              # Incremental (delete+insert)
│       ├── fct_order_items.sql
│       └── mart_daily_revenue.sql
├── macros/
│   ├── assert_positive_price.sql
│   └── assert_positive_quantity.sql
└── snapshots/
    └── products_snapshot.sql   # SCD Type 2 on products (updated_at)
```

## Data Model

### Staging Layer (Views)
- `stg_customers` — deduplicated, trimmed customer records
- `stg_products` — trimmed product catalog
- `stg_orders` — normalized order statuses
- `stg_order_items` — pass-through order lines

### Intermediate Layer (Views)
- `int_order_totals` — order_id, order_total (quantity × unit_price)

### Marts Layer (Tables)
- `dim_customers` — customer dimension
- `dim_products` — product dimension
- `fct_orders` — order fact table (incremental, unique_key=order_id)
- `fct_order_items` — order line fact table with line_total
- `mart_daily_revenue` — daily revenue (excludes cancelled orders)

### Snapshot
- `products_snapshot` — SCD Type 2 history of product changes (timestamp strategy on `updated_at`)

### Exposure
- `sales_dashboard` — documents downstream dependency on 5 mart models

## Testing

31 data tests covering:
- **Unique** keys on all primary keys
- **Not null** on required columns
- **Accepted values** for order status, product category
- **Custom macros**: `assert_positive_price`, `assert_positive_quantity`
- **Relationships** between fact and dimension tables
- **Source freshness** on `orders` (warn 24h, error 48h)

Run all tests:
```bash
dbt test
```

## Incremental Loading

`fct_orders` uses incremental materialization with `delete+insert` strategy:
- Unique key: `order_id`
- Incremental filter: `updated_at > (select max(updated_at) from {{ this }})`
- Handles new orders and updates to existing orders correctly

To test incremental loads:
```bash
# Generate new batch (adds 200 orders, updates ~40 existing)
python scripts/generate_data.py --new-batch
python scripts/load_raw.py
dbt run --select fct_orders
```

## CI Pipeline

GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push/PR:
1. Start PostgreSQL service
2. Install Python dependencies
3. Install dbt dependencies
4. Generate and load sample data
5. Run `dbt build` (models + tests)
6. Generate documentation

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DBT_HOST` | `localhost` | PostgreSQL host |
| `DBT_PORT` | `5433` | PostgreSQL port |
| `DBT_USER` | `dbt` | Database user |
| `DBT_PASSWORD` | `dbt` | Database password |
| `DBT_DBNAME` | `dbt_sales` | Database name |
| `DBT_SCHEMA` | `raw` | Default schema for sources |
| `DBT_THREADS` | `4` | dbt parallelism |

## Reproducibility

- Fixed random seed (`SEED = 42`) in `generate_data.py` for consistent synthetic data
- dbt package versions pinned in `packages.yml` and locked in `package-lock.yml`
- Python dependencies pinned in `requirements.txt`

## License

MIT
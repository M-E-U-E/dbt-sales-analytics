# Sales Analytics with dbt — Makefile
# Targets: up, data, build, docs, down, seed, deps, run, test, clean, full

# Locate make's own directory so dbt can be found even when not on PATH
# (dbt installs to Python scripts dir which may not be on PATH on Windows)
PY := python
DBT := dbt
DBT_SCRIPTS := C:/Users/User/AppData/Roaming/Python/Python312/Scripts
ifeq ($(OS),Windows_NT)
  DBT := $(DBT_SCRIPTS)/dbt.exe
endif

.PHONY: up data build docs down seed deps run test clean full

## Start PostgreSQL 16 in Docker
up:
	docker compose up -d
	docker compose ps

## Load raw data (regenerates + loads via scripts)
data:
	$(PY) scripts/generate_data.py
	$(PY) scripts/load_raw.py

## Run dbt deps + build (models + tests)
build:
	$(DBT) deps
	$(DBT) build

## Generate docs + serve
docs:
	$(DBT) docs generate
	$(DBT) docs serve --port 8080

## Stop PostgreSQL
down:
	docker compose down

## Install dbt packages only
deps:
	$(DBT) deps

## Run dbt seed only
seed:
	$(DBT) seed

## Run dbt models only
run:
	$(DBT) run

## Run dbt tests only
test:
	$(DBT) test

## Clean dbt artifacts
clean:
	rm -rf target dbt_packages logs

## Full setup: up + data + build + docs
full: up data build docs
	@echo "=== Setup complete ==="
	@echo "dbt docs available at http://localhost:8080"
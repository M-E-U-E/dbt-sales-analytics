# Sales Analytics with dbt — Makefile
# Targets: up, data, build, docs, down

# Locate make's own directory so dbt can be found even when not on PATH
# (dbt installs to Python scripts dir which may not be on PATH on Windows)
PY := python
DBT := dbt
DBT_SCRIPTS := C:/Users/User/AppData/Roaming/Python/Python312/Scripts
ifeq ($(OS),Windows_NT)
  DBT := $(DBT_SCRIPTS)/dbt.exe
endif

.PHONY: up data build docs down seed deps

## Start PostgreSQL 16 in Docker
up:
	docker compose up -d
	docker compose ps

## Load raw data (regenerates + loads via scripts)
data:
	$(PY) scripts/generate_data.py
	$(PY) scripts/load_raw.py

## Run dbt deps + build
build:
	$(DBT) deps
	$(DBT) build

## Generate docs + open
docs:
	$(DBT) docs generate
	$(DBT) docs serve

## Stop PostgreSQL
down:
	docker compose down

## Deps only
deps:
	$(DBT) deps

## Load seeds only
seed:
	$(DBT) seed

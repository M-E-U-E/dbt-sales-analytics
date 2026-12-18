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

# dbt project lives in dbt/; compose stack lives in infra/
DBT_DIR := dbt
COMPOSE := docker compose -f infra/docker-compose.yml

.PHONY: up data build docs down seed deps run test clean full

## Start PostgreSQL 16 in Docker
up:
	$(COMPOSE) up -d
	$(COMPOSE) ps

## Load raw data (regenerates + loads via scripts)
data:
	$(PY) scripts/generate_data.py
	$(PY) scripts/load_raw.py

## Run dbt deps + build (models + tests)
build:
	cd $(DBT_DIR) && $(DBT) deps
	cd $(DBT_DIR) && $(DBT) build

## Generate docs + serve
docs:
	cd $(DBT_DIR) && $(DBT) docs generate
	cd $(DBT_DIR) && $(DBT) docs serve --port 8080

## Stop PostgreSQL
down:
	$(COMPOSE) down

## Install dbt packages only
deps:
	cd $(DBT_DIR) && $(DBT) deps

## Run dbt seed only
seed:
	cd $(DBT_DIR) && $(DBT) seed

## Run dbt models only
run:
	cd $(DBT_DIR) && $(DBT) run

## Run dbt tests only
test:
	cd $(DBT_DIR) && $(DBT) test

## Clean dbt artifacts
clean:
	rm -rf $(DBT_DIR)/target $(DBT_DIR)/dbt_packages $(DBT_DIR)/logs

## Full setup: up + data + build + docs
full: up data build docs
	@echo "=== Setup complete ==="
	@echo "dbt docs available at http://localhost:8080"
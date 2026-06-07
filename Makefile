.PHONY: help setup geometries population stations bps-jabodetabek bps-provinces all lint test clean

help:
	@echo "Targets:"
	@echo "  setup            — uv sync (install deps)"
	@echo "  geometries       — notebook 00: GADM + Natural Earth coastline for a region"
	@echo "  population       — notebook 01: SP2020 population-density choropleth"
	@echo "  stations         — notebook 02: NOAA GSOD weather stations near Jakarta"
	@echo "  bps-jabodetabek  — notebook 03: nine BPS indicators × 13 Jabodetabek kab/kota"
	@echo "  bps-provinces    — notebook 04: nine BPS indicators × all 34 provinces"
	@echo "  all              — run every notebook in order"
	@echo "  lint             — ruff check"
	@echo "  test             — pytest"
	@echo "  clean            — clear data/raw/ (forces re-download)"

setup:
	uv sync

geometries:
	uv run python notebooks/00_setup_admin_polygons.py

population:
	uv run python notebooks/01_population_choropleth.py

stations:
	uv run python notebooks/02_weather_stations_map.py

bps-jabodetabek:
	uv run python notebooks/03_bps_multi_indicator.py

bps-provinces:
	uv run python notebooks/04_bps_provinces.py

all:
	for nb in notebooks/0[0-9]_*.py; do echo "→ $$nb"; uv run python "$$nb" || exit 1; done

lint:
	uv run ruff check src notebooks tests examples

test:
	uv run pytest

clean:
	rm -rf data/raw

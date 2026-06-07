# wilayah

Auth-free Indonesian sub-national geodata + demographics toolkit. Designed to
make "choropleth this thing per kelurahan / kabupaten / province" a five-line
pipeline. Built around GADM 4.1 admin polygons and BPS demographics, with
supporting layers (coastline, waterways, weather stations) for context.

This is a bunch of assorted scripts and notebooks which have outgrown the original intention
and are designed to support a range of vis using BPS data.

```python
from wilayah.admin import JABODETABEK_SCOPE, polygons_for
from wilayah.bps import SP2020_JABODETABEK, attach_population

kab = polygons_for(level=2, scope=JABODETABEK_SCOPE, cache_dir=...)
enriched = attach_population(kab, SP2020_JABODETABEK)
enriched.to_file("jabodetabek_pop.geojson", driver="GeoJSON")
```

## What's inside

| Module | What it does | Source |
| --- | --- | --- |
| `wilayah.admin` | GADM 4.1 admin polygons, levels 1–4 (province → kabupaten → kecamatan → kelurahan), with named-region filters | [GADM](https://gadm.org/) |
| `wilayah.bps` | BPS demographic fixtures + join helpers (SP2020 totals, IPM, poverty, etc.) | [BPS](https://www.bps.go.id) |
| `wilayah.coastline` | Natural Earth 10m coastline, land, rivers — clipped to a bbox | [Natural Earth](https://www.naturalearthdata.com/) |
| `wilayah.waterways` | OSM Overpass client for rivers, canals, roads, buildings | OSM via [Overpass mirrors](https://wiki.openstreetmap.org/wiki/Overpass_API) |
| `wilayah.weather` | NOAA GSOD daily station observations (BMKG via WMO) | [NCEI GSOD](https://www.ncei.noaa.gov/products/land-based-station/global-summary-day) |

Every fetcher caches under `data/raw/` so the second run is instant. Every
output GeoJSON lands under `data/processed/` (both directories are gitignored
— rerun the notebooks to regenerate).

> *Wilayah* is Indonesian for "region / administrative territory" — the unit
> everything here joins onto, at whatever level (province → kelurahan).

## Install

The recommended path uses [mise](https://mise.jdx.dev/) for the Python toolchain
and [uv](https://github.com/astral-sh/uv) for dependencies. Either is optional —
any Python 3.12 environment with `pip install -e .` works.

```bash
# Option A: mise + uv (recommended)
mise install                # python 3.12, uv
uv sync

# Option B: plain pip
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Quick start

```bash
make geometries      # 00 — GADM → GeoJSON for Jabodetabek kelurahan
make population      # 01 — SP2020 population-density choropleth + PNG
make stations        # 02 — NOAA GSOD stations near Jakarta + warming rates
make bps-jabodetabek # 03 — nine BPS indicators across 13 Jabodetabek kab/kota
make bps-provinces   # 04 — nine BPS indicators across all 34 provinces
make all             # everything, in order
```

Or open a notebook interactively with `uv run marimo edit notebooks/<file>.py`.

## Worked examples

### Province-level choropleth (admin-1, all of Indonesia)

```python
from wilayah.admin import load_level

prov = load_level(level=1, cache_dir=...)
# ... join your indicator table on NAME_1 and write GeoJSON
```

Notebook `04_bps_provinces.py` does this end-to-end for nine BPS indicators.

### Population-density choropleth (admin-2)

```python
from wilayah.admin import JABODETABEK_SCOPE, polygons_for
from wilayah.bps import SP2020_JABODETABEK, attach_population

kab = polygons_for(level=2, scope=JABODETABEK_SCOPE, cache_dir=...)
enriched = attach_population(kab, SP2020_JABODETABEK)
enriched.to_file("jabodetabek_pop.geojson", driver="GeoJSON")
```

### Custom region

```python
# All of Bali at kecamatan level:
bali = polygons_for(level=3, provinces=["Bali"], cache_dir=...)

# Mebidangro (Greater Medan):
from wilayah.admin import MEBIDANGRO_SCOPE
medan = polygons_for(level=4, scope=MEBIDANGRO_SCOPE, cache_dir=...)
```

### Stations near a coordinate

```python
from wilayah.weather import stations_near, fetch_station, daily_to_annual

nearby = stations_near(lat=-7.25, lon=112.75, radius_km=40, country="ID",
                       min_record_years=30, cache_dir=...)
daily = fetch_station(nearby.iloc[0]["station_id"], 1973, 2024, cache_dir=...)
annual = daily_to_annual(daily)
```

## GADM admin-level reference

| Level | Indonesian term | English | ~ count |
| --- | --- | --- | --- |
| 1 | Provinsi | Province | 34 |
| 2 | Kabupaten / Kota | Regency / City | 514 |
| 3 | Kecamatan | District / Sub-district | 7 252 |
| 4 | Kelurahan / Desa | Village | 83 944 |

GADM 4.1 uses run-together names: `JakartaRaya`, `JawaBarat`, `BangkaBelitung`.
Province + kabupaten/kota combos are easy to discover with:

```python
from wilayah.admin import load_level
gdf = load_level(level=2, cache_dir=...)
print(gdf[gdf["NAME_1"] == "Bali"]["NAME_2"].unique())
```

> GADM 4.1 predates the 2022 split of Papua into six provinces, so this ships
> with the original 34-province scheme — matching most BPS multi-year tables.

## Recommended BPS datasets for choropleths

Indicators that are kabupaten- or kelurahan-level, publicly downloadable, and
tell a real story when mapped. Most live under [bps.go.id](https://www.bps.go.id)
in the **Statistics Table** browser; SP2020 census data lives at
[sensus.bps.go.id](https://sensus.bps.go.id).

### Population + demographics

* **Sensus Penduduk 2020 (SP2020)** — total population per kelurahan/desa. The
  bundled fixture covers Jabodetabek admin-2; extend by downloading per-kabupaten
  XLS from sensus.bps.go.id. (`wilayah.bps.SP2020_JABODETABEK`)
* **Kepadatan Penduduk** — density per km². Derive from SP2020 + GADM area.
* **Jumlah Rumah Tangga** — household counts.

### Economic + welfare

* **Indeks Pembangunan Manusia (IPM)** — Human Development Index per kabupaten.
* **Persentase Penduduk Miskin (P0)** — poverty headcount per kab/kota.
* **Tingkat Pengangguran Terbuka (TPT)** — open unemployment rate.
* **Gini ratio** — income inequality, annual SUSENAS.
* **PDRB per Kapita** — GDP per capita per kabupaten.

### Infrastructure (PODES — village-level, every ~3 years)

* **Akses Air Bersih** — % households with clean water access.
* **Akses Sanitasi Layak** — % households with safe sanitation.
* **Akses Listrik PLN** — electrification rate.
* **Jarak ke Fasilitas Kesehatan / Sekolah** — distance to nearest facility.
* **Jenis Permukaan Jalan** — road surface quality.

### Climate + disaster

* **Curah Hujan** — annual rainfall per stasiun (BMKG, mirrored by BPS).
* **Kejadian Bencana Alam** — natural disaster events per kabupaten.

### Health (Kemenkes, not BPS, but complementary)

* **SSGI Stunting** — child stunting prevalence per kab/kota.

## Other useful Indonesia data sources

| Source | What | Notes |
| --- | --- | --- |
| **HOT-OSM** (`data.humdata.org`) | Building footprints, road network | High-res, kelurahan-aggregable |
| **WorldPop** | 100m gridded population | Use `rasterio` + `geopandas.sjoin` for per-polygon totals |
| **MERIT-DEM** | 90m elevation grid | Good for "low-elevation kelurahan" overlays |
| **SRTM via NASA Earthdata** | 30m elevation | Needs Earthdata account |
| **OpenAQ** | Air-quality station data | Public API, real-time PM2.5 |
| **KPU OpenData** | Election results | Per-TPS / per-kelurahan |
| **PetaBencana** | Crowd-sourced flood reports | Real-time, JSON API |

## Layout

```
wilayah/
├── src/wilayah/          # importable helpers
│   ├── admin.py          # GADM polygons + filters
│   ├── bps.py            # BPS demographic fixtures + join helpers
│   ├── coastline.py      # Natural Earth coastline/land/rivers
│   ├── waterways.py      # OSM Overpass (rivers, roads, buildings)
│   └── weather.py        # NOAA GSOD station data
├── notebooks/            # marimo notebooks (git-friendly .py)
│   ├── 00_setup_admin_polygons.py
│   ├── 01_population_choropleth.py
│   ├── 02_weather_stations_map.py
│   ├── 03_bps_multi_indicator.py     # 9 indicators × Jabodetabek
│   └── 04_bps_provinces.py           # 9 indicators × 34 provinces
├── examples/             # short usage scripts
├── tests/                # pytest smoke tests
└── data/
    ├── raw/              # gitignored — downloaded caches
    └── processed/        # gitignored — GeoJSON / PNG outputs
```

## Contributing

Contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for the gist.
For substantive work (new fetcher modules, BPS API client, PODES wiring),
open an issue first to coordinate.

## Citing

If this toolkit shows up in published work:

```
Tutty, C. (2026). wilayah: an auth-free Indonesian sub-national
geodata toolkit. https://github.com/tuttinator/wilayah
```

## Disclaimer

Indicator values bundled in `wilayah.bps` and in the notebook fixtures are
hand-curated snapshots c. 2022–2023 from BPS publications. They're correct to
first order and useful for development / demos, but **re-pull from
[bps.go.id](https://www.bps.go.id) before quoting any specific number in
published work.** A live BPS Web API client is on the roadmap.

GADM 4.1 polygons lag administrative changes (pemekaran) by 12–24 months. If
that matters for your use case, supplement with the latest Kemendagri shapefile.

## Licences

* This repo's code: MIT (see [LICENSE](LICENSE)).
* GADM: free for academic / non-commercial use; check [terms](https://gadm.org/license.html) for commercial use.
* Natural Earth: public domain.
* OpenStreetMap: ODbL — attribution required if you ship derived map tiles.
* NOAA GSOD: U.S. government public domain.
* BPS: public-sector open data, attribution required.
* SSGI (Kemenkes): public, attribution required.

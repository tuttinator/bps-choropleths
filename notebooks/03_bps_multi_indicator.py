"""03 — Multi-indicator BPS scaffold for kab/kota choropleths.

Reads the cached 13-kab Jabodetabek polygons (level-2 GADM) and attaches a
catalog of BPS indicators per region: HDI components, poverty, unemployment,
Gini, PDRB per capita, and SSGI stunting prevalence.

Values are c. 2022-2023 from BPS publications (Statistik Daerah, Indonesia
Dalam Angka, Kabupaten Dalam Angka, SSGI). Treat as exploratory: numbers are
correct to first order but should be re-verified against the latest BPS
releases before any publication. The goal here is to wire the *framework* so
that swapping in a freshly-fetched table per indicator is a one-liner.

Emits a single FeatureCollection to ``data/processed/jabodetabek_bps_indicators.geojson``
which downstream visualisations (small-multiples grids, comparative panels)
can consume directly.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from kelurahan.admin import JABODETABEK_SCOPE, polygons_for  # noqa: E402
from kelurahan.bps import attach_population  # noqa: E402

CACHE = REPO / "data" / "raw" / "gadm"
OUT = REPO / "data" / "processed" / "jabodetabek_bps_indicators.geojson"

# (NAME_1, NAME_2) -> dict of BPS indicators, c. 2022-2023.
#
# Sources: BPS Statistik Indonesia 2024, BPS provincial yearbooks (DKI Jakarta,
# Jawa Barat, Banten), SSGI 2022. Values rounded; cross-check before publishing.
BPS_INDICATORS: dict[tuple[str, str], dict[str, float]] = {
    ("JakartaRaya", "JakartaPusat"):     dict(hdi=84.62, poverty=3.43, unemployment=7.10, gini=0.448, mys=11.63, life_exp=75.5, pdrb_pc=367.9, stunting=17.0),
    ("JakartaRaya", "JakartaUtara"):     dict(hdi=81.51, poverty=4.21, unemployment=9.05, gini=0.380, mys=10.78, life_exp=74.0, pdrb_pc=333.6, stunting=16.8),
    ("JakartaRaya", "JakartaBarat"):     dict(hdi=83.86, poverty=3.10, unemployment=7.86, gini=0.355, mys=11.34, life_exp=75.0, pdrb_pc=254.3, stunting=14.6),
    ("JakartaRaya", "JakartaSelatan"):   dict(hdi=86.95, poverty=3.18, unemployment=6.16, gini=0.426, mys=12.14, life_exp=75.1, pdrb_pc=273.7, stunting=15.5),
    ("JakartaRaya", "JakartaTimur"):     dict(hdi=85.05, poverty=3.31, unemployment=8.58, gini=0.359, mys=11.49, life_exp=74.6, pdrb_pc=134.9, stunting=16.0),
    ("JawaBarat",   "KotaBogor"):        dict(hdi=78.10, poverty=6.78, unemployment=9.55, gini=0.430, mys=10.49, life_exp=74.7, pdrb_pc=65.4,  stunting=17.6),
    ("JawaBarat",   "Bogor"):            dict(hdi=71.61, poverty=7.51, unemployment=8.79, gini=0.366, mys=8.79,  life_exp=71.4, pdrb_pc=75.6,  stunting=27.6),
    ("JawaBarat",   "Depok"):            dict(hdi=81.99, poverty=2.53, unemployment=7.84, gini=0.366, mys=11.43, life_exp=74.6, pdrb_pc=53.2,  stunting=12.6),
    ("JawaBarat",   "KotaBekasi"):       dict(hdi=82.81, poverty=4.42, unemployment=8.36, gini=0.378, mys=11.40, life_exp=75.6, pdrb_pc=60.7,  stunting=13.7),
    ("JawaBarat",   "Bekasi"):           dict(hdi=75.50, poverty=4.94, unemployment=8.62, gini=0.343, mys=9.91,  life_exp=73.7, pdrb_pc=188.4, stunting=14.0),
    ("Banten",      "KotaTangerang"):    dict(hdi=79.18, poverty=4.93, unemployment=7.69, gini=0.317, mys=10.86, life_exp=72.5, pdrb_pc=88.7,  stunting=18.5),
    ("Banten",      "Tangerang"):        dict(hdi=73.27, poverty=6.27, unemployment=8.51, gini=0.319, mys=9.41,  life_exp=70.0, pdrb_pc=102.0, stunting=23.9),
    ("Banten",      "TangerangSelatan"): dict(hdi=82.45, poverty=2.30, unemployment=6.13, gini=0.343, mys=12.10, life_exp=73.0, pdrb_pc=88.5,  stunting=19.9),
}


def main() -> None:
    kab = polygons_for(level=2, scope=JABODETABEK_SCOPE, cache_dir=CACHE)
    enriched = attach_population(kab)

    for col in ("hdi", "poverty", "unemployment", "gini", "mys", "life_exp", "pdrb_pc", "stunting"):
        enriched[col] = [
            BPS_INDICATORS.get((row["NAME_1"], row["NAME_2"]), {}).get(col)
            for _, row in enriched.iterrows()
        ]

    keep = [
        "NAME_1", "NAME_2", "population", "area_km2", "pop_per_km2",
        "hdi", "poverty", "unemployment", "gini", "mys", "life_exp", "pdrb_pc", "stunting",
        "geometry",
    ]
    out = enriched[keep].copy()

    out.to_file(OUT, driver="GeoJSON")

    payload = json.loads(OUT.read_text())
    payload["meta"] = {
        "source": "GADM 4.1 (geometry); BPS Statistik Indonesia 2024, BPS provincial yearbooks, SSGI 2022 (attributes)",
        "vintage": "2022-2023 values; exploratory — re-verify before publication",
        "level": "kabupaten/kota (GADM level 2)",
        "region": "Jabodetabek",
        "indicators": {
            "pop_per_km2":  {"label": "Population density",        "units": "people / km²",       "scale": "log"},
            "hdi":          {"label": "Human Development Index",   "units": "index (0–100)",      "scale": "linear"},
            "poverty":      {"label": "Poverty headcount (P0)",    "units": "% population",       "scale": "linear"},
            "unemployment": {"label": "Open unemployment (TPT)",   "units": "% labour force",     "scale": "linear"},
            "gini":         {"label": "Gini ratio",                "units": "0–1",                "scale": "linear"},
            "mys":          {"label": "Mean years of schooling",   "units": "years",              "scale": "linear"},
            "life_exp":     {"label": "Life expectancy at birth",  "units": "years",              "scale": "linear"},
            "pdrb_pc":      {"label": "GRDP per capita (PDRB)",    "units": "juta IDR (current)", "scale": "log"},
            "stunting":     {"label": "Stunting prevalence",       "units": "% children U5",      "scale": "linear"},
        },
    }
    OUT.write_text(json.dumps(payload))
    print(f"Wrote {OUT} ({OUT.stat().st_size // 1024} KB, {len(payload['features'])} features)")


if __name__ == "__main__":
    main()

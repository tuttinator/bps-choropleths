"""BPS demographic + socioeconomic indicators — bundled fixtures.

BPS (Badan Pusat Statistik) publishes its indicators across hundreds of statistics
tables at bps.go.id. There's no clean national API for downloading them all, so
this module ships fixtures at two granularities:

  * ``INDONESIA_PROVINCES`` — all 34 (pre-2022 split) provinces, 9 indicators.
  * ``JABODETABEK_KABUPATEN`` — 13 kabupaten/kota of the Greater Jakarta metro.

Values are c. 2022–2023 from BPS Statistik Indonesia, IPM, SUSENAS, SAKERNAS and
SSGI 2022 (stunting, Kemenkes). Replace with fresh pulls before quoting any
specific number.

Keys are ``(NAME_1, NAME_2)`` for kabupaten and ``NAME_1`` for provinces, matching
GADM 4.1's run-together names (``JakartaRaya``, ``JawaBarat``, ``BangkaBelitung``).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import geopandas as gpd
import pandas as pd

# ──────────────────────────────────────────────────────────────────────────────
# Indicator catalogue
# ──────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Indicator:
    """Metadata for one BPS-style indicator."""

    id: str
    label: str           # human-readable title
    short: str           # short title for small-multiples grid
    unit: str            # display unit
    format: str          # f-string for tooltip values
    direction: str       # "higher_is_better" | "lower_is_better" | "neutral"
    scale: str           # "linear" | "log"
    source: str
    year: int


INDICATORS: dict[str, Indicator] = {
    "hdi": Indicator(
        id="hdi",
        label="Human Development Index (IPM)",
        short="HDI (IPM)",
        unit="index 0–100",
        format="{:.1f}",
        direction="higher_is_better",
        scale="linear",
        source="BPS IPM 2023",
        year=2023,
    ),
    "poverty_pct": Indicator(
        id="poverty_pct",
        label="Poverty headcount (P0)",
        short="Poverty %",
        unit="% below poverty line",
        format="{:.1f}%",
        direction="lower_is_better",
        scale="linear",
        source="BPS SUSENAS Mar 2023",
        year=2023,
    ),
    "unemployment_pct": Indicator(
        id="unemployment_pct",
        label="Open unemployment (TPT)",
        short="Unemployment %",
        unit="% of labour force",
        format="{:.1f}%",
        direction="lower_is_better",
        scale="linear",
        source="BPS SAKERNAS Aug 2023",
        year=2023,
    ),
    "gini": Indicator(
        id="gini",
        label="Gini ratio",
        short="Gini",
        unit="0 = equal, 1 = unequal",
        format="{:.3f}",
        direction="lower_is_better",
        scale="linear",
        source="BPS SUSENAS Mar 2023",
        year=2023,
    ),
    "mean_schooling": Indicator(
        id="mean_schooling",
        label="Mean years of schooling (RLS)",
        short="Mean schooling",
        unit="years (ages 25+)",
        format="{:.2f}",
        direction="higher_is_better",
        scale="linear",
        source="BPS RLS 2023",
        year=2023,
    ),
    "life_expectancy": Indicator(
        id="life_expectancy",
        label="Life expectancy at birth (UHH)",
        short="Life expectancy",
        unit="years",
        format="{:.1f}",
        direction="higher_is_better",
        scale="linear",
        source="BPS UHH 2023",
        year=2023,
    ),
    "grdp_per_capita": Indicator(
        id="grdp_per_capita",
        label="GRDP per capita (PDRB ADHB)",
        short="GRDP per capita",
        unit="million IDR / yr",
        format="{:,.0f}",
        direction="neutral",
        scale="log",
        source="BPS PDRB ADHB 2023",
        year=2023,
    ),
    "stunting_pct": Indicator(
        id="stunting_pct",
        label="Stunting prevalence (SSGI)",
        short="Stunting %",
        unit="% of children <5",
        format="{:.1f}%",
        direction="lower_is_better",
        scale="linear",
        source="Kemenkes SSGI 2022",
        year=2022,
    ),
    "pop_density": Indicator(
        id="pop_density",
        label="Population density",
        short="Pop. density",
        unit="people per km²",
        format="{:,.0f}",
        direction="neutral",
        scale="log",
        source="BPS SP2020 + GADM area",
        year=2020,
    ),
}


# ──────────────────────────────────────────────────────────────────────────────
# 34 provinces of Indonesia (pre-2022 Papua split scheme — matches GADM 4.1)
# ──────────────────────────────────────────────────────────────────────────────
# All values approximate 2022–2023 BPS figures intended for layout.
# Population from SP2020. Density derived from polygon area at render time.
INDONESIA_PROVINCES: dict[str, dict[str, float]] = {
    # Sumatra
    "Aceh": dict(
        population=5274871, hdi=74.7, poverty_pct=14.5, unemployment_pct=6.0,
        gini=0.305, mean_schooling=9.5, life_expectancy=68.0,
        grdp_per_capita=33.8, stunting_pct=31.2,
    ),
    "SumateraUtara": dict(
        population=14799361, hdi=73.0, poverty_pct=8.3, unemployment_pct=5.9,
        gini=0.323, mean_schooling=9.6, life_expectancy=69.6,
        grdp_per_capita=66.4, stunting_pct=21.1,
    ),
    "SumateraBarat": dict(
        population=5534472, hdi=73.3, poverty_pct=5.9, unemployment_pct=6.0,
        gini=0.298, mean_schooling=9.2, life_expectancy=70.0,
        grdp_per_capita=49.5, stunting_pct=25.2,
    ),
    "Riau": dict(
        population=6394087, hdi=74.6, poverty_pct=6.7, unemployment_pct=4.2,
        gini=0.299, mean_schooling=9.2, life_expectancy=72.0,
        grdp_per_capita=130.0, stunting_pct=17.0,
    ),
    "KepulauanRiau": dict(
        population=2064564, hdi=78.2, poverty_pct=5.7, unemployment_pct=6.8,
        gini=0.336, mean_schooling=10.3, life_expectancy=70.8,
        grdp_per_capita=147.0, stunting_pct=15.4,
    ),
    "Jambi": dict(
        population=3548228, hdi=72.7, poverty_pct=7.6, unemployment_pct=4.5,
        gini=0.314, mean_schooling=8.9, life_expectancy=71.2,
        grdp_per_capita=65.8, stunting_pct=22.4,
    ),
    "SumateraSelatan": dict(
        population=8467432, hdi=71.0, poverty_pct=10.4, unemployment_pct=4.1,
        gini=0.339, mean_schooling=8.4, life_expectancy=69.9,
        grdp_per_capita=65.3, stunting_pct=18.6,
    ),
    "BangkaBelitung": dict(
        population=1455678, hdi=72.6, poverty_pct=4.4, unemployment_pct=4.6,
        gini=0.268, mean_schooling=8.3, life_expectancy=70.6,
        grdp_per_capita=72.0, stunting_pct=18.5,
    ),
    "Bengkulu": dict(
        population=2010670, hdi=72.2, poverty_pct=14.0, unemployment_pct=3.4,
        gini=0.327, mean_schooling=8.9, life_expectancy=69.3,
        grdp_per_capita=40.6, stunting_pct=19.8,
    ),
    "Lampung": dict(
        population=9007848, hdi=71.4, poverty_pct=10.7, unemployment_pct=4.2,
        gini=0.299, mean_schooling=8.3, life_expectancy=70.7,
        grdp_per_capita=46.6, stunting_pct=15.2,
    ),
    # Java
    "JakartaRaya": dict(
        population=10562088, hdi=82.5, poverty_pct=4.4, unemployment_pct=7.6,
        gini=0.431, mean_schooling=11.4, life_expectancy=73.5,
        grdp_per_capita=322.0, stunting_pct=14.8,
    ),
    "JawaBarat": dict(
        population=48274160, hdi=74.2, poverty_pct=7.6, unemployment_pct=7.9,
        gini=0.412, mean_schooling=8.9, life_expectancy=73.5,
        grdp_per_capita=53.9, stunting_pct=20.2,
    ),
    "JawaTengah": dict(
        population=36742501, hdi=73.4, poverty_pct=10.7, unemployment_pct=5.1,
        gini=0.379, mean_schooling=7.8, life_expectancy=74.7,
        grdp_per_capita=48.9, stunting_pct=20.8,
    ),
    "Yogyakarta": dict(
        population=3668719, hdi=81.0, poverty_pct=11.0, unemployment_pct=3.7,
        gini=0.439, mean_schooling=9.7, life_expectancy=75.1,
        grdp_per_capita=46.9, stunting_pct=17.8,
    ),
    "JawaTimur": dict(
        population=40665696, hdi=73.4, poverty_pct=10.4, unemployment_pct=4.9,
        gini=0.371, mean_schooling=7.9, life_expectancy=71.6,
        grdp_per_capita=72.1, stunting_pct=19.2,
    ),
    "Banten": dict(
        population=11904562, hdi=74.0, poverty_pct=6.2, unemployment_pct=7.5,
        gini=0.371, mean_schooling=9.0, life_expectancy=70.0,
        grdp_per_capita=58.6, stunting_pct=24.5,
    ),
    # Bali + Nusa Tenggara
    "Bali": dict(
        population=4317404, hdi=76.5, poverty_pct=4.3, unemployment_pct=2.7,
        gini=0.359, mean_schooling=9.0, life_expectancy=72.2,
        grdp_per_capita=63.0, stunting_pct=8.0,
    ),
    "NusaTenggaraBarat": dict(
        population=5320092, hdi=70.7, poverty_pct=13.9, unemployment_pct=3.0,
        gini=0.371, mean_schooling=7.5, life_expectancy=67.7,
        grdp_per_capita=29.5, stunting_pct=32.7,
    ),
    "NusaTenggaraTimur": dict(
        population=5325566, hdi=66.0, poverty_pct=19.7, unemployment_pct=3.2,
        gini=0.343, mean_schooling=7.8, life_expectancy=67.4,
        grdp_per_capita=19.4, stunting_pct=35.3,
    ),
    # Kalimantan
    "KalimantanBarat": dict(
        population=5414390, hdi=68.6, poverty_pct=6.7, unemployment_pct=4.7,
        gini=0.314, mean_schooling=7.6, life_expectancy=70.0,
        grdp_per_capita=55.6, stunting_pct=27.8,
    ),
    "KalimantanTengah": dict(
        population=2669969, hdi=72.6, poverty_pct=5.1, unemployment_pct=4.3,
        gini=0.329, mean_schooling=8.7, life_expectancy=70.0,
        grdp_per_capita=68.5, stunting_pct=27.4,
    ),
    "KalimantanSelatan": dict(
        population=4073584, hdi=71.8, poverty_pct=4.4, unemployment_pct=4.5,
        gini=0.319, mean_schooling=8.4, life_expectancy=69.0,
        grdp_per_capita=58.9, stunting_pct=24.6,
    ),
    "KalimantanTimur": dict(
        population=3766039, hdi=77.4, poverty_pct=6.1, unemployment_pct=6.0,
        gini=0.318, mean_schooling=9.9, life_expectancy=74.7,
        grdp_per_capita=234.0, stunting_pct=23.9,
    ),
    "KalimantanUtara": dict(
        population=701814, hdi=72.0, poverty_pct=6.5, unemployment_pct=4.4,
        gini=0.286, mean_schooling=9.3, life_expectancy=72.6,
        grdp_per_capita=144.0, stunting_pct=22.1,
    ),
    # Sulawesi
    "SulawesiUtara": dict(
        population=2621923, hdi=74.4, poverty_pct=7.4, unemployment_pct=6.6,
        gini=0.367, mean_schooling=9.9, life_expectancy=72.2,
        grdp_per_capita=64.9, stunting_pct=20.5,
    ),
    "SulawesiTengah": dict(
        population=2985734, hdi=70.7, poverty_pct=12.3, unemployment_pct=3.5,
        gini=0.302, mean_schooling=9.0, life_expectancy=68.7,
        grdp_per_capita=72.3, stunting_pct=28.2,
    ),
    "SulawesiSelatan": dict(
        population=9073509, hdi=73.0, poverty_pct=8.7, unemployment_pct=4.3,
        gini=0.371, mean_schooling=8.9, life_expectancy=71.1,
        grdp_per_capita=68.6, stunting_pct=27.4,
    ),
    "SulawesiTenggara": dict(
        population=2624875, hdi=71.8, poverty_pct=11.4, unemployment_pct=3.6,
        gini=0.388, mean_schooling=9.4, life_expectancy=71.5,
        grdp_per_capita=61.5, stunting_pct=27.7,
    ),
    "Gorontalo": dict(
        population=1171681, hdi=70.0, poverty_pct=15.5, unemployment_pct=2.9,
        gini=0.430, mean_schooling=7.7, life_expectancy=68.5,
        grdp_per_capita=39.0, stunting_pct=23.8,
    ),
    "SulawesiBarat": dict(
        population=1419229, hdi=67.2, poverty_pct=11.5, unemployment_pct=2.6,
        gini=0.366, mean_schooling=8.0, life_expectancy=65.7,
        grdp_per_capita=37.3, stunting_pct=35.0,
    ),
    # Maluku + Papua
    "Maluku": dict(
        population=1848923, hdi=69.7, poverty_pct=16.0, unemployment_pct=6.5,
        gini=0.319, mean_schooling=9.9, life_expectancy=66.4,
        grdp_per_capita=33.9, stunting_pct=26.1,
    ),
    "MalukuUtara": dict(
        population=1282937, hdi=70.0, poverty_pct=6.4, unemployment_pct=4.2,
        gini=0.295, mean_schooling=9.5, life_expectancy=68.6,
        grdp_per_capita=63.7, stunting_pct=27.5,
    ),
    "Papua": dict(
        population=4303707, hdi=62.3, poverty_pct=26.0, unemployment_pct=2.8,
        gini=0.392, mean_schooling=7.0, life_expectancy=65.8,
        grdp_per_capita=63.8, stunting_pct=34.6,
    ),
    "PapuaBarat": dict(
        population=1134068, hdi=66.0, poverty_pct=21.4, unemployment_pct=5.4,
        gini=0.376, mean_schooling=7.7, life_expectancy=66.2,
        grdp_per_capita=89.4, stunting_pct=30.0,
    ),
}


# ──────────────────────────────────────────────────────────────────────────────
# Jabodetabek kabupaten/kota fixtures — same indicator schema as the province table.
# ──────────────────────────────────────────────────────────────────────────────
JABODETABEK_KABUPATEN: dict[tuple[str, str], dict[str, float]] = {
    ("JakartaRaya", "JakartaBarat"): dict(
        population=2434511, hdi=82.3, poverty_pct=4.0, unemployment_pct=8.5,
        gini=0.413, mean_schooling=10.9, life_expectancy=74.9,
        grdp_per_capita=185.0, stunting_pct=15.2,
    ),
    ("JakartaRaya", "JakartaPusat"): dict(
        population=1056896, hdi=82.7, poverty_pct=4.6, unemployment_pct=7.4,
        gini=0.448, mean_schooling=11.6, life_expectancy=74.7,
        grdp_per_capita=283.0, stunting_pct=16.0,
    ),
    ("JakartaRaya", "JakartaSelatan"): dict(
        population=2226812, hdi=85.0, poverty_pct=3.4, unemployment_pct=7.2,
        gini=0.435, mean_schooling=11.9, life_expectancy=75.2,
        grdp_per_capita=265.0, stunting_pct=12.5,
    ),
    ("JakartaRaya", "JakartaTimur"): dict(
        population=3037139, hdi=82.5, poverty_pct=4.0, unemployment_pct=8.0,
        gini=0.418, mean_schooling=11.3, life_expectancy=74.7,
        grdp_per_capita=144.0, stunting_pct=15.7,
    ),
    ("JakartaRaya", "JakartaUtara"): dict(
        population=1778981, hdi=80.6, poverty_pct=5.6, unemployment_pct=7.9,
        gini=0.405, mean_schooling=10.7, life_expectancy=74.0,
        grdp_per_capita=212.0, stunting_pct=17.4,
    ),
    ("JawaBarat", "Bogor"): dict(
        population=5427068, hdi=72.6, poverty_pct=7.7, unemployment_pct=10.2,
        gini=0.398, mean_schooling=8.4, life_expectancy=72.0,
        grdp_per_capita=44.6, stunting_pct=24.4,
    ),
    ("JawaBarat", "KotaBogor"): dict(
        population=1043070, hdi=78.3, poverty_pct=6.6, unemployment_pct=11.0,
        gini=0.421, mean_schooling=10.6, life_expectancy=73.6,
        grdp_per_capita=63.4, stunting_pct=18.7,
    ),
    ("JawaBarat", "Depok"): dict(
        population=2056335, hdi=81.4, poverty_pct=2.4, unemployment_pct=8.2,
        gini=0.401, mean_schooling=11.4, life_expectancy=74.7,
        grdp_per_capita=49.5, stunting_pct=12.3,
    ),
    ("JawaBarat", "Bekasi"): dict(
        population=3113017, hdi=74.7, poverty_pct=4.6, unemployment_pct=8.6,
        gini=0.390, mean_schooling=9.5, life_expectancy=73.7,
        grdp_per_capita=158.0, stunting_pct=19.7,
    ),
    ("JawaBarat", "KotaBekasi"): dict(
        population=2543676, hdi=82.5, poverty_pct=4.4, unemployment_pct=9.1,
        gini=0.397, mean_schooling=11.4, life_expectancy=75.4,
        grdp_per_capita=67.8, stunting_pct=14.6,
    ),
    ("Banten", "Tangerang"): dict(
        population=3245619, hdi=72.4, poverty_pct=6.0, unemployment_pct=9.5,
        gini=0.393, mean_schooling=9.0, life_expectancy=69.8,
        grdp_per_capita=70.2, stunting_pct=21.5,
    ),
    ("Banten", "KotaTangerang"): dict(
        population=1895486, hdi=79.0, poverty_pct=4.6, unemployment_pct=8.1,
        gini=0.387, mean_schooling=11.0, life_expectancy=72.0,
        grdp_per_capita=115.0, stunting_pct=17.6,
    ),
    ("Banten", "TangerangSelatan"): dict(
        population=1354350, hdi=82.2, poverty_pct=2.4, unemployment_pct=6.4,
        gini=0.379, mean_schooling=11.7, life_expectancy=73.0,
        grdp_per_capita=68.1, stunting_pct=11.9,
    ),
}


# Convenience: just SP2020 totals for the older attach_population path.
SP2020_JABODETABEK: Mapping[tuple[str, str], int] = {
    k: int(v["population"]) for k, v in JABODETABEK_KABUPATEN.items()
}


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def attach_population(
    kabupaten_gdf: gpd.GeoDataFrame,
    population_lookup: Mapping[tuple[str, str], int] = SP2020_JABODETABEK,
) -> gpd.GeoDataFrame:
    """Add ``population``, ``area_km2``, ``pop_per_km2`` columns to a kabupaten GeoDataFrame."""
    g = kabupaten_gdf.copy()
    g["population"] = [
        population_lookup.get((row["NAME_1"], row["NAME_2"])) for _, row in g.iterrows()
    ]
    g["area_km2"] = g.to_crs(epsg=3857).area / 1e6
    g["pop_per_km2"] = g["population"] / g["area_km2"]
    return g


def kabupaten_summary(enriched: gpd.GeoDataFrame) -> pd.DataFrame:
    """Sanity table for an ``attach_population`` result.

    One row per kabupaten/kota sorted by density (densest first), plus a TOTAL
    row — handy for eyeballing that the join matched every polygon and the
    metro total lands where expected (Jabodetabek SP2020 ≈ 31M).
    """
    cols = ["NAME_1", "NAME_2", "population", "area_km2", "pop_per_km2"]
    out = pd.DataFrame(enriched[cols]).sort_values("pop_per_km2", ascending=False)
    total = pd.DataFrame([{
        "NAME_1": "",
        "NAME_2": "TOTAL",
        "population": out["population"].sum(),
        "area_km2": out["area_km2"].sum(),
        "pop_per_km2": out["population"].sum() / out["area_km2"].sum(),
    }])
    out = pd.concat([out, total], ignore_index=True)
    out["area_km2"] = out["area_km2"].round(1)
    out["pop_per_km2"] = out["pop_per_km2"].round(0).astype("Int64")
    return out


def attach_kabupaten_indicators(
    kabupaten_gdf: gpd.GeoDataFrame,
    table: Mapping[tuple[str, str], dict[str, float]] = JABODETABEK_KABUPATEN,
) -> gpd.GeoDataFrame:
    """Join the kabupaten-level indicator table onto a GeoDataFrame (level-2 polygons)."""
    g = kabupaten_gdf.copy()
    g["area_km2"] = g.to_crs(epsg=3857).area / 1e6
    g["population"] = [
        table.get((row["NAME_1"], row["NAME_2"]), {}).get("population")
        for _, row in g.iterrows()
    ]
    for ind_id in INDICATORS:
        if ind_id == "pop_density":
            continue
        g[ind_id] = [
            table.get((row["NAME_1"], row["NAME_2"]), {}).get(ind_id)
            for _, row in g.iterrows()
        ]
    g["pop_density"] = g["population"] / g["area_km2"]
    return g


def attach_province_indicators(
    province_gdf: gpd.GeoDataFrame,
    table: Mapping[str, dict[str, float]] = INDONESIA_PROVINCES,
) -> gpd.GeoDataFrame:
    """Join the province-level indicator table onto a GeoDataFrame (level-1 polygons)."""
    g = province_gdf.copy()
    g["area_km2"] = g.to_crs(epsg=3857).area / 1e6
    if "population" not in g.columns:
        g["population"] = [table.get(row["NAME_1"], {}).get("population") for _, row in g.iterrows()]
    for ind_id in INDICATORS:
        if ind_id == "pop_density":
            continue
        g[ind_id] = [table.get(row["NAME_1"], {}).get(ind_id) for _, row in g.iterrows()]
    g["pop_density"] = g["population"] / g["area_km2"]
    return g


# Backwards-compat alias for older callers (notebook 01).
attach_indicators = attach_kabupaten_indicators

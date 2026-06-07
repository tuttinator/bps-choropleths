"""04 — All-Indonesia province-level BPS scaffold.

Dissolves the cached IDN level-2 polygons up to 34 provinces, simplifies for
web delivery, and attaches a catalog of nine BPS indicators per province.

Values are c. 2022-2023 from BPS national publications (Statistik Indonesia
2024, IPM Kabupaten/Kota 2023, SUSENAS March 2023, SAKERNAS Aug 2023, SSGI
2022). Province aggregates are publicly cited and stable; treat as exploratory
but high-confidence at this grain.

Emits ``data/processed/indonesia_provinces_bps.geojson`` for the blog.

Note on Papua: GADM 4.1 predates the 2022 split into six provinces, so this
ships with the original 34-province scheme — matching the BPS reports that
still aggregate to the pre-split footprint.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from kelurahan.admin import load_level  # noqa: E402

CACHE = REPO / "data" / "raw" / "gadm"
OUT = REPO / "data" / "processed" / "indonesia_provinces_bps.geojson"

# Province population from SP2020 (BPS, decennial census 2020).
POPULATION_SP2020: dict[str, int] = {
    "Aceh": 5_274_871,
    "SumateraUtara": 14_799_361,
    "SumateraBarat": 5_534_472,
    "Riau": 6_394_087,
    "Jambi": 3_548_228,
    "SumateraSelatan": 8_467_432,
    "Bengkulu": 2_010_670,
    "Lampung": 9_007_848,
    "BangkaBelitung": 1_455_678,
    "KepulauanRiau": 2_064_564,
    "JakartaRaya": 10_562_088,
    "JawaBarat": 48_274_162,
    "JawaTengah": 36_516_035,
    "Yogyakarta": 3_668_719,
    "JawaTimur": 40_665_696,
    "Banten": 11_904_562,
    "Bali": 4_317_404,
    "NusaTenggaraBarat": 5_320_092,
    "NusaTenggaraTimur": 5_325_566,
    "KalimantanBarat": 5_414_390,
    "KalimantanTengah": 2_669_969,
    "KalimantanSelatan": 4_073_584,
    "KalimantanTimur": 3_766_039,
    "KalimantanUtara": 701_814,
    "SulawesiUtara": 2_621_923,
    "SulawesiTengah": 2_985_734,
    "SulawesiSelatan": 9_073_509,
    "SulawesiTenggara": 2_624_875,
    "Gorontalo": 1_171_681,
    "SulawesiBarat": 1_419_229,
    "Maluku": 1_848_923,
    "MalukuUtara": 1_282_937,
    "PapuaBarat": 1_134_068,
    "Papua": 4_303_707,
}

# Nine BPS indicators per province (c. 2022-2023). See module docstring for sources.
BPS_PROVINCE: dict[str, dict[str, float]] = {
    "Aceh":              dict(hdi=75.16, poverty=14.45, unemployment=6.03, gini=0.308, mys=9.86,  life_exp=69.95, pdrb_pc=51.7,  stunting=31.2),
    "SumateraUtara":     dict(hdi=73.55, poverty=8.15,  unemployment=5.89, gini=0.314, mys=9.79,  life_exp=69.45, pdrb_pc=67.0,  stunting=21.1),
    "SumateraBarat":     dict(hdi=75.64, poverty=5.95,  unemployment=5.94, gini=0.293, mys=9.34,  life_exp=70.20, pdrb_pc=56.9,  stunting=25.2),
    "Riau":              dict(hdi=75.27, poverty=6.68,  unemployment=4.23, gini=0.302, mys=9.49,  life_exp=71.78, pdrb_pc=159.0, stunting=17.0),
    "Jambi":             dict(hdi=73.21, poverty=7.58,  unemployment=4.53, gini=0.317, mys=8.93,  life_exp=71.39, pdrb_pc=79.1,  stunting=18.0),
    "SumateraSelatan":   dict(hdi=72.51, poverty=11.78, unemployment=4.11, gini=0.336, mys=8.49,  life_exp=70.20, pdrb_pc=79.4,  stunting=18.6),
    "Bengkulu":          dict(hdi=73.51, poverty=13.86, unemployment=3.39, gini=0.328, mys=9.16,  life_exp=69.85, pdrb_pc=45.4,  stunting=19.8),
    "Lampung":           dict(hdi=72.48, poverty=11.11, unemployment=4.23, gini=0.314, mys=8.35,  life_exp=70.85, pdrb_pc=58.5,  stunting=15.2),
    "BangkaBelitung":    dict(hdi=73.31, poverty=4.52,  unemployment=4.56, gini=0.262, mys=8.32,  life_exp=70.93, pdrb_pc=70.7,  stunting=18.5),
    "KepulauanRiau":     dict(hdi=79.07, poverty=5.69,  unemployment=7.16, gini=0.336, mys=10.30, life_exp=70.32, pdrb_pc=168.4, stunting=15.4),
    "JakartaRaya":       dict(hdi=83.55, poverty=4.44,  unemployment=6.53, gini=0.431, mys=11.46, life_exp=73.49, pdrb_pc=322.5, stunting=14.8),
    "JawaBarat":         dict(hdi=74.24, poverty=7.62,  unemployment=7.44, gini=0.425, mys=9.10,  life_exp=73.50, pdrb_pc=53.3,  stunting=20.2),
    "JawaTengah":        dict(hdi=73.39, poverty=10.77, unemployment=5.13, gini=0.369, mys=8.04,  life_exp=74.42, pdrb_pc=47.8,  stunting=20.8),
    "Yogyakarta":        dict(hdi=81.62, poverty=11.04, unemployment=3.69, gini=0.439, mys=9.99,  life_exp=75.13, pdrb_pc=48.1,  stunting=16.4),
    "JawaTimur":         dict(hdi=74.65, poverty=10.35, unemployment=4.88, gini=0.374, mys=8.10,  life_exp=71.74, pdrb_pc=73.3,  stunting=19.2),
    "Banten":            dict(hdi=75.77, poverty=6.17,  unemployment=7.52, gini=0.377, mys=9.32,  life_exp=70.31, pdrb_pc=64.7,  stunting=20.0),
    "Bali":              dict(hdi=78.01, poverty=4.25,  unemployment=2.69, gini=0.357, mys=9.40,  life_exp=72.39, pdrb_pc=61.2,  stunting=8.0),
    "NusaTenggaraBarat": dict(hdi=72.37, poverty=13.85, unemployment=2.80, gini=0.371, mys=7.58,  life_exp=66.55, pdrb_pc=26.8,  stunting=32.7),
    "NusaTenggaraTimur": dict(hdi=67.16, poverty=19.96, unemployment=3.14, gini=0.331, mys=7.92,  life_exp=67.69, pdrb_pc=24.9,  stunting=35.3),
    "KalimantanBarat":   dict(hdi=71.43, poverty=6.71,  unemployment=5.05, gini=0.314, mys=7.74,  life_exp=71.08, pdrb_pc=56.5,  stunting=27.8),
    "KalimantanTengah":  dict(hdi=73.32, poverty=5.11,  unemployment=4.10, gini=0.314, mys=9.06,  life_exp=69.81, pdrb_pc=87.1,  stunting=26.9),
    "KalimantanSelatan": dict(hdi=72.32, poverty=4.29,  unemployment=4.31, gini=0.310, mys=8.36,  life_exp=68.94, pdrb_pc=70.4,  stunting=24.6),
    "KalimantanTimur":   dict(hdi=78.20, poverty=6.11,  unemployment=5.31, gini=0.331, mys=10.05, life_exp=74.61, pdrb_pc=264.5, stunting=23.9),
    "KalimantanUtara":   dict(hdi=73.97, poverty=6.45,  unemployment=4.31, gini=0.282, mys=9.31,  life_exp=72.83, pdrb_pc=161.8, stunting=22.1),
    "SulawesiUtara":     dict(hdi=74.46, poverty=7.38,  unemployment=6.10, gini=0.366, mys=9.69,  life_exp=71.86, pdrb_pc=73.5,  stunting=20.5),
    "SulawesiTengah":    dict(hdi=71.66, poverty=12.41, unemployment=2.95, gini=0.319, mys=8.94,  life_exp=68.91, pdrb_pc=95.5,  stunting=28.2),
    "SulawesiSelatan":   dict(hdi=73.66, poverty=8.70,  unemployment=4.33, gini=0.371, mys=8.78,  life_exp=70.93, pdrb_pc=71.6,  stunting=27.2),
    "SulawesiTenggara":  dict(hdi=73.07, poverty=11.43, unemployment=3.66, gini=0.378, mys=9.50,  life_exp=71.78, pdrb_pc=73.3,  stunting=27.7),
    "Gorontalo":         dict(hdi=70.96, poverty=15.15, unemployment=3.07, gini=0.418, mys=7.99,  life_exp=69.51, pdrb_pc=47.4,  stunting=23.8),
    "SulawesiBarat":     dict(hdi=67.55, poverty=11.49, unemployment=2.27, gini=0.357, mys=7.95,  life_exp=65.59, pdrb_pc=49.4,  stunting=35.0),
    "Maluku":            dict(hdi=71.13, poverty=16.42, unemployment=6.31, gini=0.301, mys=10.07, life_exp=66.66, pdrb_pc=38.8,  stunting=26.1),
    "MalukuUtara":       dict(hdi=70.13, poverty=6.46,  unemployment=4.36, gini=0.286, mys=9.49,  life_exp=68.96, pdrb_pc=87.4,  stunting=26.1),
    "PapuaBarat":        dict(hdi=67.34, poverty=20.49, unemployment=5.38, gini=0.380, mys=7.99,  life_exp=66.34, pdrb_pc=99.1,  stunting=30.0),
    "Papua":             dict(hdi=61.39, poverty=26.03, unemployment=2.67, gini=0.391, mys=7.04,  life_exp=65.79, pdrb_pc=73.5,  stunting=34.6),
}


def main() -> None:
    kab = load_level(2, CACHE)

    # Dissolve kab/kota up to province level
    prov = kab.dissolve(by="NAME_1", as_index=False)[["NAME_1", "geometry"]]

    # Drop sub-polygons smaller than ~25 km² — invisible at country scale,
    # and archipelagic provinces (KepulauanRiau, MalukuUtara) ship thousands
    # of tiny islets that dominate vertex count without rendering visibly.
    from shapely.geometry import MultiPolygon

    def _keep_big_parts(geom, min_area_deg2: float = 0.0025):
        if isinstance(geom, MultiPolygon):
            parts = [p for p in geom.geoms if p.area >= min_area_deg2]
            if not parts:
                parts = [max(geom.geoms, key=lambda p: p.area)]
            return MultiPolygon(parts) if len(parts) > 1 else parts[0]
        return geom

    prov["geometry"] = prov["geometry"].map(_keep_big_parts)

    # Simplify for web delivery. 0.05° ≈ 5.5 km — fine at country-scale display.
    prov["geometry"] = prov["geometry"].simplify(tolerance=0.05, preserve_topology=True)

    # Equal-area for sensible km² (cylindrical equal-area centered on Indonesia)
    area_km2 = prov.set_geometry(prov["geometry"]).to_crs("+proj=cea +lat_ts=0 +lon_0=118").area / 1e6
    prov["area_km2"] = area_km2.values

    prov["population"] = prov["NAME_1"].map(POPULATION_SP2020)
    prov["pop_per_km2"] = prov["population"] / prov["area_km2"]

    for col in ("hdi", "poverty", "unemployment", "gini", "mys", "life_exp", "pdrb_pc", "stunting"):
        prov[col] = prov["NAME_1"].map(lambda n, c=col: BPS_PROVINCE.get(n, {}).get(c))

    prov = prov[
        ["NAME_1", "population", "area_km2", "pop_per_km2",
         "hdi", "poverty", "unemployment", "gini", "mys", "life_exp", "pdrb_pc", "stunting",
         "geometry"]
    ]

    prov.to_file(OUT, driver="GeoJSON")

    # Trim coordinate precision: 4 decimals ≈ 11m, plenty at country scale
    payload = json.loads(OUT.read_text())

    def _round_coords(obj):
        if isinstance(obj, list):
            if obj and isinstance(obj[0], (int, float)):
                return [round(float(c), 4) for c in obj]
            return [_round_coords(x) for x in obj]
        return obj

    for f in payload["features"]:
        f["geometry"]["coordinates"] = _round_coords(f["geometry"]["coordinates"])

    payload["meta"] = {
        "source": "GADM 4.1 (geometry, dissolved level-2 → level-1); BPS Statistik Indonesia 2024, IPM Kabupaten/Kota 2023, SUSENAS Mar-2023, SAKERNAS Aug-2023, SSGI 2022 (attributes)",
        "vintage": "2022–2023 values; pre-2022 34-province scheme (Papua not yet split)",
        "level": "province (GADM level 1)",
        "region": "Indonesia (all 34 provinces)",
        "indicators": {
            "pop_per_km2":  {"label": "Population density",       "units": "people / km²",       "scale": "log"},
            "hdi":          {"label": "Human Development Index",  "units": "index (0–100)",      "scale": "linear"},
            "poverty":      {"label": "Poverty headcount (P0)",   "units": "% population",       "scale": "linear"},
            "unemployment": {"label": "Open unemployment (TPT)",  "units": "% labour force",     "scale": "linear"},
            "gini":         {"label": "Gini ratio",               "units": "0–1",                "scale": "linear"},
            "mys":          {"label": "Mean years of schooling",  "units": "years",              "scale": "linear"},
            "life_exp":     {"label": "Life expectancy at birth", "units": "years",              "scale": "linear"},
            "pdrb_pc":      {"label": "GRDP per capita (PDRB)",   "units": "juta IDR (current)", "scale": "log"},
            "stunting":     {"label": "Stunting prevalence",      "units": "% children U5",      "scale": "linear"},
        },
    }
    OUT.write_text(json.dumps(payload))
    print(f"Wrote {OUT} ({OUT.stat().st_size // 1024} KB, {len(payload['features'])} provinces)")


if __name__ == "__main__":
    main()

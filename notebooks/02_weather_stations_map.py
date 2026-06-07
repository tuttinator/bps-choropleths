"""NOAA GSOD weather stations within a region — worked example.

For any region: look up WMO stations within X km of a centroid, fetch the longest
record, compute warming rates, emit a GeoJSON point set + station-level table.

Default: Greater Jakarta. Edit ``CENTROID`` / ``RADIUS_KM`` for elsewhere.
"""

import marimo

__generated_with = "0.23.6"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import sys
    from pathlib import Path

    REPO = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(REPO / "src"))

    import numpy as np
    import pandas as pd

    from wilayah.weather import daily_to_annual, fetch_station, stations_near

    return REPO, daily_to_annual, fetch_station, json, np, stations_near


@app.cell
def _(REPO):
    GSOD_CACHE = REPO / "data" / "raw" / "noaa_gsod"
    PROCESSED = REPO / "data" / "processed"
    PROCESSED.mkdir(parents=True, exist_ok=True)

    # Customise for your region
    CENTROID = {"lat": -6.21, "lon": 106.85}   # Jakarta
    RADIUS_KM = 60
    COUNTRY = "ID"
    MIN_YEARS = 30
    YEAR_START, YEAR_END = 1973, 2024
    OUT_NAME = "jakarta_stations.geojson"
    return (
        CENTROID,
        COUNTRY,
        GSOD_CACHE,
        MIN_YEARS,
        OUT_NAME,
        PROCESSED,
        RADIUS_KM,
        YEAR_END,
        YEAR_START,
    )


@app.cell
def _(CENTROID, COUNTRY, GSOD_CACHE, MIN_YEARS, RADIUS_KM, stations_near):
    nearby = stations_near(
        lat=CENTROID["lat"],
        lon=CENTROID["lon"],
        radius_km=RADIUS_KM,
        country=COUNTRY,
        min_record_years=MIN_YEARS,
        cache_dir=GSOD_CACHE,
    )
    print(f"  {len(nearby)} stations within {RADIUS_KM} km with ≥ {MIN_YEARS} yr records")
    print(nearby[["station_id", "name", "distance_km", "year_start", "year_end"]].head(15).to_string(index=False))
    return (nearby,)


@app.cell
def _(
    GSOD_CACHE,
    YEAR_END,
    YEAR_START,
    daily_to_annual,
    fetch_station,
    nearby,
    np,
):
    """For each station: fetch + aggregate + compute Tmin slope °C/decade."""
    rows = []
    for _, st in nearby.iterrows():
        try:
            daily = fetch_station(st["station_id"], YEAR_START, YEAR_END, GSOD_CACHE)
        except Exception as e:
            print(f"  ✗ {st['station_id']} {st['name']}: {e}")
            continue
        if daily.empty:
            continue
        annual = daily_to_annual(daily, min_days=300).dropna(how="all")
        if annual.empty:
            continue
        years = annual.index.to_numpy().astype(float)
        slope = None
        if annual["tmin"].notna().sum() >= 10:
            slope = float(
                np.polyfit(years[annual["tmin"].notna()],
                           annual["tmin"].dropna().to_numpy(), 1)[0] * 10
            )
        rows.append({
            "station_id": st["station_id"],
            "name": st["name"],
            "lat": st["lat"],
            "lon": st["lon"],
            "distance_km": round(float(st["distance_km"]), 2),
            "n_years": int(annual.notna().any(axis=1).sum()),
            "year_first": int(annual.index.min()),
            "year_last": int(annual.index.max()),
            "tmin_per_decade": slope,
        })
        print(f"  ✓ {st['station_id']} {st['name']}  Tmin: {slope}")
    return (rows,)


@app.cell
def _(OUT_NAME, PROCESSED, json, rows):
    fc = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
                "properties": r,
            }
            for r in rows
        ],
    }
    out = PROCESSED / OUT_NAME
    out.write_text(json.dumps(fc, indent=2))
    print(f"Wrote {out} ({out.stat().st_size / 1024:.1f} kB)")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()

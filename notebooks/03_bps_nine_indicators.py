"""Nine BPS indicators × Jabodetabek admin-2 → one combined GeoJSON for a small-multiples grid.

Earlier scaffold that emits ``data/processed/jabodetabek_bps_nine.json`` using the
``INDICATORS`` catalog + ``JABODETABEK_KABUPATEN`` fixture in ``kelurahan.bps``.

Superseded by ``03_bps_multi_indicator.py`` (different schema, used by the blog
post). Kept here for the worked-example path that uses the bundled Indicator
dataclass + attach_kabupaten_indicators helper.

Run: ``uv run python notebooks/03_bps_nine_indicators.py``
"""

import marimo

__generated_with = "0.10.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import sys
    from pathlib import Path

    REPO = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(REPO / "src"))

    from shapely.geometry import mapping

    from kelurahan.admin import JABODETABEK_SCOPE, polygons_for
    from kelurahan.bps import INDICATORS, attach_kabupaten_indicators

    return (
        INDICATORS,
        JABODETABEK_SCOPE,
        Path,
        REPO,
        attach_kabupaten_indicators,
        json,
        mapping,
        polygons_for,
    )


@app.cell
def _(REPO):
    GADM_CACHE = REPO / "data" / "raw" / "gadm"
    PROCESSED = REPO / "data" / "processed"
    PROCESSED.mkdir(parents=True, exist_ok=True)
    return GADM_CACHE, PROCESSED


@app.cell
def _(GADM_CACHE, JABODETABEK_SCOPE, attach_kabupaten_indicators, polygons_for):
    kab = polygons_for(level=2, scope=JABODETABEK_SCOPE, cache_dir=GADM_CACHE)
    enriched = attach_kabupaten_indicators(kab)
    print(f"  {len(enriched)} kabupaten enriched with {len([c for c in enriched.columns if c not in ('geometry',)])} columns")
    enriched["geometry"] = enriched.geometry.simplify(0.0005, preserve_topology=True)
    return (enriched,)


@app.cell
def _(INDICATORS, PROCESSED, enriched, json, mapping):
    feature_list = []
    for _, row in enriched.iterrows():
        props = {
            "name": row["NAME_2"],
            "kota": row["NAME_2"],
            "prov": row["NAME_1"],
            "area_km2": round(float(row["area_km2"]), 1),
        }
        for ind_id in INDICATORS:
            v = row.get(ind_id)
            props[ind_id] = None if v is None or (isinstance(v, float) and v != v) else float(v)
        feature_list.append(
            {"type": "Feature", "geometry": mapping(row.geometry), "properties": props}
        )

    bounds = enriched.total_bounds
    payload = {
        "bbox": [float(x) for x in bounds],
        "indicators": [
            {
                "id": ind.id,
                "label": ind.label,
                "short": ind.short,
                "unit": ind.unit,
                "format": ind.format,
                "direction": ind.direction,
                "source": ind.source,
                "year": ind.year,
            }
            for ind in INDICATORS.values()
        ],
        "kabupaten": {"type": "FeatureCollection", "features": feature_list},
    }
    out = PROCESSED / "jabodetabek_bps_nine.json"
    out.write_text(json.dumps(payload))
    print(f"Wrote {out} ({out.stat().st_size / 1024:.1f} kB)")
    return


if __name__ == "__main__":
    app.run()

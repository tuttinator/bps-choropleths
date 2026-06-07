"""Download GADM Indonesia (levels 1-4) and emit clipped GeoJSON for a chosen region.

Edit ``SCOPE`` / ``LEVEL`` at the top to target your own region. Default is Jabodetabek
kelurahan (admin-4) — Greater Jakarta metro.

Run: ``uv run python notebooks/00_setup_admin_polygons.py``
"""

import marimo

__generated_with = "0.23.6"
app = marimo.App(width="medium")


@app.cell
def _():
    import sys
    from pathlib import Path

    REPO = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(REPO / "src"))

    from wilayah.admin import JABODETABEK_SCOPE, polygons_for

    return JABODETABEK_SCOPE, REPO, polygons_for


@app.cell
def _(JABODETABEK_SCOPE, REPO):
    GADM_CACHE = REPO / "data" / "raw" / "gadm"
    PROCESSED = REPO / "data" / "processed"
    PROCESSED.mkdir(parents=True, exist_ok=True)

    # ↓↓↓ Customise this block for your region ↓↓↓
    SCOPE = JABODETABEK_SCOPE        # or {"BaliRaya": [...], ...} etc.
    LEVEL = 4                         # 1=province, 2=kabupaten, 3=kecamatan, 4=kelurahan
    OUT_NAME = "jabodetabek_kelurahan.geojson"
    # ↑↑↑ Customise this block ↑↑↑
    return GADM_CACHE, LEVEL, OUT_NAME, PROCESSED, SCOPE


@app.cell
def _(GADM_CACHE, LEVEL, OUT_NAME, PROCESSED, SCOPE, polygons_for):
    gdf = polygons_for(level=LEVEL, scope=SCOPE, cache_dir=GADM_CACHE)
    print(f"  {len(gdf)} polygons at level {LEVEL}")
    print(f"  Provinces: {sorted(gdf['NAME_1'].unique())}")
    print(f"  Kabupaten/kota count: {gdf['NAME_2'].nunique()}")

    out = PROCESSED / OUT_NAME
    gdf.to_file(out, driver="GeoJSON")
    print(f"Wrote {out} ({out.stat().st_size / 1024:.1f} kB)")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()

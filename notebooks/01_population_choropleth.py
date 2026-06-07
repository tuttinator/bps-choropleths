"""Population-density choropleth from BPS Sensus Penduduk 2020 — worked example.

Joins the bundled SP2020 Jabodetabek kabupaten totals (see ``wilayah.bps``) to
GADM admin-2 polygons, computes density per km², and emits a choropleth-ready
GeoJSON. Also writes a static PNG via matplotlib for a quick visual check.

To extend to all of Indonesia, replace ``SP2020_JABODETABEK`` with the full BPS
table you've downloaded — the rest of the pipeline is unchanged.

Run: ``uv run python notebooks/01_population_choropleth.py``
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

    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    from wilayah.admin import JABODETABEK_SCOPE, polygons_for
    from wilayah.bps import SP2020_JABODETABEK, attach_population, kabupaten_summary

    return (
        JABODETABEK_SCOPE,
        LinearSegmentedColormap,
        REPO,
        SP2020_JABODETABEK,
        attach_population,
        kabupaten_summary,
        plt,
        polygons_for,
    )


@app.cell
def _(REPO):
    GADM_CACHE = REPO / "data" / "raw" / "gadm"
    PROCESSED = REPO / "data" / "processed"
    PROCESSED.mkdir(parents=True, exist_ok=True)
    return GADM_CACHE, PROCESSED


@app.cell
def _(GADM_CACHE, JABODETABEK_SCOPE, polygons_for):
    """Load admin-2 (kabupaten/kota) polygons for Jabodetabek."""
    kab = polygons_for(level=2, scope=JABODETABEK_SCOPE, cache_dir=GADM_CACHE)
    print(f"  {len(kab)} kabupaten/kota loaded")
    return (kab,)


@app.cell
def _(SP2020_JABODETABEK, attach_population, kab, kabupaten_summary):
    """Join SP2020 population, compute density, print a sanity table."""
    enriched = attach_population(kab, SP2020_JABODETABEK)
    summary = kabupaten_summary(enriched)
    print(summary.to_string(index=False))
    return (enriched,)


@app.cell
def _(LinearSegmentedColormap, PROCESSED, enriched, plt):
    """Emit GeoJSON + a static PNG (matplotlib)."""
    geo_out = PROCESSED / "jabodetabek_population_density.geojson"
    enriched.to_file(geo_out, driver="GeoJSON")
    print(f"Wrote {geo_out} ({geo_out.stat().st_size / 1024:.1f} kB)")

    # Quick visual check
    fig, ax = plt.subplots(figsize=(8, 7))
    cmap = LinearSegmentedColormap.from_list(
        "pop", ["#F7F7F7", "#FECC5C", "#D7301F", "#7A2B1A"]
    )
    enriched.plot(
        column="pop_per_km2",
        cmap=cmap,
        legend=True,
        legend_kwds={"label": "Population per km² (SP2020)"},
        edgecolor="white",
        linewidth=0.3,
        ax=ax,
    )
    ax.set_title("Jabodetabek population density — Sensus Penduduk 2020")
    ax.set_axis_off()
    fig.tight_layout()
    png_out = PROCESSED / "jabodetabek_population_density.png"
    fig.savefig(png_out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {png_out} ({png_out.stat().st_size / 1024:.1f} kB)")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()

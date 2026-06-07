"""Natural Earth 10m coastline + land masks, cropped to any bbox."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import geopandas as gpd
import requests
from shapely.geometry import box

NE_URLS = {
    "coastline": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_coastline.zip",
    "land": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_land.zip",
    "rivers": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_rivers_lake_centerlines.zip",
}


def download_natural_earth(layer: str, cache_dir: Path) -> Path:
    """Download a Natural Earth 10m layer; return path to the .shp."""
    if layer not in NE_URLS:
        raise ValueError(f"layer must be one of {list(NE_URLS)}; got {layer!r}")
    cache_dir.mkdir(parents=True, exist_ok=True)
    target = cache_dir / f"ne_10m_{layer}.shp"
    if target.exists():
        return target
    url = NE_URLS[layer]
    print(f"Downloading {url} …")
    r = requests.get(url, timeout=180)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        z.extractall(cache_dir)
    return target


def load_layer(
    layer: str,
    cache_dir: Path,
    bbox: tuple[float, float, float, float] | None = None,
) -> gpd.GeoDataFrame:
    """Load a Natural Earth 10m layer; optionally crop to ``bbox`` (lon_min, lat_min, lon_max, lat_max)."""
    gdf = gpd.read_file(download_natural_earth(layer, cache_dir))
    if bbox is None:
        return gdf
    clip = box(*bbox)
    gdf = gdf[gdf.intersects(clip)].copy()
    gdf["geometry"] = gdf.geometry.intersection(clip)
    return gdf[~gdf.geometry.is_empty].reset_index(drop=True)


# Convenience: bbox helpers for common regions.
JAKARTA_BBOX: tuple[float, float, float, float] = (106.30, -6.70, 107.20, -6.00)
SURABAYA_BBOX: tuple[float, float, float, float] = (112.40, -7.55, 113.10, -6.90)
BANDUNG_BBOX: tuple[float, float, float, float] = (107.40, -7.10, 107.95, -6.65)
MEDAN_BBOX: tuple[float, float, float, float] = (98.40, 3.40, 99.10, 3.85)

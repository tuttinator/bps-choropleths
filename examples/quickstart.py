"""Quickstart: load Jabodetabek polygons + nearest weather stations in 20 lines."""

from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from kelurahan.admin import JABODETABEK_SCOPE, polygons_for
from kelurahan.coastline import load_layer, JAKARTA_BBOX
from kelurahan.waterways import waterways_in_bbox
from kelurahan.weather import stations_near

CACHE = REPO / "data" / "raw"

# 1. Admin polygons.
kel = polygons_for(level=4, scope=JABODETABEK_SCOPE, cache_dir=CACHE / "gadm")
print(f"{len(kel)} Jabodetabek kelurahan")

# 2. Coastline clipped to Jakarta bbox.
coast = load_layer("coastline", CACHE / "natural_earth", bbox=JAKARTA_BBOX)
print(f"{len(coast)} coastline segments in bbox")

# 3. Rivers + canals.
ww = waterways_in_bbox(JAKARTA_BBOX, CACHE / "osm")
print(f"{len(ww['features'])} OSM waterway features")

# 4. WMO stations near Jakarta.
nearby = stations_near(
    lat=-6.21, lon=106.85, radius_km=60,
    country="ID", min_record_years=30, cache_dir=CACHE / "noaa_gsod",
)
print(f"{len(nearby)} long-record WMO stations within 60 km of Jakarta")
print(nearby[["station_id", "name", "distance_km", "year_start", "year_end"]].head().to_string(index=False))

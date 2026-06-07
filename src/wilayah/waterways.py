"""OSM Overpass client — rivers, canals, roads, buildings, anything by OSM tag.

Hits a list of mirrors so a single down host doesn't kill the pipeline. Cached
GeoJSON output. Geometry simplified by default for transport-friendly file sizes.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import requests
from shapely.geometry import LineString, Polygon, mapping

OVERPASS_URLS = (
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.openstreetmap.fr/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)


def fetch_overpass(
    query: str,
    cache_dir: Path,
    cache_key: str | None = None,
    timeout: int = 240,
) -> dict:
    """Run an Overpass QL query against the first-responding mirror; cache by key."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = cache_key or hashlib.sha1(query.encode("utf-8")).hexdigest()[:12]
    cached = cache_dir / f"overpass_{key}.json"
    if cached.exists() and cached.stat().st_size > 0:
        return json.loads(cached.read_text())
    last_err: Exception | None = None
    for url in OVERPASS_URLS:
        print(f"  Overpass {url} …")
        try:
            r = requests.post(url, data={"data": query}, timeout=timeout)
            r.raise_for_status()
            payload = r.json()
            cached.write_text(json.dumps(payload))
            return payload
        except (requests.RequestException, ValueError) as e:
            print(f"    failed: {e}")
            last_err = e
    raise RuntimeError(f"All Overpass mirrors failed; last error: {last_err}")


def waterways_in_bbox(
    bbox: tuple[float, float, float, float],
    cache_dir: Path,
    kinds: tuple[str, ...] = ("river", "canal", "stream"),
    simplify_deg: float = 0.0003,
    min_points: int = 3,
) -> dict:
    """Fetch OSM waterways inside ``bbox`` and return a GeoJSON FeatureCollection."""
    lon_min, lat_min, lon_max, lat_max = bbox
    selectors = "".join(
        f'way["waterway"="{k}"]({lat_min},{lon_min},{lat_max},{lon_max});' for k in kinds
    )
    query = f"[out:json][timeout:90];({selectors});out geom;"
    raw = fetch_overpass(query, cache_dir, cache_key=f"waterways_{lon_min}_{lat_min}_{lon_max}_{lat_max}")
    return _ways_to_geojson(raw, simplify_deg=simplify_deg, min_points=min_points)


def roads_in_bbox(
    bbox: tuple[float, float, float, float],
    cache_dir: Path,
    classes: tuple[str, ...] = ("motorway", "trunk", "primary", "secondary"),
    simplify_deg: float = 0.0003,
) -> dict:
    """Fetch OSM road network inside ``bbox`` (default: major roads only)."""
    lon_min, lat_min, lon_max, lat_max = bbox
    selectors = "".join(
        f'way["highway"="{c}"]({lat_min},{lon_min},{lat_max},{lon_max});' for c in classes
    )
    query = f"[out:json][timeout:90];({selectors});out geom;"
    raw = fetch_overpass(query, cache_dir, cache_key=f"roads_{lon_min}_{lat_min}_{lon_max}_{lat_max}")
    return _ways_to_geojson(raw, simplify_deg=simplify_deg, min_points=2)


def buildings_in_bbox(
    bbox: tuple[float, float, float, float],
    cache_dir: Path,
    simplify_deg: float = 0.0001,
) -> dict:
    """Fetch all buildings inside ``bbox`` as polygons. Can be heavy for large areas."""
    lon_min, lat_min, lon_max, lat_max = bbox
    query = (
        f"[out:json][timeout:180];"
        f'way["building"]({lat_min},{lon_min},{lat_max},{lon_max});'
        "out geom;"
    )
    raw = fetch_overpass(
        query, cache_dir,
        cache_key=f"buildings_{lon_min}_{lat_min}_{lon_max}_{lat_max}",
        timeout=300,
    )
    return _ways_to_geojson(raw, simplify_deg=simplify_deg, min_points=4, polygon=True)


def _ways_to_geojson(
    raw: dict, *, simplify_deg: float, min_points: int, polygon: bool = False
) -> dict:
    features = []
    for el in raw.get("elements", []):
        if el.get("type") != "way" or "geometry" not in el:
            continue
        coords = [(pt["lon"], pt["lat"]) for pt in el["geometry"]]
        if len(coords) < min_points:
            continue
        if polygon:
            if coords[0] != coords[-1]:
                coords.append(coords[0])
            geom = Polygon(coords)
        else:
            geom = LineString(coords)
        if simplify_deg > 0:
            geom = geom.simplify(simplify_deg, preserve_topology=False)
        if geom.is_empty:
            continue
        tags = el.get("tags", {})
        features.append(
            {
                "type": "Feature",
                "geometry": mapping(geom),
                "properties": {
                    "name": tags.get("name"),
                    "kind": tags.get("waterway") or tags.get("highway") or tags.get("building"),
                    "osm_id": el.get("id"),
                },
            }
        )
    return {"type": "FeatureCollection", "features": features}

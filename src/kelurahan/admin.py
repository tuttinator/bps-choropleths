"""GADM Indonesia administrative polygons — levels 1 (province) through 4 (kelurahan/desa).

GADM 4.1 uses run-together names: ``"JakartaRaya"`` (not "Jakarta Raya"),
``"JawaBarat"`` (not "Jawa Barat"). Helpers accept the GADM form; mismatches surface
as descriptive errors rather than silent empty results.

Typical use:

    from pathlib import Path
    from kelurahan.admin import polygons_for

    # Every kelurahan in DKI Jakarta, by province:
    dki = polygons_for(level=4, provinces=["JakartaRaya"], cache_dir=Path("data/raw/gadm"))

    # Jabodetabek metro, by (province, kabupaten/kota):
    jabodetabek = polygons_for(
        level=4,
        scope={
            "JakartaRaya": ["JakartaBarat", "JakartaPusat", "JakartaSelatan", "JakartaTimur", "JakartaUtara"],
            "JawaBarat":   ["Bogor", "KotaBogor", "Depok", "Bekasi", "KotaBekasi"],
            "Banten":      ["Tangerang", "KotaTangerang", "TangerangSelatan"],
        },
        cache_dir=Path("data/raw/gadm"),
    )
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

GADM_BASE = "https://geodata.ucdavis.edu/gadm/gadm4.1/json"

# GADM IDN file sizes (rough): L1=400 KB, L2=1.3 MB, L3=2.8 MB, L4=8 MB.
LEVEL_FILES = {
    1: "gadm41_IDN_1.json",  # provinces
    2: "gadm41_IDN_2.json",  # kabupaten / kota
    3: "gadm41_IDN_3.json",  # kecamatan
    4: "gadm41_IDN_4.json",  # kelurahan / desa
}


def download_level(level: int, cache_dir: Path) -> Path:
    """Download one GADM admin level (1-4). Returns local JSON path. Cached."""
    if level not in LEVEL_FILES:
        raise ValueError(f"GADM level must be 1, 2, 3 or 4; got {level}")
    cache_dir.mkdir(parents=True, exist_ok=True)
    json_path = cache_dir / LEVEL_FILES[level]
    if json_path.exists():
        return json_path
    url = f"{GADM_BASE}/{LEVEL_FILES[level]}.zip"
    print(f"Downloading {url} …")
    r = requests.get(url, timeout=180)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        member = next((m for m in z.namelist() if m.endswith(".json")), None)
        if member is None:
            raise RuntimeError(f"GADM ZIP has no JSON: {z.namelist()}")
        json_path.write_bytes(z.read(member))
    return json_path


def load_level(level: int, cache_dir: Path) -> gpd.GeoDataFrame:
    """Return the whole Indonesia at the given admin level."""
    return gpd.read_file(download_level(level, cache_dir))


def polygons_for(
    *,
    level: int,
    cache_dir: Path,
    provinces: list[str] | None = None,
    scope: dict[str, list[str]] | None = None,
) -> gpd.GeoDataFrame:
    """Filter GADM to a region by province or province→[kabupaten/kota].

    Exactly one of ``provinces`` or ``scope`` must be supplied.
    Returns a GeoDataFrame at the requested ``level`` (still per-polygon, not dissolved).
    """
    if (provinces is None) == (scope is None):
        raise ValueError("Pass exactly one of `provinces` or `scope`.")
    gdf = load_level(level, cache_dir)
    if provinces is not None:
        mask = gdf["NAME_1"].isin(provinces)
        missing = set(provinces) - set(gdf["NAME_1"])
        if missing:
            raise ValueError(
                f"Unknown province(s): {sorted(missing)}. "
                f"GADM uses run-together names like 'JakartaRaya', 'JawaBarat'."
            )
        return gdf.loc[mask].reset_index(drop=True)

    # scope-based filter: per-province kabupaten/kota whitelist
    parts = []
    for prov, kotas in scope.items():
        sub = gdf[(gdf["NAME_1"] == prov) & (gdf["NAME_2"].isin(kotas))]
        if sub.empty:
            available = sorted(gdf.loc[gdf["NAME_1"] == prov, "NAME_2"].unique())
            raise ValueError(
                f"No polygons matched scope[{prov}]={kotas}. "
                f"Available NAME_2 values in {prov}: {available[:10]}…"
            )
        parts.append(sub)
    return gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=gdf.crs).reset_index(drop=True)


def dissolve_by(gdf: gpd.GeoDataFrame, by: str) -> gpd.GeoDataFrame:
    """Merge polygons that share a column value (e.g. dissolve kelurahan into kabupaten)."""
    return gdf.dissolve(by=by, as_index=False)


# Common Indonesian metropolitan scopes you can pass straight to polygons_for(scope=...).
JABODETABEK_SCOPE: dict[str, list[str]] = {
    "JakartaRaya": [
        "JakartaBarat", "JakartaPusat", "JakartaSelatan", "JakartaTimur", "JakartaUtara",
    ],
    "JawaBarat": ["Bogor", "KotaBogor", "Depok", "Bekasi", "KotaBekasi"],
    "Banten":    ["Tangerang", "KotaTangerang", "TangerangSelatan"],
}

GERBANGKERTOSUSILA_SCOPE: dict[str, list[str]] = {  # Greater Surabaya
    "JawaTimur": [
        "Gresik", "KotaSurabaya", "Sidoarjo", "Lamongan", "KotaMojokerto", "Mojokerto", "Bangkalan",
    ],
}

BANDUNG_RAYA_SCOPE: dict[str, list[str]] = {
    "JawaBarat": ["KotaBandung", "Bandung", "BandungBarat", "KotaCimahi", "Sumedang"],
}

MEBIDANGRO_SCOPE: dict[str, list[str]] = {  # Greater Medan
    "SumateraUtara": ["KotaMedan", "KotaBinjai", "DeliSerdang", "Karo"],
}

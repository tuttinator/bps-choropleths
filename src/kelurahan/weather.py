"""NOAA Global Summary of the Day (GSOD) — daily station observations.

For Indonesian airports + observatories the source is BMKG, exchanged via WMO
to NOAA. Auth-free CSV per (station × year). Station ID is the 11-char
USAF (6 digits, zero-padded) + WBAN (5 digits) concatenation from the ISD
history file at ``isd-history.csv``.

Quick lookup:

    from pathlib import Path
    from kelurahan.weather import stations_near, fetch_station, daily_to_annual

    nearby = stations_near(lat=-6.21, lon=106.85, radius_km=50, country="ID",
                           cache_dir=Path("data/raw/noaa_gsod"))
    df = fetch_station(nearby.iloc[0]["station_id"], 1973, 2024, Path("data/raw/noaa_gsod"))
    annual = daily_to_annual(df)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import requests

ISD_HISTORY_URL = "https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv"
GSOD_URL = "https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/{year}/{station}.csv"

# Fahrenheit sentinel values used by GSOD for "missing".
MISSING = (9999.9, 999.9, 99.99)


def load_isd_history(cache_dir: Path) -> pd.DataFrame:
    """Download + cache the WMO station catalogue (~5 MB)."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached = cache_dir / "isd-history.csv"
    if not cached.exists():
        r = requests.get(ISD_HISTORY_URL, timeout=120)
        r.raise_for_status()
        cached.write_bytes(r.content)
    df = pd.read_csv(cached, dtype={"USAF": str, "WBAN": str})
    df["station_id"] = df["USAF"].str.zfill(6) + df["WBAN"].str.zfill(5)
    df["lat"] = pd.to_numeric(df["LAT"], errors="coerce")
    df["lon"] = pd.to_numeric(df["LON"], errors="coerce")
    df["country"] = df["CTRY"]
    df["name"] = df["STATION NAME"]
    df["year_start"] = pd.to_datetime(df["BEGIN"], format="%Y%m%d", errors="coerce").dt.year
    df["year_end"] = pd.to_datetime(df["END"], format="%Y%m%d", errors="coerce").dt.year
    return df[["station_id", "name", "country", "lat", "lon", "year_start", "year_end"]]


def stations_near(
    lat: float,
    lon: float,
    radius_km: float,
    cache_dir: Path,
    country: str | None = None,
    min_record_years: int = 0,
) -> pd.DataFrame:
    """Return ISD stations within ``radius_km`` of (lat, lon). Optional country/record filters."""
    isd = load_isd_history(cache_dir)
    if country is not None:
        isd = isd[isd["country"] == country]
    isd = isd.dropna(subset=["lat", "lon"])
    # Equirectangular approximation — fine for short ranges.
    deg_per_km_lat = 1 / 111.0
    deg_per_km_lon = 1 / (111.0 * np.cos(np.deg2rad(lat)))
    dlat = (isd["lat"] - lat) / deg_per_km_lat
    dlon = (isd["lon"] - lon) / deg_per_km_lon
    isd = isd.assign(distance_km=np.hypot(dlat, dlon))
    isd = isd[isd["distance_km"] <= radius_km]
    if min_record_years > 0:
        years = (isd["year_end"].fillna(2024) - isd["year_start"].fillna(2024)).abs()
        isd = isd[years >= min_record_years]
    return isd.sort_values("distance_km").reset_index(drop=True)


def fetch_year(station: str, year: int, cache_dir: Path) -> pd.DataFrame | None:
    """Fetch one year of GSOD for ``station``. Returns ``None`` if empty/missing."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached = cache_dir / f"{station}_{year}.csv"
    if not cached.exists() or cached.stat().st_size == 0:
        url = GSOD_URL.format(year=year, station=station)
        r = requests.get(url, timeout=60)
        if r.status_code != 200 or not r.text.strip():
            return None
        cached.write_text(r.text)
    if cached.stat().st_size < 200:
        return None
    return _parse(cached)


def fetch_station(
    station: str, year_start: int, year_end: int, cache_dir: Path
) -> pd.DataFrame:
    """Fetch and concatenate a year range of GSOD daily data for ``station``."""
    frames = []
    for y in range(year_start, year_end + 1):
        df = fetch_year(station, y, cache_dir)
        if df is not None and not df.empty:
            frames.append(df)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def _parse(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
    for col in ("TEMP", "MAX", "MIN"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[df[col].isin(MISSING), col] = pd.NA
        # Fahrenheit → Celsius
        df[col] = (df[col] - 32.0) * 5.0 / 9.0
    return df[["STATION", "DATE", "NAME", "TEMP", "MAX", "MIN"]].rename(
        columns={"TEMP": "tmean", "MAX": "tmax", "MIN": "tmin"}
    )


def daily_to_annual(df: pd.DataFrame, min_days: int = 300) -> pd.DataFrame:
    """Aggregate daily → annual mean for tmin/tmax/tmean, requiring ``min_days`` valid days/year."""
    if df.empty:
        return df
    by_year = df.groupby(df["DATE"].dt.year)
    counts = by_year[["tmin", "tmax", "tmean"]].count()
    means = by_year[["tmin", "tmax", "tmean"]].mean()
    masked = means.where(counts >= min_days)
    masked.index.name = "year"
    return masked

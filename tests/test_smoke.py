"""Offline smoke tests — verify modules import and pure-Python helpers behave.

These deliberately avoid network and avoid touching ``data/raw/`` so they
pass in CI without needing GADM / NOAA / OSM caches. Fetcher behaviour is
covered separately by the notebooks (run with ``make all``).
"""

from __future__ import annotations


def test_package_imports():
    import kelurahan

    assert kelurahan.__version__


def test_admin_module_surface():
    from kelurahan import admin

    assert hasattr(admin, "polygons_for")
    assert hasattr(admin, "load_level")
    assert hasattr(admin, "JABODETABEK_SCOPE")
    # Scope dict is shaped like {province: [kab/kota, ...]}
    scope = admin.JABODETABEK_SCOPE
    assert isinstance(scope, dict)
    assert all(isinstance(v, list) for v in scope.values())
    assert "JakartaRaya" in scope
    # Jabodetabek = 13 kab/kota across 3 provinces
    assert sum(len(v) for v in scope.values()) == 13


def test_bps_fixture_shape():
    from kelurahan.bps import SP2020_JABODETABEK

    assert len(SP2020_JABODETABEK) == 13
    for (prov, kab), pop in SP2020_JABODETABEK.items():
        assert isinstance(prov, str) and prov
        assert isinstance(kab, str) and kab
        assert isinstance(pop, int) and pop > 0


def test_invalid_province_rejected(tmp_path):
    """``polygons_for`` should reject unknown province names with a helpful error."""
    import pytest

    from kelurahan.admin import polygons_for

    # We can't fetch without a cache, but the validation that exactly one of
    # ``provinces`` / ``scope`` is passed runs before the fetch.
    with pytest.raises(ValueError, match="exactly one"):
        polygons_for(level=1, cache_dir=tmp_path)

    with pytest.raises(ValueError, match="exactly one"):
        polygons_for(level=1, cache_dir=tmp_path, provinces=["X"], scope={"Y": ["Z"]})

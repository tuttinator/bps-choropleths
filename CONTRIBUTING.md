# Contributing

Thanks for considering a contribution.

## Ground rules

- **Open an issue first** for anything beyond a small fix — it lets us
  coordinate on scope and avoid duplicated work.
- **No new auth-gated dependencies.** The whole point of this toolkit is that
  the data is reachable without API keys. If you need an auth-gated source
  (e.g. BPS Web API, NASA Earthdata), gate it behind an optional dependency
  and keep the existing flow working without it.
- **Cite the source** in module docstrings for any bundled data fixture
  (province totals, indicator tables, etc.), with vintage and URL.

## Setup

```bash
mise install     # python 3.12, uv
uv sync          # includes the dev group (ruff, pytest) by default
```

## Workflow

```bash
make lint        # ruff
make test        # pytest
make all         # rerun every notebook end-to-end
```

Notebooks live as plain `.py` (marimo format) so diffs are reviewable. Edit
interactively with `uv run marimo edit notebooks/<file>.py`.

## What's worth a PR

- New fetcher module for an Indonesian open-data source (PetaBencana, KPU,
  WorldPop, etc.) that fits the auth-free / cache-under-`data/raw/` pattern.
- BPS Web API client (`wilayah.bps_webapi`) — currently the headline gap.
- PODES village-level fetcher.
- More provinces in the bundled SP2020 fixture, sourced from BPS publications
  with citations.
- Bug fixes, doc fixes, typos.

## What probably isn't

- Rewriting the geometry pipeline to use a different boundary source unless
  GADM is genuinely broken for your use case.
- Adding heavy dependencies (rasterio, mapbox, etc.) to the core — those
  belong in optional extras.
- Mock / synthetic indicator values without a citable real source.

## Reporting issues

Include:

- What you ran (notebook + Python version).
- The error or unexpected output.
- For data issues: which `NAME_1` / `NAME_2` / indicator, and the BPS source
  you compared against.

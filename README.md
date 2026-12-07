# Decline Curve Analysis (Arps)

Fit classical Arps decline curves (exponential, hyperbolic, harmonic) on Bakken well production, then optionally forecast with ARIMA.

## What it shows

1. Load a local 8-well North Dakota sample
2. Build days-online and oil rate for a long-history well
3. Fit exponential / hyperbolic / harmonic Arps models
4. Overlay fits for several wells
5. Short ARIMA holdout on monthly oil

## Data

`data/nd_well_sample.csv` — 8 wells extracted from
[kylejones200/datasets](https://github.com/kylejones200/datasets)
(`oil-gas/nd-production-well-sample/nd_well_sample.parquet`).

## Run

```bash
uv sync
uv run python demo.py
```

Figures land in `images/`.

## Source

Converted from `keep/geoscience/decline-curve-analysis-bakken.ipynb`.

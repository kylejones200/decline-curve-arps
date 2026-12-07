#!/usr/bin/env python3
"""Arps decline-curve demo on a Bakken / North Dakota well sample."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.arima.model import ARIMA

ROOT = Path(__file__).resolve().parent
_LIB_ROOT = ROOT if (ROOT / "demo_lib").is_dir() else next(p for p in ROOT.parents if (p / "demo_lib").is_dir())
if str(_LIB_ROOT) not in sys.path:
    sys.path.insert(0, str(_LIB_ROOT))

from demo_lib import Config, apply_minimal_style, as_axes, run_demo, save_hero, savefig  # noqa: E402


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["ReportDate"] = pd.to_datetime(df["ReportDate"])
    df["API_WELLNO"] = df["API_WELLNO"].astype(str)
    return df.sort_values(["API_WELLNO", "ReportDate"]).reset_index(drop=True)


def prepare_well(frame: pd.DataFrame, api: str | None = None, min_months: int = 36) -> pd.DataFrame:
    if api is None:
        months = frame.loc[frame["Oil"] > 0].groupby("API_WELLNO").size().sort_values(ascending=False)
        api = months.loc[months >= min_months].index[0]
    well = (
        frame.loc[(frame["API_WELLNO"] == api) & frame["Oil"].notna() & (frame["Oil"] > 0)]
        .sort_values("ReportDate")
        .copy()
    )
    well["Days_Online"] = (well["ReportDate"] - well["ReportDate"].min()).dt.days
    days = well["Days"].fillna(0).astype(float).to_numpy()
    days = np.where(days > 0, days, 30.0)
    well["Oil_Rate"] = well["Oil"].to_numpy() / days
    well.attrs["api"] = api
    return well.reset_index(drop=True)


def exponential_equation(t, qi, di):
    return qi * np.exp(-di * t)


def hyperbolic_equation(t, qi, b, di):
    return qi / ((1.0 + b * di * t) ** (1.0 / b))


def harmonic_equation(t, qi, di):
    return qi / (1.0 + di * t)


def fit_arps(frame: pd.DataFrame, n_qi_months: int = 5):
    t = frame["Days_Online"].to_numpy(dtype=float)
    q = frame["Oil_Rate"].to_numpy(dtype=float)
    qi0 = float(frame.sort_values("ReportDate").head(n_qi_months)["Oil_Rate"].max())
    popt_exp, _ = curve_fit(exponential_equation, t, q, p0=(qi0, 1e-3), bounds=(0, [qi0 * 1.5, 0.05]))
    popt_hyp, _ = curve_fit(
        hyperbolic_equation, t, q, p0=(qi0, 0.5, 1e-3), bounds=(0, [qi0 * 1.5, 2.0, 0.05])
    )
    popt_har, _ = curve_fit(harmonic_equation, t, q, p0=(qi0, 1e-3), bounds=(0, [qi0 * 1.5, 0.05]))
    pred = frame[["Days_Online", "Oil_Rate"]].copy()
    pred["Exponential"] = exponential_equation(t, *popt_exp)
    pred["Hyperbolic"] = hyperbolic_equation(t, *popt_hyp)
    pred["Harmonic"] = harmonic_equation(t, *popt_har)
    params = {
        "exponential": {"qi": popt_exp[0], "di": popt_exp[1]},
        "hyperbolic": {"qi": popt_hyp[0], "b": popt_hyp[1], "di": popt_hyp[2]},
        "harmonic": {"qi": popt_har[0], "di": popt_har[1]},
    }
    return pred, params


def score_models(pred: pd.DataFrame) -> pd.DataFrame:
    y = pred["Oil_Rate"].to_numpy()
    rows = {
        model: {
            "RMSE": float(np.sqrt(mean_squared_error(y, pred[model]))),
            "MAE": float(mean_absolute_error(y, pred[model])),
            "SSE": float(np.sum((pred[model].to_numpy() - y) ** 2)),
        }
        for model in ("Exponential", "Hyperbolic", "Harmonic")
    }
    return pd.DataFrame(rows).T.rename_axis("model")


def main(config_path: Path) -> None:
    apply_minimal_style()
    cfg = Config.load(config_path)
    images = cfg.ensure("images")["images"]
    dpi = cfg.int("dpi", 160)
    data_path = cfg.path_for("data", default="data/nd_well_sample.csv")
    min_months = cfg.int("min_months", 36)
    n_qi = cfg.int("n_qi_months", 5)
    multi_n = cfg.int("multi_well_count", 4)
    arima_order = cfg.tuple("arima_order", (1, 1, 1))
    holdout_max = cfg.int("arima_holdout_max", 12)

    print(f"config: {cfg.config_path}")
    df = load_data(data_path)
    print(f"loaded {df.shape[0]:,} rows, {df['API_WELLNO'].nunique()} wells from {data_path.name}")

    well = prepare_well(df, min_months=min_months)
    api = well.attrs["api"]
    print(f"primary well API_WELLNO={api}, months={len(well)}, oil={well['Oil'].sum():,.0f} bbl")

    pred, params = fit_arps(well, n_qi_months=n_qi)
    for name, p in params.items():
        print(f"{name:12s}: " + ", ".join(f"{k}={v:,.4g}" for k, v in p.items()))
    print(score_models(pred).round(3).to_string())

    # Hero: actual points + best (hyperbolic) fit only
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.scatter(pred["Days_Online"], pred["Oil_Rate"], color="#222222", s=16, zorder=3, label="actual")
    ax.plot(pred["Days_Online"], pred["Hyperbolic"], color="#c0392b", lw=1.8, label="hyperbolic")
    ax.set(xlabel="days online", ylabel="oil rate (bbl/day)", title="Arps decline")
    ax.legend(loc="upper right")
    fig.tight_layout()
    save_hero(fig, images, dpi=dpi)

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.scatter(pred["Days_Online"], pred["Oil_Rate"], color="#222222", s=14, label="actual")
    for model, color in (("Exponential", "#777777"), ("Hyperbolic", "#c0392b"), ("Harmonic", "#555555")):
        ax.plot(pred["Days_Online"], pred[model], color=color, lw=1.4, label=model.lower())
    ax.set(xlabel="days online", ylabel="oil rate (bbl/day)", title=f"Arps models — {api}")
    ax.legend(loc="upper right")
    fig.tight_layout()
    savefig(fig, images / "arps_single_well.png", dpi=dpi)

    months = df.loc[df["Oil"] > 0].groupby("API_WELLNO").size().sort_values(ascending=False)
    apis = list(months.loc[months >= min_months].index[:multi_n])
    fig, axes = plt.subplots(len(apis), 1, figsize=(10, 3.2 * len(apis)), sharex=False)
    for ax, well_api in zip(as_axes(axes), apis):
        w = prepare_well(df, api=well_api, min_months=12)
        p, _ = fit_arps(w, n_qi_months=n_qi)
        ax.scatter(p["Days_Online"], p["Oil_Rate"], color="black", marker="x", s=18)
        ax.plot(p["Days_Online"], p["Hyperbolic"], color="C1", lw=1.5, label="Hyperbolic")
        title = w["WellName"].iloc[0] if "WellName" in w.columns else well_api
        ax.set_title(f"{title} ({well_api})")
        ax.set_ylabel("bbl/day")
        ax.legend(loc="upper right")
    as_axes(axes)[-1].set_xlabel("Days online")
    fig.tight_layout()
    savefig(fig, images / "arps_multi_well.png", dpi=dpi)

    series = well.set_index("ReportDate")["Oil"].asfreq("MS").interpolate(limit_direction="both")
    holdout = min(holdout_max, max(3, len(series) // 5))
    train, test = series.iloc[:-holdout], series.iloc[-holdout:]
    forecast = ARIMA(train, order=arima_order).fit().get_forecast(steps=len(test))
    fpred, conf = forecast.predicted_mean, forecast.conf_int()
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(train.index, train.values, label="Train", color="C0")
    ax.plot(test.index, test.values, label="Test", color="C1")
    ax.plot(fpred.index, fpred.values, label="ARIMA forecast", color="C2")
    ax.fill_between(conf.index, conf.iloc[:, 0], conf.iloc[:, 1], color="C2", alpha=0.2)
    ax.set(ylabel="Monthly oil (bbl)", title=f"ARIMA{arima_order} holdout — API {api}")
    ax.legend()
    fig.tight_layout()
    savefig(fig, images / "arima_holdout.png", dpi=dpi)
    print(f"ARIMA holdout MAE: {mean_absolute_error(test.values, fpred.values):,.1f} bbl")
    print("\nDone.")


if __name__ == "__main__":
    run_demo(main, ROOT / "config.yaml", description=__doc__)

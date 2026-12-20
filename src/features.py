"""Feature engineering and evaluation helpers for hourly demand forecasting."""

import numpy as np
import pandas as pd

TEMPERATURE_COLUMNS = ["Temperature - Top 1 (K)", "Temperature - Top 3 (K)"]
CALENDAR = ["hour", "day_of_week", "month", "day_of_year"]

# Feature sets ordered from "no recent demand known" to "last hour known"
FEATURE_SETS = {
    "Weather + calendar only": CALENDAR + TEMPERATURE_COLUMNS,
    "Day-ahead (lags 24 h, 168 h)": CALENDAR + TEMPERATURE_COLUMNS + ["lag_24h", "lag_168h"],
    "Hour-ahead (lags 1 h, 24 h, 168 h)": CALENDAR + TEMPERATURE_COLUMNS + ["lag_1h", "lag_24h", "lag_168h"],
}


def load_temperature(folder, years):
    frames = [pd.read_csv(folder / f"PAK_{y}.csv", parse_dates=["Time (UTC)"]) for y in years]
    temp = pd.concat(frames)[["Time (UTC)"] + TEMPERATURE_COLUMNS]
    return temp.drop_duplicates("Time (UTC)")


def build_features(load, temperature):
    """Merge load with temperature and add calendar and lag features.

    Lags are taken on a complete hourly index, so a missing hour never
    shifts a lag onto the wrong timestamp.
    """
    load = load.set_index("Time (UTC)").asfreq("h")
    for lag in (1, 24, 168):
        load[f"lag_{lag}h"] = load["Load (MW)"].shift(lag)
    data = load.reset_index().merge(temperature, on="Time (UTC)", how="inner")

    local = data["Time (UTC)"] + pd.Timedelta(hours=5)   # Pakistan Standard Time
    data["hour"] = local.dt.hour
    data["day_of_week"] = local.dt.dayofweek
    data["month"] = local.dt.month
    data["day_of_year"] = local.dt.dayofyear
    data["local_time"] = local
    return data.dropna().reset_index(drop=True)


def scores(actual, forecast):
    error = actual - forecast
    return {
        "MAE (MW)": np.mean(np.abs(error)),
        "RMSE (MW)": np.sqrt(np.mean(error**2)),
        "MAPE (%)": 100 * np.mean(np.abs(error / actual)),
    }

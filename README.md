# Hourly Electricity Demand Forecasting for Pakistan

Machine learning forecasts of Pakistan's national hourly electricity demand (NTDC system),
comparing **Random Forest** and **gradient-boosted trees** across three forecasting setups,
from weather-only to hour-ahead.

Built with **Python · scikit-learn · pandas · ERA5 weather data**.

![Forecast error by setup and model](results/figures/model_comparison.png)

## Why this matters

Grid operators schedule power plants a day ahead and balance the system in real time. Both depend
on accurate demand forecasts: in a system peaking above 25 GW, every 1% of forecast error is roughly
250 MW of generation scheduled wrongly. This project asks **how accurate an ML forecast of
Pakistan's demand can be, and how that accuracy depends on how recent the demand information is.**

## Results (test period: January–April 2020)

Models trained on 2015–2019 hourly data and tested on unseen 2020 data:

| Setup | Inputs | Random Forest MAPE | Gradient Boosting MAPE |
|---|---|---|---|
| Weather + calendar only | Temperature, hour, weekday, month, day of year | 8.8% | 8.9% |
| **Day-ahead** | + demand 24 h and 1 week earlier | **4.7%** | **4.6%** |
| Hour-ahead | + demand 1 hour earlier | 2.6% | 2.5% |

Full scores including MAE and RMSE: [`results/model_comparison.csv`](results/model_comparison.csv).

**Key findings**
- Knowing last hour's demand gives the best score (2.5%), but it only helps real-time operation.
  The **day-ahead** setup (4.6%) is the fair benchmark for scheduling.
- The day-ahead model relies overwhelmingly on demand 24 hours earlier; temperature and calendar
  features add fine corrections.
- Weather and calendar alone capture most of the daily and seasonal shape (8.8%), which makes them
  useful for scenario studies where future demand is unknown.
- Errors rise in March 2020, when Pakistan's COVID-19 lockdown changed demand in a way no model
  trained on 2015–2019 could anticipate.
- Random Forest and gradient boosting perform almost identically: the choice of inputs matters far
  more than the choice of algorithm.

![Error by month and hour of day](results/figures/error_breakdown.png)

![Feature importance for the day-ahead model](results/figures/feature_importance.png)

## Method

1. **Data:** hourly NTDC system load (2015 to April 2020) merged with hourly ERA5 2 m temperature
   at Pakistan's most populated grid cells (top 1 and average of top 3).
2. **Features:** hour, day of week, month, day of year (Pakistan time); temperature; demand lags
   of 1 h, 24 h and 168 h, computed on a complete hourly index so gaps never misalign lags.
3. **Models:** `RandomForestRegressor` (200 trees, max depth 20) and
   `HistGradientBoostingRegressor` (500 iterations, learning rate 0.05).
4. **Validation:** strict time split, train on 2015–2019 and test on January–April 2020, with no
   shuffling, so the test set is genuinely unseen future data.
5. **Metrics:** MAPE, MAE and RMSE, broken down by month and hour of day.

## Data

| Data | Source | In this repository? |
|---|---|---|
| Hourly system load | NTDC (shared privately) | **No.** Confidential; only error scores are published |
| Temperature | [ERA5 reanalysis](https://cds.climate.copernicus.eu/) (Copernicus Climate Change Service), processed with [DemandCast](https://github.com/open-energy-transition/demandcast) | Yes, `data/temperature/` |

To run the notebook, add your own load file as described in
[`data/private/README.md`](data/private/README.md).

## Repository structure

```
├── data/
│   ├── temperature/              # ERA5 temperature features, 2015–2020
│   ├── private/                  # place confidential load data here (git-ignored)
│   └── sample_load_format.csv    # expected load file format
├── notebooks/
│   └── hourly_demand_forecasting.ipynb
├── results/
│   ├── model_comparison.csv
│   ├── mape_by_month.csv
│   ├── mape_by_hour.csv
│   ├── feature_importance_day_ahead.csv
│   └── figures/
└── src/
    └── features.py               # feature engineering and scoring
```

## How to run

```bash
pip install -r requirements.txt
# add data/private/PAK_ntdc.parquet first (see data/private/README.md)
jupyter notebook notebooks/hourly_demand_forecasting.ipynb
```

## Next steps

- Add Pakistani holidays (Eid, Ramadan), humidity and heat index
- Evaluate over a full year, including the summer peak
- Try sequence models (LSTM, temporal convolution) and probabilistic forecasts
- Feed day-ahead forecasts into the
  [battery optimisation model](https://github.com/M-Alizai/battery-optimisation-pakistan)

## Acknowledgements

Temperature processing and project structure build on
[DemandCast](https://github.com/open-energy-transition/demandcast) by Open Energy Transition.

## Author

**Manzoor Ahmed Alizai**, energy systems engineer working on optimisation and AI for the energy transition.
[LinkedIn](https://www.linkedin.com/in/malizai)

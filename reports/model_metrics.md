# Model metrics - Lahore

Training run `train-20261213T144501-e98cf3` at 2026-12-13 14:45:01.133669 UTC (scheduled).
Train rows: 16957, validation rows: 721 (from 2026-11-12 13:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.855**
Production model score on the same validation window: 0.841
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.254 | 1.053 | 1.188 | **random_forest** |
| temperature | 3.692 | 0.965 | 0.855 | **lstm** |
| precipitation | 1.147 | 1.027 | 0.794 | **lstm** |
| humidity | 2.941 | 0.905 | 0.879 | **lstm** |
| uv_index | 3.337 | 0.961 | 0.981 | **random_forest** |
| wind | 1.058 | 0.788 | 0.803 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.836 | 40.931 | 0.610 |  |
| aqi | sarimax | 82.533 | 56.039 | 0.387 |  |
| aqi | random_forest | 69.306 | 52.025 | 0.568 | yes |
| aqi | lstm | 78.244 | 56.998 | 0.449 |  |
| temperature | baseline | 1.119 | 0.781 | 0.923 |  |
| temperature | sarimax | 4.133 | 3.591 | -0.049 |  |
| temperature | random_forest | 1.080 | 0.743 | 0.928 |  |
| temperature | lstm | 0.957 | 0.684 | 0.944 | yes |
| precipitation | baseline | 0.172 | 0.037 | -0.755 |  |
| precipitation | sarimax | 0.174 | 0.101 | -0.778 |  |
| precipitation | random_forest | 0.225 | 0.073 | -1.986 |  |
| precipitation | lstm | 0.143 | 0.064 | -0.208 | yes |
| rain | baseline | 0.274 | 0.075 | -0.715 |  |
| rain | sarimax | 0.352 | 0.340 | -1.840 |  |
| rain | random_forest | 0.205 | 0.068 | 0.039 |  |
| rain | lstm | 0.207 | 0.062 | 0.016 | yes |
| humidity | baseline | 8.020 | 5.436 | 0.749 |  |
| humidity | sarimax | 23.587 | 19.123 | -1.173 |  |
| humidity | random_forest | 7.260 | 4.976 | 0.794 |  |
| humidity | lstm | 7.051 | 4.941 | 0.806 | yes |
| uv_index | baseline | 0.280 | 0.093 | 0.921 |  |
| uv_index | sarimax | 0.933 | 0.800 | 0.120 |  |
| uv_index | random_forest | 0.269 | 0.090 | 0.927 | yes |
| uv_index | lstm | 0.274 | 0.117 | 0.924 |  |
| wind_speed | baseline | 0.701 | 0.547 | -0.540 |  |
| wind_speed | sarimax | 0.786 | 0.619 | -0.934 |  |
| wind_speed | random_forest | 0.529 | 0.428 | 0.125 | yes |
| wind_speed | lstm | 0.542 | 0.429 | 0.078 |  |
| wind_dir_sin | baseline | 0.860 | 0.646 | -0.359 |  |
| wind_dir_sin | sarimax | 0.814 | 0.645 | -0.218 |  |
| wind_dir_sin | random_forest | 0.684 | 0.581 | 0.140 | yes |
| wind_dir_sin | lstm | 0.720 | 0.585 | 0.047 |  |
| wind_dir_cos | baseline | 0.612 | 0.454 | -0.301 |  |
| wind_dir_cos | sarimax | 0.677 | 0.521 | -0.591 |  |
| wind_dir_cos | random_forest | 0.497 | 0.404 | 0.140 | yes |
| wind_dir_cos | lstm | 0.489 | 0.387 | 0.170 |  |

Wind direction circular MAE (degrees):

- baseline: 57.2°
- sarimax: 57.0°
- random_forest: 51.9°
- lstm: 53.2°

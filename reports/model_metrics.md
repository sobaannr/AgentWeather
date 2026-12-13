# Model metrics - Lahore

Training run `train-20261213T020647-2fd8a4` at 2026-12-13 02:06:47.609132 UTC (drift: data:aqi, data:pm25, data:temperature, data:wind_speed, data:pressure, model:temperature).
Train rows: 16945, validation rows: 721 (from 2026-11-12 01:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.855**
Production model score on the same validation window: 0.857
Promoted to registry: **True** (version 3)

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.269 | 1.052 | 1.010 | **lstm** |
| temperature | 3.525 | 0.977 | 0.954 | **lstm** |
| precipitation | 1.142 | 1.014 | 0.799 | **lstm** |
| humidity | 3.122 | 0.921 | 0.875 | **lstm** |
| uv_index | 3.262 | 0.980 | 0.889 | **lstm** |
| wind | 1.029 | 0.790 | 0.804 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.955 | 41.231 | 0.607 |  |
| aqi | sarimax | 83.722 | 55.591 | 0.368 |  |
| aqi | random_forest | 69.410 | 51.955 | 0.565 |  |
| aqi | lstm | 66.582 | 46.640 | 0.600 | yes |
| temperature | baseline | 1.123 | 0.783 | 0.926 |  |
| temperature | sarimax | 3.960 | 3.421 | 0.084 |  |
| temperature | random_forest | 1.098 | 0.756 | 0.930 |  |
| temperature | lstm | 1.072 | 0.767 | 0.933 | yes |
| precipitation | baseline | 0.172 | 0.037 | -0.755 |  |
| precipitation | sarimax | 0.169 | 0.094 | -0.680 |  |
| precipitation | random_forest | 0.221 | 0.071 | -1.878 |  |
| precipitation | lstm | 0.144 | 0.056 | -0.229 | yes |
| rain | baseline | 0.274 | 0.075 | -0.715 |  |
| rain | sarimax | 0.357 | 0.346 | -1.918 |  |
| rain | random_forest | 0.204 | 0.068 | 0.044 |  |
| rain | lstm | 0.208 | 0.060 | 0.006 | yes |
| humidity | baseline | 7.955 | 5.388 | 0.757 |  |
| humidity | sarimax | 24.833 | 20.199 | -1.371 |  |
| humidity | random_forest | 7.323 | 5.052 | 0.794 |  |
| humidity | lstm | 6.959 | 4.979 | 0.814 | yes |
| uv_index | baseline | 0.290 | 0.098 | 0.917 |  |
| uv_index | sarimax | 0.946 | 0.779 | 0.116 |  |
| uv_index | random_forest | 0.284 | 0.096 | 0.920 |  |
| uv_index | lstm | 0.258 | 0.106 | 0.934 | yes |
| wind_speed | baseline | 0.713 | 0.558 | -0.501 |  |
| wind_speed | sarimax | 0.803 | 0.632 | -0.907 |  |
| wind_speed | random_forest | 0.545 | 0.438 | 0.123 | yes |
| wind_speed | lstm | 0.555 | 0.439 | 0.091 |  |
| wind_dir_sin | baseline | 0.860 | 0.648 | -0.352 |  |
| wind_dir_sin | sarimax | 0.780 | 0.634 | -0.110 |  |
| wind_dir_sin | random_forest | 0.689 | 0.586 | 0.132 | yes |
| wind_dir_sin | lstm | 0.715 | 0.585 | 0.067 |  |
| wind_dir_cos | baseline | 0.616 | 0.459 | -0.315 |  |
| wind_dir_cos | sarimax | 0.649 | 0.493 | -0.461 |  |
| wind_dir_cos | random_forest | 0.495 | 0.403 | 0.152 | yes |
| wind_dir_cos | lstm | 0.496 | 0.401 | 0.148 |  |

Wind direction circular MAE (degrees):

- baseline: 57.5°
- sarimax: 57.1°
- random_forest: 52.3°
- lstm: 53.7°

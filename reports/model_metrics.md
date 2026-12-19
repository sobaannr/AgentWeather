# Model metrics - Lahore

Training run `train-20261219T182456-9363fb` at 2026-12-19 18:24:56.595332 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:pressure, model:temperature).
Train rows: 17106, validation rows: 721 (from 2026-11-18 18:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.874**
Production model score on the same validation window: 0.848
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.240 | 1.198 | 1.152 | **lstm** |
| temperature | 4.459 | 0.993 | 0.985 | **lstm** |
| precipitation | 2.128 | 1.028 | 0.799 | **lstm** |
| humidity | 2.935 | 0.904 | 0.849 | **lstm** |
| uv_index | 2.900 | 0.946 | 0.983 | **random_forest** |
| wind | 0.953 | 0.778 | 0.804 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 67.293 | 42.953 | 0.571 |  |
| aqi | sarimax | 83.444 | 62.446 | 0.341 |  |
| aqi | random_forest | 80.640 | 65.624 | 0.384 |  |
| aqi | lstm | 77.534 | 59.744 | 0.431 | yes |
| temperature | baseline | 1.210 | 0.864 | 0.904 |  |
| temperature | sarimax | 5.395 | 4.882 | -0.902 |  |
| temperature | random_forest | 1.202 | 0.852 | 0.906 |  |
| temperature | lstm | 1.192 | 0.850 | 0.907 | yes |
| precipitation | baseline | 0.176 | 0.039 | -0.761 |  |
| precipitation | sarimax | 0.582 | 0.499 | -18.269 |  |
| precipitation | random_forest | 0.228 | 0.075 | -1.958 |  |
| precipitation | lstm | 0.145 | 0.067 | -0.202 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.264 | 0.172 | -0.513 |  |
| rain | random_forest | 0.212 | 0.070 | 0.031 |  |
| rain | lstm | 0.215 | 0.067 | -0.000 | yes |
| humidity | baseline | 8.141 | 5.473 | 0.693 |  |
| humidity | sarimax | 23.896 | 20.770 | -1.644 |  |
| humidity | random_forest | 7.363 | 5.015 | 0.749 |  |
| humidity | lstm | 6.913 | 4.894 | 0.779 | yes |
| uv_index | baseline | 0.304 | 0.103 | 0.892 |  |
| uv_index | sarimax | 0.881 | 0.732 | 0.094 |  |
| uv_index | random_forest | 0.287 | 0.096 | 0.904 | yes |
| uv_index | lstm | 0.299 | 0.123 | 0.896 |  |
| wind_speed | baseline | 0.718 | 0.549 | -0.499 |  |
| wind_speed | sarimax | 0.808 | 0.649 | -0.900 |  |
| wind_speed | random_forest | 0.545 | 0.439 | 0.136 | yes |
| wind_speed | lstm | 0.571 | 0.450 | 0.054 |  |
| wind_dir_sin | baseline | 0.913 | 0.699 | -0.540 |  |
| wind_dir_sin | sarimax | 0.799 | 0.645 | -0.178 |  |
| wind_dir_sin | random_forest | 0.706 | 0.588 | 0.079 | yes |
| wind_dir_sin | lstm | 0.747 | 0.608 | -0.031 |  |
| wind_dir_cos | baseline | 0.649 | 0.483 | -0.378 |  |
| wind_dir_cos | sarimax | 0.556 | 0.416 | -0.012 |  |
| wind_dir_cos | random_forest | 0.521 | 0.426 | 0.113 | yes |
| wind_dir_cos | lstm | 0.519 | 0.410 | 0.118 |  |

Wind direction circular MAE (degrees):

- baseline: 62.6°
- sarimax: 59.0°
- random_forest: 55.6°
- lstm: 57.8°

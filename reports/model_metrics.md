# Model metrics - Lahore

Training run `train-20261216T124300-130395` at 2026-12-16 12:43:00.995030 UTC (scheduled).
Train rows: 17028, validation rows: 721 (from 2026-11-15 12:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.879**
Production model score on the same validation window: 0.854
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.258 | 1.136 | 1.233 | **random_forest** |
| temperature | 4.521 | 0.986 | 0.924 | **lstm** |
| precipitation | 1.126 | 1.033 | 0.816 | **lstm** |
| humidity | 2.666 | 0.907 | 0.862 | **lstm** |
| uv_index | 3.129 | 0.965 | 1.040 | **random_forest** |
| wind | 1.019 | 0.796 | 0.819 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.896 | 41.528 | 0.609 |  |
| aqi | sarimax | 82.878 | 63.079 | 0.381 |  |
| aqi | random_forest | 74.835 | 59.385 | 0.495 | yes |
| aqi | lstm | 81.277 | 60.803 | 0.405 |  |
| temperature | baseline | 1.113 | 0.778 | 0.921 |  |
| temperature | sarimax | 5.033 | 4.546 | -0.608 |  |
| temperature | random_forest | 1.098 | 0.755 | 0.923 |  |
| temperature | lstm | 1.029 | 0.736 | 0.933 | yes |
| precipitation | baseline | 0.174 | 0.037 | -0.722 |  |
| precipitation | sarimax | 0.151 | 0.067 | -0.292 |  |
| precipitation | random_forest | 0.226 | 0.072 | -1.895 |  |
| precipitation | lstm | 0.146 | 0.056 | -0.206 | yes |
| rain | baseline | 0.274 | 0.075 | -0.622 |  |
| rain | sarimax | 0.379 | 0.372 | -2.114 |  |
| rain | random_forest | 0.210 | 0.068 | 0.041 |  |
| rain | lstm | 0.218 | 0.056 | -0.027 | yes |
| humidity | baseline | 7.836 | 5.178 | 0.745 |  |
| humidity | sarimax | 20.895 | 17.070 | -0.814 |  |
| humidity | random_forest | 7.105 | 4.755 | 0.790 |  |
| humidity | lstm | 6.754 | 4.672 | 0.810 | yes |
| uv_index | baseline | 0.293 | 0.096 | 0.909 |  |
| uv_index | sarimax | 0.915 | 0.784 | 0.112 |  |
| uv_index | random_forest | 0.282 | 0.092 | 0.915 | yes |
| uv_index | lstm | 0.304 | 0.124 | 0.902 |  |
| wind_speed | baseline | 0.670 | 0.532 | -0.418 |  |
| wind_speed | sarimax | 0.749 | 0.603 | -0.774 |  |
| wind_speed | random_forest | 0.520 | 0.427 | 0.146 | yes |
| wind_speed | lstm | 0.533 | 0.434 | 0.100 |  |
| wind_dir_sin | baseline | 0.875 | 0.653 | -0.378 |  |
| wind_dir_sin | sarimax | 0.717 | 0.630 | 0.076 |  |
| wind_dir_sin | random_forest | 0.693 | 0.584 | 0.137 | yes |
| wind_dir_sin | lstm | 0.730 | 0.596 | 0.041 |  |
| wind_dir_cos | baseline | 0.614 | 0.454 | -0.265 |  |
| wind_dir_cos | sarimax | 0.687 | 0.527 | -0.585 |  |
| wind_dir_cos | random_forest | 0.504 | 0.408 | 0.148 | yes |
| wind_dir_cos | lstm | 0.507 | 0.397 | 0.138 |  |

Wind direction circular MAE (degrees):

- baseline: 58.1°
- sarimax: 58.6°
- random_forest: 53.1°
- lstm: 56.0°

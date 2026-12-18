# Model metrics - Lahore

Training run `train-20261218T135605-b84f33` at 2026-12-18 13:56:05.100729 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:pressure).
Train rows: 17077, validation rows: 721 (from 2026-11-17 13:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.870**
Production model score on the same validation window: 0.845
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.268 | 1.197 | 1.133 | **lstm** |
| temperature | 4.671 | 0.999 | 0.946 | **lstm** |
| precipitation | 2.093 | 1.029 | 0.813 | **lstm** |
| humidity | 2.548 | 0.906 | 0.847 | **lstm** |
| uv_index | 2.934 | 0.949 | 1.011 | **random_forest** |
| wind | 0.979 | 0.776 | 0.842 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 66.323 | 41.914 | 0.584 |  |
| aqi | sarimax | 84.096 | 64.635 | 0.332 |  |
| aqi | random_forest | 79.387 | 64.026 | 0.404 |  |
| aqi | lstm | 75.171 | 58.106 | 0.466 | yes |
| temperature | baseline | 1.152 | 0.817 | 0.916 |  |
| temperature | sarimax | 5.379 | 4.858 | -0.833 |  |
| temperature | random_forest | 1.151 | 0.805 | 0.916 |  |
| temperature | lstm | 1.090 | 0.784 | 0.925 | yes |
| precipitation | baseline | 0.176 | 0.039 | -0.761 |  |
| precipitation | sarimax | 0.378 | 0.343 | -7.131 |  |
| precipitation | random_forest | 0.228 | 0.075 | -1.961 |  |
| precipitation | lstm | 0.150 | 0.067 | -0.281 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.568 | 0.565 | -5.983 |  |
| rain | random_forest | 0.212 | 0.070 | 0.027 |  |
| rain | lstm | 0.216 | 0.058 | -0.006 | yes |
| humidity | baseline | 8.099 | 5.416 | 0.707 |  |
| humidity | sarimax | 20.641 | 17.198 | -0.904 |  |
| humidity | random_forest | 7.341 | 4.903 | 0.759 |  |
| humidity | lstm | 6.858 | 4.862 | 0.790 | yes |
| uv_index | baseline | 0.303 | 0.101 | 0.896 |  |
| uv_index | sarimax | 0.889 | 0.758 | 0.107 |  |
| uv_index | random_forest | 0.288 | 0.095 | 0.907 | yes |
| uv_index | lstm | 0.306 | 0.127 | 0.894 |  |
| wind_speed | baseline | 0.705 | 0.542 | -0.473 |  |
| wind_speed | sarimax | 0.769 | 0.619 | -0.752 |  |
| wind_speed | random_forest | 0.535 | 0.432 | 0.154 | yes |
| wind_speed | lstm | 0.600 | 0.476 | -0.065 |  |
| wind_dir_sin | baseline | 0.905 | 0.687 | -0.490 |  |
| wind_dir_sin | sarimax | 0.762 | 0.629 | -0.056 |  |
| wind_dir_sin | random_forest | 0.699 | 0.585 | 0.110 | yes |
| wind_dir_sin | lstm | 0.781 | 0.637 | -0.110 |  |
| wind_dir_cos | baseline | 0.636 | 0.471 | -0.373 |  |
| wind_dir_cos | sarimax | 0.639 | 0.478 | -0.383 |  |
| wind_dir_cos | random_forest | 0.508 | 0.412 | 0.126 | yes |
| wind_dir_cos | lstm | 0.516 | 0.418 | 0.097 |  |

Wind direction circular MAE (degrees):

- baseline: 61.3°
- sarimax: 58.1°
- random_forest: 53.9°
- lstm: 58.7°

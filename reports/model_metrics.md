# Model metrics - Lahore

Training run `train-20261230T082314-283c8b` at 2026-12-30 08:23:14.873011 UTC (scheduled).
Train rows: 17355, validation rows: 721 (from 2026-11-29 03:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.869**
Production model score on the same validation window: 0.85
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.309 | 1.267 | 1.077 | **lstm** |
| temperature | 1.545 | 0.989 | 1.007 | **random_forest** |
| precipitation | 0.845 | 0.799 | 0.766 | **lstm** |
| humidity | 1.648 | 0.934 | 0.942 | **random_forest** |
| uv_index | 2.932 | 1.029 | 0.978 | **lstm** |
| wind | 1.102 | 0.771 | 0.782 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 73.538 | 47.852 | 0.576 |  |
| aqi | sarimax | 96.249 | 85.163 | 0.275 |  |
| aqi | random_forest | 93.203 | 79.349 | 0.320 |  |
| aqi | lstm | 79.217 | 62.114 | 0.509 | yes |
| temperature | baseline | 1.498 | 1.116 | 0.799 |  |
| temperature | sarimax | 2.315 | 1.901 | 0.519 |  |
| temperature | random_forest | 1.481 | 1.096 | 0.803 | yes |
| temperature | lstm | 1.509 | 1.125 | 0.796 |  |
| precipitation | baseline | 0.486 | 0.105 | -0.900 |  |
| precipitation | sarimax | 0.362 | 0.084 | -0.053 |  |
| precipitation | random_forest | 0.405 | 0.124 | -0.320 |  |
| precipitation | lstm | 0.366 | 0.091 | -0.078 | yes |
| rain | baseline | 0.391 | 0.153 | -0.763 |  |
| rain | sarimax | 0.370 | 0.352 | -0.578 |  |
| rain | random_forest | 0.299 | 0.122 | -0.030 |  |
| rain | lstm | 0.304 | 0.103 | -0.068 | yes |
| humidity | baseline | 9.351 | 6.603 | 0.484 |  |
| humidity | sarimax | 15.414 | 12.663 | -0.402 |  |
| humidity | random_forest | 8.739 | 6.258 | 0.549 | yes |
| humidity | lstm | 8.805 | 6.403 | 0.542 |  |
| uv_index | baseline | 0.312 | 0.111 | 0.842 |  |
| uv_index | sarimax | 0.914 | 0.693 | -0.357 |  |
| uv_index | random_forest | 0.321 | 0.121 | 0.833 |  |
| uv_index | lstm | 0.305 | 0.132 | 0.849 | yes |
| wind_speed | baseline | 0.761 | 0.592 | -0.472 |  |
| wind_speed | sarimax | 0.775 | 0.624 | -0.524 |  |
| wind_speed | random_forest | 0.613 | 0.480 | 0.047 | yes |
| wind_speed | lstm | 0.616 | 0.480 | 0.038 |  |
| wind_dir_sin | baseline | 0.913 | 0.711 | -0.651 |  |
| wind_dir_sin | sarimax | 0.869 | 0.745 | -0.494 |  |
| wind_dir_sin | random_forest | 0.681 | 0.562 | 0.082 | yes |
| wind_dir_sin | lstm | 0.702 | 0.583 | 0.024 |  |
| wind_dir_cos | baseline | 0.740 | 0.542 | -0.635 |  |
| wind_dir_cos | sarimax | 0.989 | 0.867 | -1.924 |  |
| wind_dir_cos | random_forest | 0.564 | 0.461 | 0.049 | yes |
| wind_dir_cos | lstm | 0.569 | 0.444 | 0.033 |  |

Wind direction circular MAE (degrees):

- baseline: 67.2°
- sarimax: 99.8°
- random_forest: 57.0°
- lstm: 57.9°

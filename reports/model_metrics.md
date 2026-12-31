# Model metrics - Lahore

Training run `train-20261231T082617-cd2bbc` at 2026-12-31 08:26:17.845674 UTC (scheduled).
Train rows: 17379, validation rows: 721 (from 2026-11-30 03:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.878**
Production model score on the same validation window: 0.848
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.285 | 1.298 | 1.169 | **lstm** |
| temperature | 1.613 | 0.993 | 1.074 | **random_forest** |
| precipitation | 1.361 | 0.799 | 0.767 | **lstm** |
| humidity | 1.482 | 0.937 | 0.893 | **lstm** |
| uv_index | 2.829 | 1.021 | 1.011 | **lstm** |
| wind | 1.111 | 0.768 | 0.793 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 71.486 | 46.198 | 0.544 |  |
| aqi | sarimax | 91.840 | 82.837 | 0.247 |  |
| aqi | random_forest | 92.766 | 79.401 | 0.232 |  |
| aqi | lstm | 83.586 | 69.106 | 0.377 | yes |
| temperature | baseline | 1.504 | 1.123 | 0.796 |  |
| temperature | sarimax | 2.426 | 2.016 | 0.469 |  |
| temperature | random_forest | 1.493 | 1.111 | 0.799 | yes |
| temperature | lstm | 1.616 | 1.234 | 0.765 |  |
| precipitation | baseline | 0.486 | 0.105 | -0.900 |  |
| precipitation | sarimax | 0.472 | 0.376 | -0.793 |  |
| precipitation | random_forest | 0.405 | 0.123 | -0.318 |  |
| precipitation | lstm | 0.367 | 0.095 | -0.084 | yes |
| rain | baseline | 0.391 | 0.153 | -0.763 |  |
| rain | sarimax | 0.684 | 0.670 | -4.408 |  |
| rain | random_forest | 0.299 | 0.122 | -0.031 |  |
| rain | lstm | 0.304 | 0.106 | -0.070 | yes |
| humidity | baseline | 9.500 | 6.786 | 0.468 |  |
| humidity | sarimax | 14.077 | 11.208 | -0.168 |  |
| humidity | random_forest | 8.902 | 6.441 | 0.533 |  |
| humidity | lstm | 8.487 | 6.248 | 0.575 | yes |
| uv_index | baseline | 0.312 | 0.111 | 0.840 |  |
| uv_index | sarimax | 0.882 | 0.674 | -0.279 |  |
| uv_index | random_forest | 0.318 | 0.121 | 0.833 |  |
| uv_index | lstm | 0.315 | 0.140 | 0.837 | yes |
| wind_speed | baseline | 0.779 | 0.606 | -0.539 |  |
| wind_speed | sarimax | 0.799 | 0.647 | -0.619 |  |
| wind_speed | random_forest | 0.620 | 0.486 | 0.026 | yes |
| wind_speed | lstm | 0.626 | 0.483 | 0.006 |  |
| wind_dir_sin | baseline | 0.904 | 0.702 | -0.581 |  |
| wind_dir_sin | sarimax | 1.021 | 0.865 | -1.015 |  |
| wind_dir_sin | random_forest | 0.682 | 0.563 | 0.102 | yes |
| wind_dir_sin | lstm | 0.731 | 0.590 | -0.033 |  |
| wind_dir_cos | baseline | 0.743 | 0.549 | -0.710 |  |
| wind_dir_cos | sarimax | 0.876 | 0.768 | -1.380 |  |
| wind_dir_cos | random_forest | 0.560 | 0.454 | 0.030 | yes |
| wind_dir_cos | lstm | 0.569 | 0.433 | -0.004 |  |

Wind direction circular MAE (degrees):

- baseline: 66.9°
- sarimax: 94.7°
- random_forest: 56.2°
- lstm: 58.1°

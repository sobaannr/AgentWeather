# Model metrics - Lahore

Training run `train-20261227T073914-886457` at 2026-12-27 07:39:14.708545 UTC (scheduled).
Train rows: 17282, validation rows: 721 (from 2026-11-26 02:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.884**
Production model score on the same validation window: 0.858
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.298 | 1.192 | 1.193 | **random_forest** |
| temperature | 1.535 | 0.988 | 0.955 | **lstm** |
| precipitation | 2.086 | 0.815 | 0.787 | **lstm** |
| humidity | 2.246 | 0.925 | 0.905 | **lstm** |
| uv_index | 3.105 | 0.987 | 0.998 | **random_forest** |
| wind | 0.912 | 0.780 | 0.819 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 75.786 | 48.650 | 0.565 |  |
| aqi | sarimax | 98.403 | 85.279 | 0.267 |  |
| aqi | random_forest | 90.364 | 76.198 | 0.382 | yes |
| aqi | lstm | 90.385 | 72.959 | 0.382 |  |
| temperature | baseline | 1.373 | 0.997 | 0.831 |  |
| temperature | sarimax | 2.106 | 1.702 | 0.602 |  |
| temperature | random_forest | 1.356 | 0.984 | 0.835 |  |
| temperature | lstm | 1.311 | 0.979 | 0.846 | yes |
| precipitation | baseline | 0.485 | 0.102 | -0.892 |  |
| precipitation | sarimax | 0.899 | 0.855 | -5.511 |  |
| precipitation | random_forest | 0.407 | 0.122 | -0.331 |  |
| precipitation | lstm | 0.369 | 0.098 | -0.097 | yes |
| rain | baseline | 0.378 | 0.143 | -0.651 |  |
| rain | sarimax | 0.876 | 0.838 | -7.867 |  |
| rain | random_forest | 0.299 | 0.119 | -0.034 |  |
| rain | lstm | 0.307 | 0.101 | -0.087 | yes |
| humidity | baseline | 8.398 | 5.763 | 0.601 |  |
| humidity | sarimax | 18.865 | 16.360 | -1.013 |  |
| humidity | random_forest | 7.765 | 5.416 | 0.659 |  |
| humidity | lstm | 7.603 | 5.539 | 0.673 | yes |
| uv_index | baseline | 0.306 | 0.105 | 0.858 |  |
| uv_index | sarimax | 0.950 | 0.718 | -0.367 |  |
| uv_index | random_forest | 0.302 | 0.109 | 0.862 | yes |
| uv_index | lstm | 0.306 | 0.137 | 0.859 |  |
| wind_speed | baseline | 0.742 | 0.577 | -0.465 |  |
| wind_speed | sarimax | 0.763 | 0.612 | -0.548 |  |
| wind_speed | random_forest | 0.576 | 0.460 | 0.118 | yes |
| wind_speed | lstm | 0.610 | 0.472 | 0.009 |  |
| wind_dir_sin | baseline | 0.910 | 0.704 | -0.590 |  |
| wind_dir_sin | sarimax | 0.731 | 0.631 | -0.027 |  |
| wind_dir_sin | random_forest | 0.712 | 0.594 | 0.025 | yes |
| wind_dir_sin | lstm | 0.750 | 0.626 | -0.083 |  |
| wind_dir_cos | baseline | 0.699 | 0.515 | -0.477 |  |
| wind_dir_cos | sarimax | 0.633 | 0.551 | -0.213 |  |
| wind_dir_cos | random_forest | 0.546 | 0.443 | 0.098 | yes |
| wind_dir_cos | lstm | 0.566 | 0.441 | 0.030 |  |

Wind direction circular MAE (degrees):

- baseline: 64.9°
- sarimax: 70.5°
- random_forest: 58.8°
- lstm: 61.5°

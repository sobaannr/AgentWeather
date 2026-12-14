# Model metrics - Lahore

Training run `train-20261214T062850-b96276` at 2026-12-14 06:28:50.494005 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:wind_speed, data:pressure, model:temperature).
Train rows: 16974, validation rows: 721 (from 2026-11-13 06:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.875**
Production model score on the same validation window: 0.847
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.230 | 1.076 | 1.261 | **random_forest** |
| temperature | 3.806 | 0.982 | 0.894 | **lstm** |
| precipitation | 1.149 | 1.033 | 0.854 | **lstm** |
| humidity | 2.760 | 0.905 | 0.841 | **lstm** |
| uv_index | 3.294 | 0.962 | 0.958 | **lstm** |
| wind | 1.017 | 0.800 | 0.854 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 66.029 | 41.290 | 0.610 |  |
| aqi | sarimax | 81.211 | 58.194 | 0.410 |  |
| aqi | random_forest | 71.038 | 54.551 | 0.549 | yes |
| aqi | lstm | 83.233 | 65.804 | 0.381 |  |
| temperature | baseline | 1.098 | 0.764 | 0.929 |  |
| temperature | sarimax | 4.178 | 3.655 | -0.035 |  |
| temperature | random_forest | 1.078 | 0.739 | 0.931 |  |
| temperature | lstm | 0.981 | 0.707 | 0.943 | yes |
| precipitation | baseline | 0.172 | 0.036 | -0.746 |  |
| precipitation | sarimax | 0.166 | 0.091 | -0.622 |  |
| precipitation | random_forest | 0.225 | 0.072 | -1.985 |  |
| precipitation | lstm | 0.160 | 0.071 | -0.513 | yes |
| rain | baseline | 0.269 | 0.072 | -0.651 |  |
| rain | sarimax | 0.358 | 0.348 | -1.938 |  |
| rain | random_forest | 0.204 | 0.068 | 0.049 |  |
| rain | lstm | 0.209 | 0.058 | 0.001 | yes |
| humidity | baseline | 7.974 | 5.401 | 0.753 |  |
| humidity | sarimax | 22.006 | 17.796 | -0.879 |  |
| humidity | random_forest | 7.213 | 4.919 | 0.798 |  |
| humidity | lstm | 6.707 | 4.735 | 0.825 | yes |
| uv_index | baseline | 0.280 | 0.093 | 0.921 |  |
| uv_index | sarimax | 0.921 | 0.790 | 0.144 |  |
| uv_index | random_forest | 0.269 | 0.090 | 0.927 |  |
| uv_index | lstm | 0.268 | 0.115 | 0.928 | yes |
| wind_speed | baseline | 0.676 | 0.533 | -0.426 |  |
| wind_speed | sarimax | 0.760 | 0.604 | -0.804 |  |
| wind_speed | random_forest | 0.532 | 0.434 | 0.117 | yes |
| wind_speed | lstm | 0.604 | 0.486 | -0.137 |  |
| wind_dir_sin | baseline | 0.864 | 0.649 | -0.376 |  |
| wind_dir_sin | sarimax | 0.769 | 0.619 | -0.092 |  |
| wind_dir_sin | random_forest | 0.688 | 0.583 | 0.126 | yes |
| wind_dir_sin | lstm | 0.725 | 0.577 | 0.030 |  |
| wind_dir_cos | baseline | 0.608 | 0.451 | -0.284 |  |
| wind_dir_cos | sarimax | 0.629 | 0.478 | -0.374 |  |
| wind_dir_cos | random_forest | 0.496 | 0.404 | 0.144 | yes |
| wind_dir_cos | lstm | 0.504 | 0.410 | 0.115 |  |

Wind direction circular MAE (degrees):

- baseline: 57.2°
- sarimax: 56.3°
- random_forest: 52.5°
- lstm: 53.7°

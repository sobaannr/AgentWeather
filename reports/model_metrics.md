# Model metrics - Lahore

Training run `train-20261212T101403-70965c` at 2026-12-12 10:14:03.521273 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:wind_speed, data:pressure).
Train rows: 16930, validation rows: 721 (from 2026-11-11 10:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.864**
Production model score on the same validation window: 0.872
Promoted to registry: **True** (version 2)

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.341 | 1.055 | 1.258 | **random_forest** |
| temperature | 3.379 | 0.979 | 0.941 | **lstm** |
| precipitation | 1.143 | 1.027 | 0.788 | **lstm** |
| humidity | 3.382 | 0.927 | 0.886 | **lstm** |
| uv_index | 3.250 | 0.972 | 0.908 | **lstm** |
| wind | 0.962 | 0.803 | 0.821 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.904 | 41.171 | 0.607 |  |
| aqi | sarimax | 88.375 | 57.583 | 0.294 |  |
| aqi | random_forest | 69.508 | 51.707 | 0.563 | yes |
| aqi | lstm | 82.919 | 61.977 | 0.378 |  |
| temperature | baseline | 1.124 | 0.783 | 0.927 |  |
| temperature | sarimax | 3.796 | 3.260 | 0.167 |  |
| temperature | random_forest | 1.100 | 0.760 | 0.930 |  |
| temperature | lstm | 1.057 | 0.761 | 0.935 | yes |
| precipitation | baseline | 0.173 | 0.037 | -0.751 |  |
| precipitation | sarimax | 0.176 | 0.104 | -0.826 |  |
| precipitation | random_forest | 0.225 | 0.071 | -1.965 |  |
| precipitation | lstm | 0.140 | 0.064 | -0.142 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.352 | 0.340 | -1.687 |  |
| rain | random_forest | 0.210 | 0.069 | 0.046 |  |
| rain | lstm | 0.214 | 0.063 | 0.006 | yes |
| humidity | baseline | 7.843 | 5.243 | 0.761 |  |
| humidity | sarimax | 26.528 | 21.718 | -1.733 |  |
| humidity | random_forest | 7.267 | 5.008 | 0.795 |  |
| humidity | lstm | 6.948 | 4.991 | 0.813 | yes |
| uv_index | baseline | 0.290 | 0.098 | 0.917 |  |
| uv_index | sarimax | 0.943 | 0.794 | 0.122 |  |
| uv_index | random_forest | 0.282 | 0.095 | 0.921 |  |
| uv_index | lstm | 0.263 | 0.107 | 0.931 | yes |
| wind_speed | baseline | 0.726 | 0.566 | -0.464 |  |
| wind_speed | sarimax | 0.769 | 0.600 | -0.642 |  |
| wind_speed | random_forest | 0.566 | 0.448 | 0.111 | yes |
| wind_speed | lstm | 0.604 | 0.482 | -0.015 |  |
| wind_dir_sin | baseline | 0.865 | 0.653 | -0.372 |  |
| wind_dir_sin | sarimax | 0.783 | 0.641 | -0.122 |  |
| wind_dir_sin | random_forest | 0.712 | 0.601 | 0.070 | yes |
| wind_dir_sin | lstm | 0.720 | 0.586 | 0.050 |  |
| wind_dir_cos | baseline | 0.633 | 0.469 | -0.334 |  |
| wind_dir_cos | sarimax | 0.584 | 0.431 | -0.138 |  |
| wind_dir_cos | random_forest | 0.510 | 0.417 | 0.133 | yes |
| wind_dir_cos | lstm | 0.506 | 0.398 | 0.148 |  |

Wind direction circular MAE (degrees):

- baseline: 58.5°
- sarimax: 58.1°
- random_forest: 54.4°
- lstm: 54.2°

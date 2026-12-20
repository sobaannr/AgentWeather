# Model metrics - Lahore

Training run `train-20261220T065024-76058e` at 2026-12-20 06:50:24.221483 UTC (scheduled).
Train rows: 17118, validation rows: 721 (from 2026-11-19 06:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.881**
Production model score on the same validation window: 0.848
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.268 | 1.199 | 1.232 | **random_forest** |
| temperature | 4.119 | 1.001 | 0.980 | **lstm** |
| precipitation | 1.744 | 1.030 | 0.807 | **lstm** |
| humidity | 2.956 | 0.901 | 0.861 | **lstm** |
| uv_index | 2.880 | 0.944 | 1.019 | **random_forest** |
| wind | 0.940 | 0.776 | 0.806 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 67.593 | 42.931 | 0.570 |  |
| aqi | sarimax | 85.700 | 62.816 | 0.309 |  |
| aqi | random_forest | 81.065 | 65.994 | 0.382 | yes |
| aqi | lstm | 83.279 | 64.152 | 0.348 |  |
| temperature | baseline | 1.223 | 0.878 | 0.904 |  |
| temperature | sarimax | 5.036 | 4.529 | -0.621 |  |
| temperature | random_forest | 1.224 | 0.871 | 0.904 |  |
| temperature | lstm | 1.198 | 0.880 | 0.908 | yes |
| precipitation | baseline | 0.176 | 0.039 | -0.761 |  |
| precipitation | sarimax | 0.377 | 0.336 | -7.070 |  |
| precipitation | random_forest | 0.228 | 0.076 | -1.966 |  |
| precipitation | lstm | 0.148 | 0.056 | -0.253 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.375 | 0.367 | -2.053 |  |
| rain | random_forest | 0.212 | 0.071 | 0.024 |  |
| rain | lstm | 0.215 | 0.063 | 0.000 | yes |
| humidity | baseline | 8.132 | 5.456 | 0.693 |  |
| humidity | sarimax | 24.038 | 21.026 | -1.679 |  |
| humidity | random_forest | 7.330 | 4.956 | 0.751 |  |
| humidity | lstm | 6.999 | 4.796 | 0.773 | yes |
| uv_index | baseline | 0.304 | 0.103 | 0.892 |  |
| uv_index | sarimax | 0.876 | 0.721 | 0.105 |  |
| uv_index | random_forest | 0.287 | 0.097 | 0.904 | yes |
| uv_index | lstm | 0.310 | 0.127 | 0.888 |  |
| wind_speed | baseline | 0.713 | 0.545 | -0.488 |  |
| wind_speed | sarimax | 0.832 | 0.666 | -1.023 |  |
| wind_speed | random_forest | 0.541 | 0.437 | 0.143 | yes |
| wind_speed | lstm | 0.576 | 0.451 | 0.028 |  |
| wind_dir_sin | baseline | 0.915 | 0.700 | -0.545 |  |
| wind_dir_sin | sarimax | 0.750 | 0.629 | -0.039 |  |
| wind_dir_sin | random_forest | 0.705 | 0.586 | 0.083 | yes |
| wind_dir_sin | lstm | 0.736 | 0.601 | -0.001 |  |
| wind_dir_cos | baseline | 0.649 | 0.483 | -0.383 |  |
| wind_dir_cos | sarimax | 0.541 | 0.414 | 0.038 |  |
| wind_dir_cos | random_forest | 0.518 | 0.425 | 0.117 | yes |
| wind_dir_cos | lstm | 0.523 | 0.428 | 0.102 |  |

Wind direction circular MAE (degrees):

- baseline: 62.6°
- sarimax: 57.7°
- random_forest: 54.9°
- lstm: 57.1°

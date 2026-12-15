# Model metrics - Lahore

Training run `train-20261215T033946-cd156f` at 2026-12-15 03:39:46.275855 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:wind_speed, data:pressure).
Train rows: 16995, validation rows: 721 (from 2026-11-14 03:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.887**
Production model score on the same validation window: 0.848
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.243 | 1.106 | 1.163 | **random_forest** |
| temperature | 4.231 | 0.981 | 0.911 | **lstm** |
| precipitation | 1.139 | 1.034 | 0.857 | **lstm** |
| humidity | 2.704 | 0.897 | 0.872 | **lstm** |
| uv_index | 3.286 | 0.970 | 1.027 | **random_forest** |
| wind | 0.953 | 0.804 | 0.825 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 66.091 | 41.340 | 0.612 |  |
| aqi | sarimax | 82.129 | 61.027 | 0.401 |  |
| aqi | random_forest | 73.126 | 56.667 | 0.525 | yes |
| aqi | lstm | 76.835 | 58.181 | 0.476 |  |
| temperature | baseline | 1.107 | 0.773 | 0.927 |  |
| temperature | sarimax | 4.682 | 4.175 | -0.305 |  |
| temperature | random_forest | 1.085 | 0.747 | 0.930 |  |
| temperature | lstm | 1.008 | 0.729 | 0.939 | yes |
| precipitation | baseline | 0.172 | 0.036 | -0.746 |  |
| precipitation | sarimax | 0.156 | 0.077 | -0.432 |  |
| precipitation | random_forest | 0.225 | 0.071 | -1.982 |  |
| precipitation | lstm | 0.161 | 0.062 | -0.522 | yes |
| rain | baseline | 0.269 | 0.072 | -0.651 |  |
| rain | sarimax | 0.369 | 0.361 | -2.111 |  |
| rain | random_forest | 0.204 | 0.066 | 0.044 |  |
| rain | lstm | 0.210 | 0.053 | -0.007 | yes |
| humidity | baseline | 7.885 | 5.270 | 0.758 |  |
| humidity | sarimax | 21.320 | 17.264 | -0.772 |  |
| humidity | random_forest | 7.070 | 4.779 | 0.805 |  |
| humidity | lstm | 6.877 | 4.965 | 0.816 | yes |
| uv_index | baseline | 0.279 | 0.093 | 0.920 |  |
| uv_index | sarimax | 0.917 | 0.786 | 0.141 |  |
| uv_index | random_forest | 0.271 | 0.089 | 0.925 | yes |
| uv_index | lstm | 0.287 | 0.117 | 0.916 |  |
| wind_speed | baseline | 0.668 | 0.528 | -0.366 |  |
| wind_speed | sarimax | 0.676 | 0.549 | -0.400 |  |
| wind_speed | random_forest | 0.525 | 0.428 | 0.157 | yes |
| wind_speed | lstm | 0.540 | 0.432 | 0.107 |  |
| wind_dir_sin | baseline | 0.851 | 0.632 | -0.322 |  |
| wind_dir_sin | sarimax | 0.712 | 0.606 | 0.074 |  |
| wind_dir_sin | random_forest | 0.681 | 0.576 | 0.154 | yes |
| wind_dir_sin | lstm | 0.717 | 0.588 | 0.062 |  |
| wind_dir_cos | baseline | 0.600 | 0.442 | -0.275 |  |
| wind_dir_cos | sarimax | 0.605 | 0.459 | -0.297 |  |
| wind_dir_cos | random_forest | 0.496 | 0.403 | 0.126 | yes |
| wind_dir_cos | lstm | 0.494 | 0.397 | 0.137 |  |

Wind direction circular MAE (degrees):

- baseline: 55.9°
- sarimax: 55.6°
- random_forest: 51.8°
- lstm: 54.6°

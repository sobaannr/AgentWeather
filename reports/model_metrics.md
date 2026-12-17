# Model metrics - Lahore

Training run `train-20261217T073222-2a10e2` at 2026-12-17 07:32:22.613128 UTC (scheduled).
Train rows: 17042, validation rows: 721 (from 2026-11-16 02:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.893**
Production model score on the same validation window: 0.851
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.262 | 1.149 | 1.250 | **random_forest** |
| temperature | 4.572 | 0.987 | 0.957 | **lstm** |
| precipitation | 1.126 | 1.041 | 0.857 | **lstm** |
| humidity | 2.572 | 0.900 | 0.868 | **lstm** |
| uv_index | 3.066 | 0.969 | 1.073 | **random_forest** |
| wind | 1.023 | 0.793 | 0.819 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.844 | 41.435 | 0.602 |  |
| aqi | sarimax | 83.097 | 63.044 | 0.366 |  |
| aqi | random_forest | 75.683 | 60.108 | 0.474 | yes |
| aqi | lstm | 82.323 | 64.970 | 0.378 |  |
| temperature | baseline | 1.119 | 0.783 | 0.923 |  |
| temperature | sarimax | 5.117 | 4.622 | -0.604 |  |
| temperature | random_forest | 1.104 | 0.761 | 0.925 |  |
| temperature | lstm | 1.071 | 0.764 | 0.930 | yes |
| precipitation | baseline | 0.174 | 0.037 | -0.722 |  |
| precipitation | sarimax | 0.145 | 0.060 | -0.204 |  |
| precipitation | random_forest | 0.228 | 0.074 | -1.946 |  |
| precipitation | lstm | 0.161 | 0.060 | -0.471 | yes |
| rain | baseline | 0.274 | 0.075 | -0.622 |  |
| rain | sarimax | 0.387 | 0.382 | -2.249 |  |
| rain | random_forest | 0.212 | 0.068 | 0.030 |  |
| rain | lstm | 0.216 | 0.055 | -0.011 | yes |
| humidity | baseline | 7.802 | 5.141 | 0.748 |  |
| humidity | sarimax | 20.070 | 16.365 | -0.669 |  |
| humidity | random_forest | 7.025 | 4.683 | 0.795 |  |
| humidity | lstm | 6.775 | 4.697 | 0.810 | yes |
| uv_index | baseline | 0.293 | 0.096 | 0.909 |  |
| uv_index | sarimax | 0.897 | 0.761 | 0.148 |  |
| uv_index | random_forest | 0.284 | 0.092 | 0.915 | yes |
| uv_index | lstm | 0.314 | 0.129 | 0.896 |  |
| wind_speed | baseline | 0.674 | 0.534 | -0.425 |  |
| wind_speed | sarimax | 0.803 | 0.643 | -1.023 |  |
| wind_speed | random_forest | 0.520 | 0.427 | 0.150 | yes |
| wind_speed | lstm | 0.537 | 0.433 | 0.095 |  |
| wind_dir_sin | baseline | 0.882 | 0.661 | -0.413 |  |
| wind_dir_sin | sarimax | 0.722 | 0.624 | 0.052 |  |
| wind_dir_sin | random_forest | 0.695 | 0.585 | 0.120 | yes |
| wind_dir_sin | lstm | 0.747 | 0.604 | -0.014 |  |
| wind_dir_cos | baseline | 0.625 | 0.460 | -0.297 |  |
| wind_dir_cos | sarimax | 0.661 | 0.501 | -0.451 |  |
| wind_dir_cos | random_forest | 0.511 | 0.418 | 0.134 | yes |
| wind_dir_cos | lstm | 0.509 | 0.403 | 0.140 |  |

Wind direction circular MAE (degrees):

- baseline: 59.0°
- sarimax: 58.1°
- random_forest: 53.9°
- lstm: 57.4°

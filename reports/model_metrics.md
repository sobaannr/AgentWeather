# Model metrics - Lahore

Training run `train-20261217T211648-da4243` at 2026-12-17 21:16:48.324805 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:pressure).
Train rows: 17061, validation rows: 721 (from 2026-11-16 21:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.866**
Production model score on the same validation window: 0.846
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.280 | 1.176 | 1.170 | **lstm** |
| temperature | 4.407 | 0.995 | 0.958 | **lstm** |
| precipitation | 1.223 | 1.030 | 0.805 | **lstm** |
| humidity | 2.557 | 0.917 | 0.840 | **lstm** |
| uv_index | 2.953 | 0.947 | 0.859 | **lstm** |
| wind | 1.035 | 0.786 | 0.819 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.810 | 41.470 | 0.590 |  |
| aqi | sarimax | 84.209 | 64.426 | 0.329 |  |
| aqi | random_forest | 77.364 | 61.845 | 0.434 |  |
| aqi | lstm | 77.019 | 58.682 | 0.439 | yes |
| temperature | baseline | 1.137 | 0.798 | 0.919 |  |
| temperature | sarimax | 5.012 | 4.514 | -0.574 |  |
| temperature | random_forest | 1.131 | 0.783 | 0.920 |  |
| temperature | lstm | 1.090 | 0.783 | 0.926 | yes |
| precipitation | baseline | 0.176 | 0.039 | -0.761 |  |
| precipitation | sarimax | 0.243 | 0.183 | -2.354 |  |
| precipitation | random_forest | 0.229 | 0.075 | -1.974 |  |
| precipitation | lstm | 0.147 | 0.056 | -0.236 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.297 | 0.262 | -0.910 |  |
| rain | random_forest | 0.212 | 0.070 | 0.026 |  |
| rain | lstm | 0.215 | 0.061 | -0.004 | yes |
| humidity | baseline | 7.994 | 5.297 | 0.723 |  |
| humidity | sarimax | 20.443 | 16.851 | -0.813 |  |
| humidity | random_forest | 7.333 | 4.868 | 0.767 |  |
| humidity | lstm | 6.717 | 4.664 | 0.804 | yes |
| uv_index | baseline | 0.303 | 0.101 | 0.899 |  |
| uv_index | sarimax | 0.895 | 0.763 | 0.122 |  |
| uv_index | random_forest | 0.287 | 0.094 | 0.910 |  |
| uv_index | lstm | 0.260 | 0.108 | 0.926 | yes |
| wind_speed | baseline | 0.693 | 0.540 | -0.410 |  |
| wind_speed | sarimax | 0.892 | 0.709 | -1.332 |  |
| wind_speed | random_forest | 0.541 | 0.437 | 0.140 | yes |
| wind_speed | lstm | 0.567 | 0.451 | 0.056 |  |
| wind_dir_sin | baseline | 0.911 | 0.691 | -0.505 |  |
| wind_dir_sin | sarimax | 0.749 | 0.632 | -0.016 |  |
| wind_dir_sin | random_forest | 0.709 | 0.598 | 0.088 | yes |
| wind_dir_sin | lstm | 0.749 | 0.607 | -0.016 |  |
| wind_dir_cos | baseline | 0.634 | 0.468 | -0.356 |  |
| wind_dir_cos | sarimax | 0.632 | 0.475 | -0.347 |  |
| wind_dir_cos | random_forest | 0.506 | 0.410 | 0.138 | yes |
| wind_dir_cos | lstm | 0.517 | 0.410 | 0.098 |  |

Wind direction circular MAE (degrees):

- baseline: 61.4°
- sarimax: 58.5°
- random_forest: 54.4°
- lstm: 57.1°

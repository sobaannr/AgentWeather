# Model metrics - Lahore

Training run `train-20270101T072632-8af834` at 2027-01-01 07:26:32.727870 UTC (drift: data:aqi, data:pm25, data:humidity, data:pressure, model:humidity).
Train rows: 17407, validation rows: 721 (from 2026-12-01 07:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.871**
Production model score on the same validation window: 0.844
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.182 | 1.274 | 1.149 | **lstm** |
| temperature | 1.509 | 0.998 | 0.988 | **lstm** |
| precipitation | 1.130 | 0.801 | 0.766 | **lstm** |
| humidity | 1.295 | 0.936 | 0.943 | **random_forest** |
| uv_index | 2.652 | 1.021 | 0.938 | **lstm** |
| wind | 1.402 | 0.766 | 0.776 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 73.798 | 48.270 | 0.439 |  |
| aqi | sarimax | 87.206 | 77.192 | 0.217 |  |
| aqi | random_forest | 94.032 | 79.485 | 0.090 |  |
| aqi | lstm | 84.795 | 70.178 | 0.260 | yes |
| temperature | baseline | 1.517 | 1.147 | 0.789 |  |
| temperature | sarimax | 2.289 | 1.914 | 0.520 |  |
| temperature | random_forest | 1.514 | 1.141 | 0.790 |  |
| temperature | lstm | 1.498 | 1.142 | 0.794 | yes |
| precipitation | baseline | 0.486 | 0.105 | -0.900 |  |
| precipitation | sarimax | 0.379 | 0.200 | -0.158 |  |
| precipitation | random_forest | 0.406 | 0.123 | -0.328 |  |
| precipitation | lstm | 0.367 | 0.097 | -0.082 | yes |
| rain | baseline | 0.391 | 0.153 | -0.763 |  |
| rain | sarimax | 0.578 | 0.564 | -2.858 |  |
| rain | random_forest | 0.299 | 0.124 | -0.036 |  |
| rain | lstm | 0.304 | 0.108 | -0.065 | yes |
| humidity | baseline | 9.582 | 6.892 | 0.456 |  |
| humidity | sarimax | 12.413 | 9.527 | 0.088 |  |
| humidity | random_forest | 8.968 | 6.536 | 0.524 | yes |
| humidity | lstm | 9.040 | 6.537 | 0.516 |  |
| uv_index | baseline | 0.311 | 0.110 | 0.845 |  |
| uv_index | sarimax | 0.824 | 0.644 | -0.087 |  |
| uv_index | random_forest | 0.317 | 0.120 | 0.839 |  |
| uv_index | lstm | 0.292 | 0.126 | 0.864 | yes |
| wind_speed | baseline | 0.790 | 0.615 | -0.683 |  |
| wind_speed | sarimax | 0.841 | 0.682 | -0.904 |  |
| wind_speed | random_forest | 0.619 | 0.482 | -0.032 | yes |
| wind_speed | lstm | 0.624 | 0.482 | -0.048 |  |
| wind_dir_sin | baseline | 0.884 | 0.675 | -0.520 |  |
| wind_dir_sin | sarimax | 1.813 | 1.561 | -5.397 |  |
| wind_dir_sin | random_forest | 0.671 | 0.551 | 0.125 | yes |
| wind_dir_sin | lstm | 0.691 | 0.560 | 0.070 |  |
| wind_dir_cos | baseline | 0.727 | 0.537 | -0.693 |  |
| wind_dir_cos | sarimax | 0.793 | 0.695 | -1.013 |  |
| wind_dir_cos | random_forest | 0.550 | 0.443 | 0.033 | yes |
| wind_dir_cos | lstm | 0.550 | 0.423 | 0.034 |  |

Wind direction circular MAE (degrees):

- baseline: 64.7°
- sarimax: 98.5°
- random_forest: 54.7°
- lstm: 55.2°

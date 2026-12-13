# Model metrics - Lahore

Training run `train-20261213T160046-6092d2` at 2026-12-13 16:00:46.485930 UTC (drift: data:aqi, data:pm25, data:temperature, data:wind_speed, data:pressure, model:temperature).
Train rows: 16959, validation rows: 721 (from 2026-11-12 15:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.863**
Production model score on the same validation window: 0.841
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.252 | 1.057 | 1.142 | **random_forest** |
| temperature | 3.745 | 0.966 | 0.875 | **lstm** |
| precipitation | 1.145 | 1.033 | 0.816 | **lstm** |
| humidity | 2.909 | 0.905 | 0.892 | **lstm** |
| uv_index | 3.335 | 0.964 | 0.942 | **lstm** |
| wind | 1.055 | 0.790 | 0.818 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.830 | 40.912 | 0.610 |  |
| aqi | sarimax | 82.449 | 56.218 | 0.389 |  |
| aqi | random_forest | 69.582 | 52.590 | 0.565 | yes |
| aqi | lstm | 75.198 | 55.171 | 0.492 |  |
| temperature | baseline | 1.120 | 0.782 | 0.923 |  |
| temperature | sarimax | 4.193 | 3.653 | -0.084 |  |
| temperature | random_forest | 1.082 | 0.746 | 0.928 |  |
| temperature | lstm | 0.980 | 0.702 | 0.941 | yes |
| precipitation | baseline | 0.172 | 0.037 | -0.755 |  |
| precipitation | sarimax | 0.172 | 0.100 | -0.757 |  |
| precipitation | random_forest | 0.227 | 0.073 | -2.039 |  |
| precipitation | lstm | 0.150 | 0.070 | -0.331 | yes |
| rain | baseline | 0.274 | 0.075 | -0.715 |  |
| rain | sarimax | 0.353 | 0.341 | -1.853 |  |
| rain | random_forest | 0.205 | 0.068 | 0.038 |  |
| rain | lstm | 0.208 | 0.060 | 0.007 | yes |
| humidity | baseline | 8.028 | 5.444 | 0.748 |  |
| humidity | sarimax | 23.350 | 18.918 | -1.131 |  |
| humidity | random_forest | 7.266 | 4.977 | 0.794 |  |
| humidity | lstm | 7.162 | 5.082 | 0.800 | yes |
| uv_index | baseline | 0.280 | 0.093 | 0.921 |  |
| uv_index | sarimax | 0.932 | 0.798 | 0.121 |  |
| uv_index | random_forest | 0.269 | 0.090 | 0.927 |  |
| uv_index | lstm | 0.263 | 0.107 | 0.930 | yes |
| wind_speed | baseline | 0.703 | 0.549 | -0.543 |  |
| wind_speed | sarimax | 0.781 | 0.616 | -0.905 |  |
| wind_speed | random_forest | 0.528 | 0.427 | 0.131 | yes |
| wind_speed | lstm | 0.559 | 0.446 | 0.023 |  |
| wind_dir_sin | baseline | 0.860 | 0.647 | -0.365 |  |
| wind_dir_sin | sarimax | 0.813 | 0.644 | -0.220 |  |
| wind_dir_sin | random_forest | 0.687 | 0.585 | 0.130 | yes |
| wind_dir_sin | lstm | 0.719 | 0.589 | 0.047 |  |
| wind_dir_cos | baseline | 0.610 | 0.453 | -0.290 |  |
| wind_dir_cos | sarimax | 0.675 | 0.520 | -0.584 |  |
| wind_dir_cos | random_forest | 0.501 | 0.408 | 0.128 | yes |
| wind_dir_cos | lstm | 0.502 | 0.409 | 0.124 |  |

Wind direction circular MAE (degrees):

- baseline: 57.1°
- sarimax: 56.9°
- random_forest: 52.2°
- lstm: 54.6°

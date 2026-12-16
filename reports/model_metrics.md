# Model metrics - Lahore

Training run `train-20261216T214817-d23a7a` at 2026-12-16 21:48:17.645775 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:pressure).
Train rows: 17037, validation rows: 721 (from 2026-11-15 21:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.881**
Production model score on the same validation window: 0.853
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.260 | 1.143 | 1.345 | **random_forest** |
| temperature | 4.549 | 0.990 | 0.967 | **lstm** |
| precipitation | 1.126 | 1.044 | 0.820 | **lstm** |
| humidity | 2.584 | 0.898 | 0.858 | **lstm** |
| uv_index | 3.092 | 0.968 | 0.928 | **lstm** |
| wind | 1.019 | 0.798 | 0.843 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 65.698 | 41.336 | 0.605 |  |
| aqi | sarimax | 82.780 | 62.756 | 0.373 |  |
| aqi | random_forest | 75.116 | 59.505 | 0.484 | yes |
| aqi | lstm | 88.354 | 70.370 | 0.286 |  |
| temperature | baseline | 1.117 | 0.782 | 0.922 |  |
| temperature | sarimax | 5.084 | 4.591 | -0.621 |  |
| temperature | random_forest | 1.106 | 0.761 | 0.923 |  |
| temperature | lstm | 1.081 | 0.786 | 0.927 | yes |
| precipitation | baseline | 0.174 | 0.037 | -0.722 |  |
| precipitation | sarimax | 0.147 | 0.062 | -0.227 |  |
| precipitation | random_forest | 0.229 | 0.074 | -1.977 |  |
| precipitation | lstm | 0.149 | 0.060 | -0.270 | yes |
| rain | baseline | 0.274 | 0.075 | -0.622 |  |
| rain | sarimax | 0.385 | 0.379 | -2.214 |  |
| rain | random_forest | 0.211 | 0.068 | 0.032 |  |
| rain | lstm | 0.214 | 0.060 | 0.008 | yes |
| humidity | baseline | 7.802 | 5.141 | 0.745 |  |
| humidity | sarimax | 20.161 | 16.405 | -0.702 |  |
| humidity | random_forest | 7.006 | 4.660 | 0.794 |  |
| humidity | lstm | 6.696 | 4.653 | 0.812 | yes |
| uv_index | baseline | 0.293 | 0.096 | 0.909 |  |
| uv_index | sarimax | 0.905 | 0.771 | 0.133 |  |
| uv_index | random_forest | 0.283 | 0.092 | 0.915 |  |
| uv_index | lstm | 0.272 | 0.106 | 0.922 | yes |
| wind_speed | baseline | 0.670 | 0.532 | -0.414 |  |
| wind_speed | sarimax | 0.788 | 0.631 | -0.958 |  |
| wind_speed | random_forest | 0.521 | 0.427 | 0.143 | yes |
| wind_speed | lstm | 0.549 | 0.442 | 0.049 |  |
| wind_dir_sin | baseline | 0.880 | 0.658 | -0.396 |  |
| wind_dir_sin | sarimax | 0.719 | 0.634 | 0.068 |  |
| wind_dir_sin | random_forest | 0.700 | 0.591 | 0.116 | yes |
| wind_dir_sin | lstm | 0.763 | 0.614 | -0.050 |  |
| wind_dir_cos | baseline | 0.618 | 0.455 | -0.278 |  |
| wind_dir_cos | sarimax | 0.658 | 0.499 | -0.449 |  |
| wind_dir_cos | random_forest | 0.506 | 0.411 | 0.143 | yes |
| wind_dir_cos | lstm | 0.520 | 0.409 | 0.094 |  |

Wind direction circular MAE (degrees):

- baseline: 58.6°
- sarimax: 58.5°
- random_forest: 54.7°
- lstm: 58.1°

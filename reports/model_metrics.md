# Model metrics - Lahore

Training run `train-20261228T080620-0ae690` at 2026-12-28 08:06:20.810767 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:uv_index, data:pressure, model:temperature, model:precipitation, model:humidity, model:wind_speed).
Train rows: 17311, validation rows: 721 (from 2026-11-27 07:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.872**
Production model score on the same validation window: 0.853
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.295 | 1.196 | 1.045 | **lstm** |
| temperature | 1.413 | 1.001 | 0.973 | **lstm** |
| precipitation | 1.816 | 0.802 | 0.780 | **lstm** |
| humidity | 2.042 | 0.933 | 0.905 | **lstm** |
| uv_index | 2.923 | 1.031 | 1.104 | **random_forest** |
| wind | 0.971 | 0.779 | 0.812 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 76.908 | 50.328 | 0.555 |  |
| aqi | sarimax | 99.619 | 87.951 | 0.253 |  |
| aqi | random_forest | 91.960 | 78.845 | 0.364 |  |
| aqi | lstm | 80.380 | 63.758 | 0.514 | yes |
| temperature | baseline | 1.460 | 1.069 | 0.806 |  |
| temperature | sarimax | 2.063 | 1.653 | 0.612 |  |
| temperature | random_forest | 1.461 | 1.061 | 0.806 |  |
| temperature | lstm | 1.421 | 1.068 | 0.816 | yes |
| precipitation | baseline | 0.486 | 0.105 | -0.900 |  |
| precipitation | sarimax | 0.684 | 0.628 | -2.772 |  |
| precipitation | random_forest | 0.408 | 0.126 | -0.337 |  |
| precipitation | lstm | 0.378 | 0.092 | -0.152 | yes |
| rain | baseline | 0.391 | 0.153 | -0.763 |  |
| rain | sarimax | 0.868 | 0.831 | -7.707 |  |
| rain | random_forest | 0.299 | 0.119 | -0.033 |  |
| rain | lstm | 0.305 | 0.099 | -0.074 | yes |
| humidity | baseline | 8.580 | 5.994 | 0.573 |  |
| humidity | sarimax | 17.519 | 14.935 | -0.780 |  |
| humidity | random_forest | 8.007 | 5.697 | 0.628 |  |
| humidity | lstm | 7.763 | 5.692 | 0.650 | yes |
| uv_index | baseline | 0.311 | 0.110 | 0.848 |  |
| uv_index | sarimax | 0.910 | 0.701 | -0.302 |  |
| uv_index | random_forest | 0.321 | 0.121 | 0.838 | yes |
| uv_index | lstm | 0.344 | 0.159 | 0.814 |  |
| wind_speed | baseline | 0.751 | 0.587 | -0.465 |  |
| wind_speed | sarimax | 0.774 | 0.621 | -0.555 |  |
| wind_speed | random_forest | 0.596 | 0.474 | 0.076 | yes |
| wind_speed | lstm | 0.599 | 0.469 | 0.069 |  |
| wind_dir_sin | baseline | 0.897 | 0.700 | -0.593 |  |
| wind_dir_sin | sarimax | 0.728 | 0.634 | -0.050 |  |
| wind_dir_sin | random_forest | 0.698 | 0.581 | 0.035 | yes |
| wind_dir_sin | lstm | 0.780 | 0.633 | -0.202 |  |
| wind_dir_cos | baseline | 0.729 | 0.536 | -0.575 |  |
| wind_dir_cos | sarimax | 0.781 | 0.685 | -0.804 |  |
| wind_dir_cos | random_forest | 0.557 | 0.451 | 0.082 | yes |
| wind_dir_cos | lstm | 0.562 | 0.441 | 0.065 |  |

Wind direction circular MAE (degrees):

- baseline: 65.8°
- sarimax: 81.8°
- random_forest: 58.1°
- lstm: 61.6°

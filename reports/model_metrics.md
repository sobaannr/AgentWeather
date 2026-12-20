# Model metrics - Lahore

Training run `train-20261220T120736-7bdf20` at 2026-12-20 12:07:36.666753 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:pressure, model:temperature).
Train rows: 17123, validation rows: 721 (from 2026-11-19 11:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.874**
Production model score on the same validation window: 0.849
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.255 | 1.216 | 1.179 | **lstm** |
| temperature | 4.153 | 1.006 | 0.990 | **lstm** |
| precipitation | 3.594 | 1.028 | 0.812 | **lstm** |
| humidity | 2.959 | 0.901 | 0.852 | **lstm** |
| uv_index | 2.861 | 0.941 | 0.883 | **lstm** |
| wind | 0.921 | 0.779 | 0.799 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 67.649 | 42.993 | 0.570 |  |
| aqi | sarimax | 84.880 | 62.463 | 0.322 |  |
| aqi | random_forest | 82.273 | 67.405 | 0.363 |  |
| aqi | lstm | 79.737 | 58.797 | 0.402 | yes |
| temperature | baseline | 1.225 | 0.878 | 0.901 |  |
| temperature | sarimax | 5.086 | 4.585 | -0.707 |  |
| temperature | random_forest | 1.233 | 0.876 | 0.900 |  |
| temperature | lstm | 1.212 | 0.894 | 0.903 | yes |
| precipitation | baseline | 0.176 | 0.039 | -0.761 |  |
| precipitation | sarimax | 0.729 | 0.718 | -29.226 |  |
| precipitation | random_forest | 0.228 | 0.076 | -1.958 |  |
| precipitation | lstm | 0.149 | 0.060 | -0.269 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.849 | 0.832 | -14.596 |  |
| rain | random_forest | 0.212 | 0.071 | 0.027 |  |
| rain | lstm | 0.216 | 0.060 | -0.009 | yes |
| humidity | baseline | 8.151 | 5.476 | 0.687 |  |
| humidity | sarimax | 24.120 | 21.177 | -1.743 |  |
| humidity | random_forest | 7.342 | 4.930 | 0.746 |  |
| humidity | lstm | 6.943 | 4.854 | 0.773 | yes |
| uv_index | baseline | 0.304 | 0.103 | 0.889 |  |
| uv_index | sarimax | 0.869 | 0.729 | 0.095 |  |
| uv_index | random_forest | 0.286 | 0.096 | 0.902 |  |
| uv_index | lstm | 0.268 | 0.112 | 0.914 | yes |
| wind_speed | baseline | 0.718 | 0.549 | -0.499 |  |
| wind_speed | sarimax | 0.782 | 0.627 | -0.781 |  |
| wind_speed | random_forest | 0.550 | 0.443 | 0.120 | yes |
| wind_speed | lstm | 0.575 | 0.451 | 0.038 |  |
| wind_dir_sin | baseline | 0.915 | 0.702 | -0.547 |  |
| wind_dir_sin | sarimax | 0.769 | 0.635 | -0.092 |  |
| wind_dir_sin | random_forest | 0.708 | 0.589 | 0.074 | yes |
| wind_dir_sin | lstm | 0.735 | 0.607 | 0.002 |  |
| wind_dir_cos | baseline | 0.650 | 0.483 | -0.385 |  |
| wind_dir_cos | sarimax | 0.541 | 0.414 | 0.039 |  |
| wind_dir_cos | random_forest | 0.518 | 0.424 | 0.118 | yes |
| wind_dir_cos | lstm | 0.514 | 0.407 | 0.131 |  |

Wind direction circular MAE (degrees):

- baseline: 62.7°
- sarimax: 58.0°
- random_forest: 54.9°
- lstm: 57.8°

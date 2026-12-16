# Model metrics - Lahore

Training run `train-20261216T002227-f7c28e` at 2026-12-16 00:22:27.835363 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:wind_speed, data:pressure).
Train rows: 17016, validation rows: 721 (from 2026-11-15 00:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.877**
Production model score on the same validation window: 0.851
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.268 | 1.126 | 1.243 | **random_forest** |
| temperature | 4.364 | 0.986 | 0.938 | **lstm** |
| precipitation | 1.135 | 1.045 | 0.796 | **lstm** |
| humidity | 2.773 | 0.900 | 0.873 | **lstm** |
| uv_index | 3.244 | 0.963 | 1.096 | **random_forest** |
| wind | 0.981 | 0.801 | 0.830 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 66.183 | 41.617 | 0.612 |  |
| aqi | sarimax | 83.935 | 64.010 | 0.375 |  |
| aqi | random_forest | 74.529 | 58.722 | 0.508 | yes |
| aqi | lstm | 82.240 | 61.956 | 0.400 |  |
| temperature | baseline | 1.106 | 0.773 | 0.925 |  |
| temperature | sarimax | 4.826 | 4.335 | -0.429 |  |
| temperature | random_forest | 1.091 | 0.747 | 0.927 |  |
| temperature | lstm | 1.038 | 0.736 | 0.934 | yes |
| precipitation | baseline | 0.172 | 0.036 | -0.746 |  |
| precipitation | sarimax | 0.151 | 0.071 | -0.352 |  |
| precipitation | random_forest | 0.228 | 0.072 | -2.082 |  |
| precipitation | lstm | 0.141 | 0.056 | -0.168 | yes |
| rain | baseline | 0.269 | 0.072 | -0.651 |  |
| rain | sarimax | 0.374 | 0.366 | -2.194 |  |
| rain | random_forest | 0.205 | 0.065 | 0.040 |  |
| rain | lstm | 0.208 | 0.056 | 0.010 | yes |
| humidity | baseline | 7.825 | 5.178 | 0.755 |  |
| humidity | sarimax | 21.701 | 17.849 | -0.882 |  |
| humidity | random_forest | 7.041 | 4.755 | 0.802 |  |
| humidity | lstm | 6.829 | 4.759 | 0.814 | yes |
| uv_index | baseline | 0.278 | 0.091 | 0.921 |  |
| uv_index | sarimax | 0.901 | 0.768 | 0.173 |  |
| uv_index | random_forest | 0.268 | 0.087 | 0.927 | yes |
| uv_index | lstm | 0.304 | 0.116 | 0.906 |  |
| wind_speed | baseline | 0.674 | 0.534 | -0.399 |  |
| wind_speed | sarimax | 0.724 | 0.585 | -0.613 |  |
| wind_speed | random_forest | 0.526 | 0.432 | 0.149 | yes |
| wind_speed | lstm | 0.555 | 0.445 | 0.051 |  |
| wind_dir_sin | baseline | 0.859 | 0.634 | -0.330 |  |
| wind_dir_sin | sarimax | 0.707 | 0.622 | 0.099 |  |
| wind_dir_sin | random_forest | 0.684 | 0.577 | 0.155 | yes |
| wind_dir_sin | lstm | 0.717 | 0.578 | 0.074 |  |
| wind_dir_cos | baseline | 0.605 | 0.446 | -0.266 |  |
| wind_dir_cos | sarimax | 0.634 | 0.479 | -0.387 |  |
| wind_dir_cos | random_forest | 0.500 | 0.404 | 0.136 | yes |
| wind_dir_cos | lstm | 0.503 | 0.394 | 0.125 |  |

Wind direction circular MAE (degrees):

- baseline: 56.6°
- sarimax: 57.1°
- random_forest: 52.3°
- lstm: 53.9°

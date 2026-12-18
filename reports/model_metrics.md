# Model metrics - Lahore

Training run `train-20261218T065610-d8aa20` at 2026-12-18 06:56:10.633003 UTC (scheduled).
Train rows: 17070, validation rows: 721 (from 2026-11-17 06:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.874**
Production model score on the same validation window: 0.846
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.304 | 1.189 | 1.378 | **random_forest** |
| temperature | 4.409 | 0.998 | 0.943 | **lstm** |
| precipitation | 2.251 | 1.034 | 0.806 | **lstm** |
| humidity | 2.470 | 0.910 | 0.835 | **lstm** |
| uv_index | 2.935 | 0.945 | 0.963 | **random_forest** |
| wind | 1.072 | 0.781 | 0.806 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 66.343 | 41.974 | 0.583 |  |
| aqi | sarimax | 86.514 | 66.619 | 0.291 |  |
| aqi | random_forest | 78.901 | 63.263 | 0.411 | yes |
| aqi | lstm | 91.445 | 70.433 | 0.208 |  |
| temperature | baseline | 1.141 | 0.804 | 0.921 |  |
| temperature | sarimax | 5.030 | 4.512 | -0.534 |  |
| temperature | random_forest | 1.139 | 0.793 | 0.921 |  |
| temperature | lstm | 1.075 | 0.783 | 0.930 | yes |
| precipitation | baseline | 0.176 | 0.039 | -0.761 |  |
| precipitation | sarimax | 0.621 | 0.544 | -20.914 |  |
| precipitation | random_forest | 0.230 | 0.075 | -2.017 |  |
| precipitation | lstm | 0.147 | 0.050 | -0.231 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.272 | 0.203 | -0.597 |  |
| rain | random_forest | 0.212 | 0.069 | 0.030 |  |
| rain | lstm | 0.216 | 0.056 | -0.012 | yes |
| humidity | baseline | 8.065 | 5.384 | 0.719 |  |
| humidity | sarimax | 19.918 | 16.405 | -0.717 |  |
| humidity | random_forest | 7.341 | 4.905 | 0.767 |  |
| humidity | lstm | 6.731 | 4.760 | 0.804 | yes |
| uv_index | baseline | 0.303 | 0.101 | 0.899 |  |
| uv_index | sarimax | 0.890 | 0.756 | 0.133 |  |
| uv_index | random_forest | 0.286 | 0.095 | 0.910 | yes |
| uv_index | lstm | 0.292 | 0.124 | 0.907 |  |
| wind_speed | baseline | 0.689 | 0.536 | -0.394 |  |
| wind_speed | sarimax | 0.954 | 0.759 | -1.672 |  |
| wind_speed | random_forest | 0.532 | 0.430 | 0.170 | yes |
| wind_speed | lstm | 0.562 | 0.446 | 0.073 |  |
| wind_dir_sin | baseline | 0.904 | 0.685 | -0.486 |  |
| wind_dir_sin | sarimax | 0.748 | 0.630 | -0.016 |  |
| wind_dir_sin | random_forest | 0.702 | 0.588 | 0.104 | yes |
| wind_dir_sin | lstm | 0.731 | 0.594 | 0.028 |  |
| wind_dir_cos | baseline | 0.630 | 0.465 | -0.367 |  |
| wind_dir_cos | sarimax | 0.634 | 0.476 | -0.382 |  |
| wind_dir_cos | random_forest | 0.501 | 0.407 | 0.138 | yes |
| wind_dir_cos | lstm | 0.501 | 0.403 | 0.136 |  |

Wind direction circular MAE (degrees):

- baseline: 60.8°
- sarimax: 57.8°
- random_forest: 53.6°
- lstm: 56.2°

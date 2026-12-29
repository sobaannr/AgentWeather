# Model metrics - Lahore

Training run `train-20261229T084504-eb87f3` at 2026-12-29 08:45:04.323087 UTC (scheduled).
Train rows: 17330, validation rows: 721 (from 2026-11-28 02:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.871**
Production model score on the same validation window: 0.85
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.285 | 1.217 | 1.192 | **lstm** |
| temperature | 1.419 | 0.997 | 1.000 | **random_forest** |
| precipitation | 1.161 | 0.801 | 0.767 | **lstm** |
| humidity | 1.902 | 0.932 | 0.921 | **lstm** |
| uv_index | 2.974 | 1.036 | 0.905 | **lstm** |
| wind | 1.044 | 0.764 | 0.808 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 76.774 | 50.058 | 0.558 |  |
| aqi | sarimax | 98.665 | 87.586 | 0.269 |  |
| aqi | random_forest | 93.457 | 80.531 | 0.345 |  |
| aqi | lstm | 91.535 | 76.667 | 0.371 | yes |
| temperature | baseline | 1.490 | 1.105 | 0.798 |  |
| temperature | sarimax | 2.115 | 1.708 | 0.594 |  |
| temperature | random_forest | 1.486 | 1.097 | 0.799 | yes |
| temperature | lstm | 1.491 | 1.115 | 0.798 |  |
| precipitation | baseline | 0.486 | 0.105 | -0.900 |  |
| precipitation | sarimax | 0.378 | 0.215 | -0.152 |  |
| precipitation | random_forest | 0.406 | 0.125 | -0.326 |  |
| precipitation | lstm | 0.368 | 0.097 | -0.092 | yes |
| rain | baseline | 0.391 | 0.153 | -0.763 |  |
| rain | sarimax | 0.603 | 0.593 | -3.198 |  |
| rain | random_forest | 0.299 | 0.121 | -0.034 |  |
| rain | lstm | 0.303 | 0.102 | -0.063 | yes |
| humidity | baseline | 8.648 | 6.090 | 0.552 |  |
| humidity | sarimax | 16.451 | 13.817 | -0.620 |  |
| humidity | random_forest | 8.059 | 5.739 | 0.611 |  |
| humidity | lstm | 7.965 | 5.944 | 0.620 | yes |
| uv_index | baseline | 0.312 | 0.111 | 0.845 |  |
| uv_index | sarimax | 0.927 | 0.701 | -0.374 |  |
| uv_index | random_forest | 0.323 | 0.122 | 0.833 |  |
| uv_index | lstm | 0.282 | 0.129 | 0.873 | yes |
| wind_speed | baseline | 0.762 | 0.598 | -0.505 |  |
| wind_speed | sarimax | 0.927 | 0.757 | -1.231 |  |
| wind_speed | random_forest | 0.595 | 0.473 | 0.080 | yes |
| wind_speed | lstm | 0.630 | 0.491 | -0.030 |  |
| wind_dir_sin | baseline | 0.916 | 0.718 | -0.663 |  |
| wind_dir_sin | sarimax | 0.767 | 0.664 | -0.165 |  |
| wind_dir_sin | random_forest | 0.684 | 0.568 | 0.071 | yes |
| wind_dir_sin | lstm | 0.763 | 0.608 | -0.155 |  |
| wind_dir_cos | baseline | 0.738 | 0.540 | -0.614 |  |
| wind_dir_cos | sarimax | 0.795 | 0.702 | -0.874 |  |
| wind_dir_cos | random_forest | 0.563 | 0.460 | 0.062 | yes |
| wind_dir_cos | lstm | 0.564 | 0.440 | 0.059 |  |

Wind direction circular MAE (degrees):

- baseline: 67.3°
- sarimax: 85.6°
- random_forest: 56.8°
- lstm: 59.9°

# Model metrics - Lahore

Training run `train-20261226T074110-92d402` at 2026-12-26 07:41:10.418802 UTC (scheduled).
Train rows: 17258, validation rows: 721 (from 2026-11-25 02:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.908**
Production model score on the same validation window: 0.892
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.486 | 1.321 | 1.215 | **lstm** |
| temperature | 1.628 | 1.006 | 0.979 | **lstm** |
| precipitation | 1.332 | 0.928 | 0.893 | **lstm** |
| humidity | 2.180 | 0.929 | 0.926 | **lstm** |
| uv_index | 3.007 | 0.973 | 0.930 | **lstm** |
| wind | 0.886 | 0.779 | 0.796 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 69.235 | 43.851 | 0.631 |  |
| aqi | sarimax | 102.878 | 90.746 | 0.185 |  |
| aqi | random_forest | 91.448 | 77.131 | 0.356 |  |
| aqi | lstm | 84.125 | 67.272 | 0.455 | yes |
| temperature | baseline | 1.290 | 0.943 | 0.859 |  |
| temperature | sarimax | 2.100 | 1.671 | 0.626 |  |
| temperature | random_forest | 1.297 | 0.937 | 0.857 |  |
| temperature | lstm | 1.263 | 0.936 | 0.865 | yes |
| precipitation | baseline | 0.384 | 0.077 | -0.195 |  |
| precipitation | sarimax | 0.488 | 0.327 | -0.929 |  |
| precipitation | random_forest | 0.398 | 0.109 | -0.281 |  |
| precipitation | lstm | 0.362 | 0.087 | -0.062 | yes |
| rain | baseline | 0.345 | 0.119 | -0.518 |  |
| rain | sarimax | 0.482 | 0.376 | -1.951 |  |
| rain | random_forest | 0.284 | 0.109 | -0.023 |  |
| rain | lstm | 0.291 | 0.090 | -0.080 | yes |
| humidity | baseline | 8.331 | 5.692 | 0.623 |  |
| humidity | sarimax | 18.164 | 15.616 | -0.791 |  |
| humidity | random_forest | 7.741 | 5.462 | 0.675 |  |
| humidity | lstm | 7.715 | 5.595 | 0.677 | yes |
| uv_index | baseline | 0.305 | 0.103 | 0.865 |  |
| uv_index | sarimax | 0.916 | 0.706 | -0.218 |  |
| uv_index | random_forest | 0.297 | 0.103 | 0.872 |  |
| uv_index | lstm | 0.283 | 0.122 | 0.884 | yes |
| wind_speed | baseline | 0.718 | 0.558 | -0.417 |  |
| wind_speed | sarimax | 0.732 | 0.586 | -0.470 |  |
| wind_speed | random_forest | 0.561 | 0.444 | 0.135 | yes |
| wind_speed | lstm | 0.588 | 0.457 | 0.051 |  |
| wind_dir_sin | baseline | 0.914 | 0.705 | -0.554 |  |
| wind_dir_sin | sarimax | 0.742 | 0.640 | -0.023 |  |
| wind_dir_sin | random_forest | 0.715 | 0.598 | 0.048 | yes |
| wind_dir_sin | lstm | 0.736 | 0.608 | -0.008 |  |
| wind_dir_cos | baseline | 0.681 | 0.501 | -0.474 |  |
| wind_dir_cos | sarimax | 0.565 | 0.480 | -0.013 |  |
| wind_dir_cos | random_forest | 0.526 | 0.427 | 0.119 | yes |
| wind_dir_cos | lstm | 0.521 | 0.413 | 0.137 |  |

Wind direction circular MAE (degrees):

- baseline: 64.2°
- sarimax: 63.9°
- random_forest: 57.6°
- lstm: 57.6°

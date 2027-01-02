# Model metrics - Lahore

Training run `train-20270102T081312-64dbf8` at 2027-01-02 08:13:12.460847 UTC (scheduled).
Train rows: 17426, validation rows: 721 (from 2026-12-02 02:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.863**
Production model score on the same validation window: 0.841
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.437 | 1.249 | 1.147 | **lstm** |
| temperature | 1.398 | 1.007 | 0.908 | **lstm** |
| precipitation | 1.083 | 0.801 | 0.770 | **lstm** |
| humidity | 1.229 | 0.941 | 0.877 | **lstm** |
| uv_index | 2.650 | 1.021 | 1.022 | **random_forest** |
| wind | 1.404 | 0.759 | 0.768 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 75.884 | 50.528 | 0.381 |  |
| aqi | sarimax | 109.059 | 98.403 | -0.279 |  |
| aqi | random_forest | 94.803 | 79.974 | 0.033 |  |
| aqi | lstm | 87.064 | 67.650 | 0.185 | yes |
| temperature | baseline | 1.551 | 1.181 | 0.772 |  |
| temperature | sarimax | 2.168 | 1.806 | 0.555 |  |
| temperature | random_forest | 1.562 | 1.186 | 0.769 |  |
| temperature | lstm | 1.408 | 1.063 | 0.812 | yes |
| precipitation | baseline | 0.486 | 0.105 | -0.900 |  |
| precipitation | sarimax | 0.365 | 0.171 | -0.073 |  |
| precipitation | random_forest | 0.405 | 0.124 | -0.323 |  |
| precipitation | lstm | 0.375 | 0.104 | -0.130 | yes |
| rain | baseline | 0.391 | 0.153 | -0.763 |  |
| rain | sarimax | 0.553 | 0.546 | -2.531 |  |
| rain | random_forest | 0.300 | 0.125 | -0.039 |  |
| rain | lstm | 0.300 | 0.113 | -0.043 | yes |
| humidity | baseline | 9.541 | 6.832 | 0.454 |  |
| humidity | sarimax | 11.729 | 8.911 | 0.175 |  |
| humidity | random_forest | 8.982 | 6.527 | 0.516 |  |
| humidity | lstm | 8.372 | 6.186 | 0.580 | yes |
| uv_index | baseline | 0.311 | 0.110 | 0.847 |  |
| uv_index | sarimax | 0.823 | 0.633 | -0.077 |  |
| uv_index | random_forest | 0.317 | 0.119 | 0.840 | yes |
| uv_index | lstm | 0.317 | 0.148 | 0.840 |  |
| wind_speed | baseline | 0.789 | 0.612 | -0.764 |  |
| wind_speed | sarimax | 0.782 | 0.632 | -0.732 |  |
| wind_speed | random_forest | 0.610 | 0.471 | -0.054 | yes |
| wind_speed | lstm | 0.611 | 0.470 | -0.057 |  |
| wind_dir_sin | baseline | 0.872 | 0.662 | -0.490 |  |
| wind_dir_sin | sarimax | 1.941 | 1.681 | -6.394 |  |
| wind_dir_sin | random_forest | 0.661 | 0.543 | 0.142 | yes |
| wind_dir_sin | lstm | 0.684 | 0.558 | 0.083 |  |
| wind_dir_cos | baseline | 0.729 | 0.539 | -0.741 |  |
| wind_dir_cos | sarimax | 0.725 | 0.636 | -0.723 |  |
| wind_dir_cos | random_forest | 0.543 | 0.438 | 0.035 | yes |
| wind_dir_cos | lstm | 0.543 | 0.433 | 0.033 |  |

Wind direction circular MAE (degrees):

- baseline: 64.1°
- sarimax: 99.2°
- random_forest: 53.1°
- lstm: 54.5°

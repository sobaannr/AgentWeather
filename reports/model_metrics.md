# Model metrics - Lahore

Training run `train-20261224T225418-2d3992` at 2026-12-24 22:54:18.486993 UTC (manual).
Train rows: 17230, validation rows: 721 (from 2026-11-23 22:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.885**
Production model score on the same validation window: 0.86
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.410 | 1.240 | 1.315 | **random_forest** |
| temperature | 2.061 | 1.011 | 0.995 | **lstm** |
| precipitation | 3.470 | 0.985 | 0.790 | **lstm** |
| humidity | 1.932 | 0.919 | 0.853 | **lstm** |
| uv_index | 2.878 | 0.964 | 1.064 | **random_forest** |
| wind | 0.858 | 0.778 | 0.800 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 68.037 | 43.180 | 0.584 |  |
| aqi | sarimax | 95.937 | 82.573 | 0.172 |  |
| aqi | random_forest | 84.379 | 69.898 | 0.359 | yes |
| aqi | lstm | 89.449 | 73.010 | 0.280 |  |
| temperature | baseline | 1.297 | 0.937 | 0.869 |  |
| temperature | sarimax | 2.673 | 2.264 | 0.443 |  |
| temperature | random_forest | 1.312 | 0.936 | 0.866 |  |
| temperature | lstm | 1.290 | 0.930 | 0.870 | yes |
| precipitation | baseline | 0.188 | 0.043 | -0.798 |  |
| precipitation | sarimax | 0.876 | 0.722 | -37.942 |  |
| precipitation | random_forest | 0.229 | 0.079 | -1.662 |  |
| precipitation | lstm | 0.152 | 0.056 | -0.167 | yes |
| rain | baseline | 0.293 | 0.086 | -0.722 |  |
| rain | sarimax | 0.670 | 0.607 | -7.999 |  |
| rain | random_forest | 0.221 | 0.078 | 0.021 |  |
| rain | lstm | 0.227 | 0.061 | -0.032 | yes |
| humidity | baseline | 9.894 | 6.089 | 0.523 |  |
| humidity | sarimax | 19.112 | 16.517 | -0.779 |  |
| humidity | random_forest | 9.095 | 5.578 | 0.597 |  |
| humidity | lstm | 8.444 | 5.338 | 0.653 | yes |
| uv_index | baseline | 0.307 | 0.105 | 0.869 |  |
| uv_index | sarimax | 0.883 | 0.703 | -0.085 |  |
| uv_index | random_forest | 0.296 | 0.103 | 0.878 | yes |
| uv_index | lstm | 0.327 | 0.140 | 0.852 |  |
| wind_speed | baseline | 0.735 | 0.560 | -0.479 |  |
| wind_speed | sarimax | 0.699 | 0.566 | -0.339 |  |
| wind_speed | random_forest | 0.565 | 0.448 | 0.127 | yes |
| wind_speed | lstm | 0.610 | 0.475 | -0.021 |  |
| wind_dir_sin | baseline | 0.934 | 0.736 | -0.689 |  |
| wind_dir_sin | sarimax | 0.751 | 0.667 | -0.091 |  |
| wind_dir_sin | random_forest | 0.723 | 0.604 | -0.012 | yes |
| wind_dir_sin | lstm | 0.737 | 0.617 | -0.050 |  |
| wind_dir_cos | baseline | 0.686 | 0.508 | -0.402 |  |
| wind_dir_cos | sarimax | 0.561 | 0.467 | 0.061 |  |
| wind_dir_cos | random_forest | 0.544 | 0.444 | 0.118 | yes |
| wind_dir_cos | lstm | 0.537 | 0.442 | 0.142 |  |

Wind direction circular MAE (degrees):

- baseline: 66.1°
- sarimax: 62.8°
- random_forest: 58.8°
- lstm: 60.0°

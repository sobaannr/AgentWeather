# Model metrics - Lahore

Training run `train-20261219T020841-f854e7` at 2026-12-19 02:08:41.257972 UTC (drift: data:aqi, data:pm25, data:temperature, data:humidity, data:pressure, model:temperature).
Train rows: 17089, validation rows: 721 (from 2026-11-18 01:00:00).
Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **0.880**
Production model score on the same validation window: 0.847
Promoted to registry: **False**

## Model per metric

Three candidate families are trained for every metric; the one with the lowest mean RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).

| metric | sarimax (statistical) | random_forest (classical ML) | lstm (deep learning) | selected |
|---|---|---|---|---|
| aqi | 1.288 | 1.191 | 1.323 | **random_forest** |
| temperature | 4.441 | 1.004 | 0.959 | **lstm** |
| precipitation | 25623509876340161731014308913642722750806611363575415779098624.000 | 1.028 | 0.814 | **lstm** |
| humidity | 2.706 | 0.903 | 0.864 | **lstm** |
| uv_index | 2.905 | 0.944 | 1.093 | **random_forest** |
| wind | 0.963 | 0.777 | 0.814 | **random_forest** |

## Every model on every target (validation set)

| target | model | RMSE | MAE | R² | selected |
|---|---|---|---|---|---|
| aqi | baseline | 67.001 | 42.475 | 0.575 |  |
| aqi | sarimax | 86.319 | 66.348 | 0.295 |  |
| aqi | random_forest | 79.810 | 64.494 | 0.398 | yes |
| aqi | lstm | 88.625 | 66.750 | 0.257 |  |
| temperature | baseline | 1.185 | 0.845 | 0.912 |  |
| temperature | sarimax | 5.262 | 4.745 | -0.738 |  |
| temperature | random_forest | 1.190 | 0.839 | 0.911 |  |
| temperature | lstm | 1.137 | 0.817 | 0.919 | yes |
| precipitation | baseline | 0.176 | 0.039 | -0.761 |  |
| precipitation | sarimax | 9016709483763931989947279172399466518521733743124122691436544.000 | 4085072142862846121012494682129270112969012722501026790244352.000 | -4625151742398565385155490892597272756386383730514872191874458764366149313748202845313861166102449369066670039503610413318144.000 |  |
| precipitation | random_forest | 0.228 | 0.075 | -1.948 |  |
| precipitation | lstm | 0.150 | 0.054 | -0.286 | yes |
| rain | baseline | 0.279 | 0.078 | -0.682 |  |
| rain | sarimax | 0.554 | 0.546 | -5.648 |  |
| rain | random_forest | 0.213 | 0.070 | 0.022 |  |
| rain | lstm | 0.216 | 0.060 | -0.008 | yes |
| humidity | baseline | 8.112 | 5.442 | 0.704 |  |
| humidity | sarimax | 21.953 | 18.617 | -1.168 |  |
| humidity | random_forest | 7.324 | 4.944 | 0.759 |  |
| humidity | lstm | 7.006 | 4.908 | 0.779 | yes |
| uv_index | baseline | 0.303 | 0.101 | 0.896 |  |
| uv_index | sarimax | 0.881 | 0.734 | 0.125 |  |
| uv_index | random_forest | 0.286 | 0.095 | 0.908 | yes |
| uv_index | lstm | 0.331 | 0.137 | 0.876 |  |
| wind_speed | baseline | 0.719 | 0.551 | -0.505 |  |
| wind_speed | sarimax | 0.774 | 0.620 | -0.743 |  |
| wind_speed | random_forest | 0.543 | 0.437 | 0.142 | yes |
| wind_speed | lstm | 0.573 | 0.449 | 0.045 |  |
| wind_dir_sin | baseline | 0.914 | 0.697 | -0.527 |  |
| wind_dir_sin | sarimax | 0.813 | 0.653 | -0.209 |  |
| wind_dir_sin | random_forest | 0.708 | 0.589 | 0.083 | yes |
| wind_dir_sin | lstm | 0.762 | 0.608 | -0.062 |  |
| wind_dir_cos | baseline | 0.638 | 0.474 | -0.361 |  |
| wind_dir_cos | sarimax | 0.590 | 0.436 | -0.163 |  |
| wind_dir_cos | random_forest | 0.511 | 0.418 | 0.128 | yes |
| wind_dir_cos | lstm | 0.517 | 0.409 | 0.105 |  |

Wind direction circular MAE (degrees):

- baseline: 62.0°
- sarimax: 59.0°
- random_forest: 55.2°
- lstm: 57.5°

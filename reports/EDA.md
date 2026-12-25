# Exploratory data analysis - Lahore

18,028 hourly observations from 2024-12-04 00:00:00 to 2026-12-25 03:00:00 UTC.

## Summary statistics

```
                 count    mean     std  min     25%     50%     75%     max
aqi            18028.0  187.39  120.94  0.0  106.10  154.70  199.52  500.00
temperature    18028.0   24.16    8.50  3.3   17.40   25.60   30.50   46.50
precipitation  18028.0    0.09    0.68  0.0    0.00    0.00    0.00   17.10
humidity       18028.0   63.75   22.90  5.0   47.00   67.00   83.00  100.00
uv_index       18028.0    1.24    2.04  0.0    0.00    0.00    1.80   10.60
wind_speed     18028.0    1.56    0.94  0.0    0.91    1.41    2.05    7.95
wind_dir       18028.0  173.95  109.15  0.0   82.00  142.00  288.00  359.00
```

## Imputation and sources

- Rows with at least one imputed value: 0.0%
- AQI source share: {'openweather': 0.935, 'openmeteo': 0.065}
- Weather source share: {'openmeteo': 0.998, 'openweather': 0.002}

## AQI (US)

![aqi](eda/aqi.png)

- mean 187.39, median 154.70, std 120.94, min 0.00, max 500.00
- skewness 1.59; autocorrelation lag-1h 0.98, lag-24h 0.84 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 11:00

## Temperature (°C)

![temperature](eda/temperature.png)

- mean 24.16, median 25.60, std 8.50, min 3.30, max 46.50
- skewness -0.21; autocorrelation lag-1h 0.99, lag-24h 0.97 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Precipitation (mm/h)

![precipitation](eda/precipitation.png)

- mean 0.09, median 0.00, std 0.68, min 0.00, max 17.10
- skewness 13.33; autocorrelation lag-1h 0.47, lag-24h 0.09 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 5:00

## Relative humidity (%)

![humidity](eda/humidity.png)

- mean 63.75, median 67.00, std 22.90, min 5.00, max 100.00
- skewness -0.45; autocorrelation lag-1h 0.97, lag-24h 0.90 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 6:00

## UV index

![uv_index](eda/uv_index.png)

- mean 1.24, median 0.00, std 2.04, min 0.00, max 10.60
- skewness 1.78; autocorrelation lag-1h 0.93, lag-24h 0.96 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 12:00

## Wind speed (m/s)

![wind_speed](eda/wind_speed.png)

- mean 1.56, median 1.41, std 0.94, min 0.00, max 7.95
- skewness 1.16; autocorrelation lag-1h 0.80, lag-24h 0.36 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 15:00

## Wind direction (°)

![wind_dir](eda/wind_dir.png)

- mean 173.95, median 142.00, std 109.15, min 0.00, max 359.00
- skewness 0.18; autocorrelation lag-1h 0.71, lag-24h 0.27 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Correlations

![correlation](eda/correlation.png)

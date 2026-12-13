# Exploratory data analysis - Lahore

17,738 hourly observations from 2024-12-04 00:00:00 to 2026-12-13 01:00:00 UTC.

## Summary statistics

```
                 count    mean     std  min     25%     50%     75%     max
aqi            17738.0  186.98  121.50  0.0  105.52  154.10  198.80  500.00
temperature    17738.0   24.33    8.45  3.3   17.73   25.80   30.60   46.50
precipitation  17738.0    0.09    0.68  0.0    0.00    0.00    0.00   17.10
humidity       17738.0   63.52   22.96  5.0   46.00   67.00   83.00  100.00
uv_index       17738.0    1.25    2.05  0.0    0.00    0.00    1.85   10.60
wind_speed     17738.0    1.57    0.94  0.0    0.91    1.42    2.06    7.95
wind_dir       17738.0  173.71  108.89  0.0   83.00  141.00  287.00  359.00
```

## Imputation and sources

- Rows with at least one imputed value: 0.0%
- AQI source share: {'openweather': 0.944, 'openmeteo': 0.056}
- Weather source share: {'openmeteo': 1.0, 'openweather': 0.0}

## AQI (US)

![aqi](eda/aqi.png)

- mean 186.98, median 154.10, std 121.50, min 0.00, max 500.00
- skewness 1.59; autocorrelation lag-1h 0.98, lag-24h 0.84 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 11:00

## Temperature (°C)

![temperature](eda/temperature.png)

- mean 24.33, median 25.80, std 8.45, min 3.30, max 46.50
- skewness -0.24; autocorrelation lag-1h 0.99, lag-24h 0.97 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Precipitation (mm/h)

![precipitation](eda/precipitation.png)

- mean 0.09, median 0.00, std 0.68, min 0.00, max 17.10
- skewness 13.22; autocorrelation lag-1h 0.47, lag-24h 0.09 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 5:00

## Relative humidity (%)

![humidity](eda/humidity.png)

- mean 63.52, median 67.00, std 22.96, min 5.00, max 100.00
- skewness -0.44; autocorrelation lag-1h 0.97, lag-24h 0.90 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 6:00

## UV index

![uv_index](eda/uv_index.png)

- mean 1.25, median 0.00, std 2.05, min 0.00, max 10.60
- skewness 1.77; autocorrelation lag-1h 0.93, lag-24h 0.96 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 12:00

## Wind speed (m/s)

![wind_speed](eda/wind_speed.png)

- mean 1.57, median 1.42, std 0.94, min 0.00, max 7.95
- skewness 1.16; autocorrelation lag-1h 0.80, lag-24h 0.36 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 15:00

## Wind direction (°)

![wind_dir](eda/wind_dir.png)

- mean 173.71, median 141.00, std 108.89, min 0.00, max 359.00
- skewness 0.19; autocorrelation lag-1h 0.71, lag-24h 0.28 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Correlations

![correlation](eda/correlation.png)

# Exploratory data analysis - Lahore

17,854 hourly observations from 2024-12-04 00:00:00 to 2026-12-17 21:00:00 UTC.

## Summary statistics

```
                 count    mean     std  min     25%     50%     75%     max
aqi            17854.0  186.94  121.13  0.0  105.80  154.30  198.80  500.00
temperature    17854.0   24.25    8.48  3.3   17.60   25.70   30.50   46.50
precipitation  17854.0    0.09    0.68  0.0    0.00    0.00    0.00   17.10
humidity       17854.0   63.61   22.93  5.0   47.00   67.00   83.00  100.00
uv_index       17854.0    1.24    2.05  0.0    0.00    0.00    1.85   10.60
wind_speed     17854.0    1.56    0.94  0.0    0.91    1.42    2.05    7.95
wind_dir       17854.0  174.00  108.99  0.0   83.00  142.00  287.00  359.00
```

## Imputation and sources

- Rows with at least one imputed value: 0.0%
- AQI source share: {'openweather': 0.939, 'openmeteo': 0.061}
- Weather source share: {'openmeteo': 0.999, 'openweather': 0.001}

## AQI (US)

![aqi](eda/aqi.png)

- mean 186.94, median 154.30, std 121.13, min 0.00, max 500.00
- skewness 1.60; autocorrelation lag-1h 0.98, lag-24h 0.84 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 11:00

## Temperature (°C)

![temperature](eda/temperature.png)

- mean 24.25, median 25.70, std 8.48, min 3.30, max 46.50
- skewness -0.23; autocorrelation lag-1h 0.99, lag-24h 0.97 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Precipitation (mm/h)

![precipitation](eda/precipitation.png)

- mean 0.09, median 0.00, std 0.68, min 0.00, max 17.10
- skewness 13.26; autocorrelation lag-1h 0.47, lag-24h 0.09 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 5:00

## Relative humidity (%)

![humidity](eda/humidity.png)

- mean 63.61, median 67.00, std 22.93, min 5.00, max 100.00
- skewness -0.44; autocorrelation lag-1h 0.97, lag-24h 0.90 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 6:00

## UV index

![uv_index](eda/uv_index.png)

- mean 1.24, median 0.00, std 2.05, min 0.00, max 10.60
- skewness 1.77; autocorrelation lag-1h 0.93, lag-24h 0.96 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 12:00

## Wind speed (m/s)

![wind_speed](eda/wind_speed.png)

- mean 1.56, median 1.42, std 0.94, min 0.00, max 7.95
- skewness 1.16; autocorrelation lag-1h 0.80, lag-24h 0.36 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 15:00

## Wind direction (°)

![wind_dir](eda/wind_dir.png)

- mean 174.00, median 142.00, std 108.99, min 0.00, max 359.00
- skewness 0.18; autocorrelation lag-1h 0.71, lag-24h 0.28 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Correlations

![correlation](eda/correlation.png)

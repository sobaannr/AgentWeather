# Exploratory data analysis - Lahore

17,723 hourly observations from 2024-12-04 00:00:00 to 2026-12-12 10:00:00 UTC.

## Summary statistics

```
                 count    mean     std  min     25%     50%     75%     max
aqi            17723.0  186.99  121.55  0.0  105.50  154.10  198.90  500.00
temperature    17723.0   24.34    8.44  3.3   17.80   25.80   30.60   46.50
precipitation  17723.0    0.09    0.68  0.0    0.00    0.00    0.00   17.10
humidity       17723.0   63.50   22.96  5.0   46.00   67.00   83.00  100.00
uv_index       17723.0    1.25    2.05  0.0    0.00    0.00    1.85   10.60
wind_speed     17723.0    1.57    0.94  0.0    0.91    1.42    2.06    7.95
wind_dir       17723.0  173.61  108.88  0.0   83.00  141.00  287.00  359.00
```

## Imputation and sources

- Rows with at least one imputed value: 0.0%
- AQI source share: {'openweather': 0.945, 'openmeteo': 0.055}
- Weather source share: {'openmeteo': 1.0, 'openweather': 0.0}

## AQI (US)

![aqi](eda/aqi.png)

- mean 186.99, median 154.10, std 121.55, min 0.00, max 500.00
- skewness 1.59; autocorrelation lag-1h 0.98, lag-24h 0.84 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 11:00

## Temperature (°C)

![temperature](eda/temperature.png)

- mean 24.34, median 25.80, std 8.44, min 3.30, max 46.50
- skewness -0.24; autocorrelation lag-1h 0.99, lag-24h 0.97 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Precipitation (mm/h)

![precipitation](eda/precipitation.png)

- mean 0.09, median 0.00, std 0.68, min 0.00, max 17.10
- skewness 13.22; autocorrelation lag-1h 0.47, lag-24h 0.09 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 5:00

## Relative humidity (%)

![humidity](eda/humidity.png)

- mean 63.50, median 67.00, std 22.96, min 5.00, max 100.00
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

- mean 173.61, median 141.00, std 108.88, min 0.00, max 359.00
- skewness 0.19; autocorrelation lag-1h 0.71, lag-24h 0.28 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Correlations

![correlation](eda/correlation.png)

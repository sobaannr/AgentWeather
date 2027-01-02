# Exploratory data analysis - Lahore

18,219 hourly observations from 2024-12-04 00:00:00 to 2027-01-02 02:00:00 UTC.

## Summary statistics

```
                 count    mean     std  min     25%     50%     75%     max
aqi            18219.0  188.29  121.08  0.0  106.40  155.00  203.30  500.00
temperature    18219.0   24.03    8.55  3.3   17.20   25.50   30.40   46.50
precipitation  18219.0    0.09    0.68  0.0    0.00    0.00    0.00   17.10
humidity       18219.0   63.90   22.86  5.0   47.00   68.00   83.00  100.00
uv_index       18219.0    1.23    2.03  0.0    0.00    0.00    1.80   10.60
wind_speed     18219.0    1.56    0.94  0.0    0.91    1.41    2.04    7.95
wind_dir       18219.0  174.68  109.17  0.0   83.00  143.00  288.00  359.00
```

## Imputation and sources

- Rows with at least one imputed value: 0.0%
- AQI source share: {'openweather': 0.936, 'openmeteo': 0.064}
- Weather source share: {'openmeteo': 1.0}

## AQI (US)

![aqi](eda/aqi.png)

- mean 188.29, median 155.00, std 121.08, min 0.00, max 500.00
- skewness 1.57; autocorrelation lag-1h 0.98, lag-24h 0.84 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 11:00

## Temperature (°C)

![temperature](eda/temperature.png)

- mean 24.03, median 25.50, std 8.55, min 3.30, max 46.50
- skewness -0.20; autocorrelation lag-1h 0.99, lag-24h 0.97 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Precipitation (mm/h)

![precipitation](eda/precipitation.png)

- mean 0.09, median 0.00, std 0.68, min 0.00, max 17.10
- skewness 13.30; autocorrelation lag-1h 0.47, lag-24h 0.09 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 5:00

## Relative humidity (%)

![humidity](eda/humidity.png)

- mean 63.90, median 68.00, std 22.86, min 5.00, max 100.00
- skewness -0.46; autocorrelation lag-1h 0.97, lag-24h 0.90 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 6:00

## UV index

![uv_index](eda/uv_index.png)

- mean 1.23, median 0.00, std 2.03, min 0.00, max 10.60
- skewness 1.80; autocorrelation lag-1h 0.93, lag-24h 0.96 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 12:00

## Wind speed (m/s)

![wind_speed](eda/wind_speed.png)

- mean 1.56, median 1.41, std 0.94, min 0.00, max 7.95
- skewness 1.17; autocorrelation lag-1h 0.80, lag-24h 0.36 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 15:00

## Wind direction (°)

![wind_dir](eda/wind_dir.png)

- mean 174.68, median 143.00, std 109.17, min 0.00, max 359.00
- skewness 0.17; autocorrelation lag-1h 0.72, lag-24h 0.28 (lag-24h autocorrelation is what the persistence baseline exploits)
- peak hour (local): 14:00

## Correlations

![correlation](eda/correlation.png)

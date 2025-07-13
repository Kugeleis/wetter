# Weather Data Provider Documentation

This project provides a unified interface for accessing weather data from multiple APIs through the `WeatherDataProvider` abstraction.

## Available Providers

### 1. Open-Meteo (OpenMeteoWeatherDataProvider)
- **API Key Required**: No
- **Features**: Historical and forecast data, high-resolution, free
- **Data Coverage**: Global
- **URL**: https://open-meteo.com/

```python
from utilities.weather_utils import OpenMeteoWeatherDataProvider

provider = OpenMeteoWeatherDataProvider()
```

### 2. Meteostat (MeteostatProvider)
- **API Key Required**: No
- **Package Required**: `pip install meteostat`
- **Features**: Historical weather data from weather stations
- **Data Coverage**: Global (weather station data)
- **URL**: https://meteostat.net/

```python
from utilities.weather_providers import MeteostatProvider

provider = MeteostatProvider()
```

### 3. OpenWeatherMap (OpenWeatherMapProvider)
- **API Key Required**: Yes (free tier available)
- **Features**: Current, forecast, and historical data
- **Data Coverage**: Global
- **URL**: https://openweathermap.org/api

```python
from utilities.weather_providers import OpenWeatherMapProvider

provider = OpenWeatherMapProvider(api_key="your_api_key")
```

### 4. Tomorrow.io (TomorrowIOProvider)
- **API Key Required**: Yes
- **Features**: High-accuracy weather data, forecasts
- **Data Coverage**: Global
- **URL**: https://tomorrow.io

```python
from utilities.weather_providers import TomorrowIOProvider

provider = TomorrowIOProvider(api_key="your_api_key")
```

### 5. WeatherAPI.com (WeatherAPIProvider)
- **API Key Required**: Yes (free tier available)
- **Features**: Current, forecast, and historical data
- **Data Coverage**: Global
- **URL**: https://weatherapi.com

```python
from utilities.weather_providers import WeatherAPIProvider

provider = WeatherAPIProvider(api_key="your_api_key")
```

### 6. Python-Weather (PythonWeatherProvider)
- **API Key Required**: No
- **Package Required**: `pip install python-weather`
- **Features**: Forecast data (primarily)
- **Data Coverage**: Global
- **Note**: Uses multiple weather sources internally

```python
from utilities.weather_providers import PythonWeatherProvider

provider = PythonWeatherProvider()
```

## Usage Examples

### Basic Usage

```python
from utilities.weather_utils import plot_weather_data

# Initialize provider
provider = OpenMeteoWeatherDataProvider()

# Define parameters
latitude = 52.5244  # Berlin
longitude = 13.4105
start_date = "2024-07-01"
end_date = "2024-07-03"
hourly_params = ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"]

# Fetch and process data
raw_data = provider.fetch_weather_data(
    latitude, longitude, start_date, end_date, hourly_params
)
df = provider.process_weather_data(raw_data, hourly_params)

# Plot the data
plot_weather_data(df, 'temperature_2m', 'Temperature Over Time', 'Temperature (°C)')
```

### Comparing Multiple Providers

```python
from utilities.weather_utils import OpenMeteoWeatherDataProvider
from utilities.weather_providers import MeteostatProvider

providers = [
    ("Open-Meteo", OpenMeteoWeatherDataProvider()),
    ("Meteostat", MeteostatProvider())
]

results = {}
for name, provider in providers:
    try:
        raw_data = provider.fetch_weather_data(
            latitude, longitude, start_date, end_date, hourly_params
        )
        df = provider.process_weather_data(raw_data, hourly_params)
        results[name] = df
        print(f"{name}: {len(df)} records")
    except Exception as e:
        print(f"{name}: Error - {e}")
```

### Using the Provider Factory

```python
from example_usage import create_provider_factory

# Create providers dynamically
open_meteo = create_provider_factory('open-meteo')
meteostat = create_provider_factory('meteostat')
owm = create_provider_factory('openweathermap', api_key='your_key')
```

## Standard Data Format

All providers return data in a standardized pandas DataFrame format with these columns:

- `time`: Datetime index
- `temperature_2m`: Temperature at 2m height (°C)
- `relative_humidity_2m`: Relative humidity at 2m height (%)
- `wind_speed_10m`: Wind speed at 10m height (m/s)
- `precipitation`: Precipitation amount (mm)

## Error Handling

All providers implement consistent error handling:

```python
try:
    raw_data = provider.fetch_weather_data(lat, lon, start, end, params)
    df = provider.process_weather_data(raw_data, params)
except requests.exceptions.RequestException as e:
    print(f"Network error: {e}")
except ValueError as e:
    print(f"API error: {e}")
except KeyError as e:
    print(f"Data format error: {e}")
except ImportError as e:
    print(f"Missing package: {e}")
```

## Installation

### Core Dependencies
```bash
pip install requests pandas matplotlib
```

### Optional Dependencies
```bash
# For Meteostat
pip install meteostat

# For python-weather
pip install python-weather
```

### Using requirements.txt
```bash
pip install -r requirements.txt
```

## API Key Setup

### OpenWeatherMap
1. Register at https://openweathermap.org/api
2. Get your free API key
3. Use in code: `OpenWeatherMapProvider(api_key="your_key")`

### Tomorrow.io
1. Register at https://tomorrow.io
2. Get your API key from the dashboard
3. Use in code: `TomorrowIOProvider(api_key="your_key")`

### WeatherAPI.com
1. Register at https://weatherapi.com
2. Get your free API key
3. Use in code: `WeatherAPIProvider(api_key="your_key")`

## Rate Limits and Best Practices

- **Open-Meteo**: No rate limits (free service)
- **Meteostat**: No rate limits (uses local data)
- **OpenWeatherMap**: 60 calls/minute (free tier)
- **Tomorrow.io**: Varies by plan
- **WeatherAPI.com**: 1 million calls/month (free tier)
- **python-weather**: Depends on underlying sources

### Best Practices
1. Cache data when possible
2. Use appropriate date ranges for your needs
3. Handle errors gracefully
4. Respect API rate limits
5. Use the most appropriate provider for your use case

## Extending the System

To add a new weather provider:

1. Create a new class inheriting from `WeatherDataProvider`
2. Implement `fetch_weather_data()` and `process_weather_data()` methods
3. Ensure the output DataFrame follows the standard format
4. Add proper error handling
5. Document any special requirements (API keys, packages, etc.)

Example:

```python
class MyWeatherProvider(WeatherDataProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def fetch_weather_data(self, latitude, longitude, start_date, end_date, hourly_params):
        # Implement API call
        pass
    
    def process_weather_data(self, raw_data, hourly_params):
        # Convert to standard DataFrame format
        pass
```

## Troubleshooting

### Common Issues

1. **ImportError for meteostat/python-weather**
   - Install the required package: `pip install meteostat` or `pip install python-weather`

2. **API Key Errors**
   - Verify your API key is correct
   - Check if you've exceeded rate limits
   - Ensure the API key has the required permissions

3. **Date Range Issues**
   - Some APIs have limitations on historical data access
   - Check the API documentation for supported date ranges

4. **Missing Data**
   - Not all providers support all parameters
   - Some locations may have limited data coverage

5. **Network Errors**
   - Check your internet connection
   - Verify API endpoints are accessible
   - Consider implementing retry logic for production use

## Performance Considerations

- **Open-Meteo**: Fast, reliable, no API key needed
- **Meteostat**: Fast for historical data, works offline after initial setup
- **API-based providers**: Dependent on network speed and API response times

For production use, consider:
- Implementing data caching
- Using async requests for multiple locations
- Implementing retry logic with exponential backoff
- Monitoring API usage and costs

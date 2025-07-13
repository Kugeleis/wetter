# Weather Data Provider System

A unified Python interface for accessing weather data from multiple APIs with a common abstraction layer.

## Features

- **Multiple Weather APIs**: Support for 6+ different weather data providers
- **Unified Interface**: All providers implement the same abstract interface
- **Standardized Output**: Consistent pandas DataFrame format across all providers
- **Flexible Usage**: Easy to switch between providers or compare data
- **Backward Compatibility**: Existing code continues to work with new abstraction

## Supported Weather Providers

| Provider | API Key Required | Package Required | Data Type | Coverage |
|----------|------------------|------------------|-----------|----------|
| [Open-Meteo](https://open-meteo.com/) | ❌ No | ❌ No | Historical + Forecast | Global |
| [Meteostat](https://meteostat.net/) | ❌ No | ✅ `meteostat` | Historical | Global (stations) |
| [OpenWeatherMap](https://openweathermap.org/) | ✅ Yes (free tier) | ❌ No | All types | Global |
| [Tomorrow.io](https://tomorrow.io/) | ✅ Yes | ❌ No | All types | Global |
| [WeatherAPI.com](https://weatherapi.com/) | ✅ Yes (free tier) | ❌ No | All types | Global |
| [python-weather](https://github.com/ShantanuKH/python-weather) | ❌ No | ✅ `python-weather` | Forecast | Global |

## Quick Start

### Basic Usage (No API Key Required)

```python
from utilities.weather_utils import OpenMeteoWeatherDataProvider, plot_weather_data

# Initialize provider
provider = OpenMeteoWeatherDataProvider()

# Fetch weather data
raw_data = provider.fetch_weather_data(
    latitude=52.5244,    # Berlin
    longitude=13.4105,
    start_date="2024-07-01",
    end_date="2024-07-03",
    hourly_params=["temperature_2m", "relative_humidity_2m", "wind_speed_10m"]
)

# Process data
df = provider.process_weather_data(raw_data, ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"])

# Visualize data
plot_weather_data(df, 'temperature_2m', 'Temperature Over Time', 'Temperature (°C)')
```

### Using API-based Providers

```python
from utilities.weather_providers import OpenWeatherMapProvider

# Initialize with API key
provider = OpenWeatherMapProvider(api_key="your_api_key")

# Same interface as other providers
raw_data = provider.fetch_weather_data(52.5244, 13.4105, "2024-07-01", "2024-07-03", ["temperature_2m"])
df = provider.process_weather_data(raw_data, ["temperature_2m"])
```

### Comparing Multiple Providers

```python
from example_usage import compare_providers_demo

# Compare data from multiple sources
compare_providers_demo()
```

## Installation

### Core Dependencies
```bash
pip install requests pandas matplotlib
```

### Optional Dependencies
```bash
# For Meteostat provider
pip install meteostat

# For python-weather provider
pip install python-weather
```

### All Dependencies
```bash
pip install -r requirements.txt
```

## Project Structure

```
wetter/
├── utilities/
│   ├── __init__.py
│   ├── weather_utils.py         # Core abstraction + Open-Meteo implementation
│   ├── weather_providers.py     # Additional weather provider implementations
│   ├── notebook_utils.py        # Common notebook utilities and functions
│   └── weather.py              # Legacy file (optional)
├── notebooks/
│   ├── weather_providers_index.ipynb    # Main index and overview
│   ├── open_meteo_notebook.ipynb        # Open-Meteo specific examples
│   ├── meteostat_notebook.ipynb         # Meteostat specific examples
│   ├── openweathermap_notebook.ipynb    # OpenWeatherMap specific examples
│   └── provider_comparison_notebook.ipynb # Compare multiple providers
├── example_usage.py             # Python script examples
├── weather.ipynb               # Original notebook (legacy)
├── requirements.txt            # Python dependencies
├── WEATHER_PROVIDERS.md        # Detailed provider documentation
├── NATIVE_TYPES_MIGRATION.md  # Documentation of recent updates
└── README.md                  # This file
```

## Standard Data Format

All providers return data in a consistent pandas DataFrame with these columns:

- `time`: Datetime index
- `temperature_2m`: Temperature at 2m height (°C)
- `relative_humidity_2m`: Relative humidity (%)
- `wind_speed_10m`: Wind speed at 10m height (m/s) 
- `precipitation`: Precipitation amount (mm)

## Examples

### Provider Factory Pattern

```python
from example_usage import create_provider_factory

# Create providers dynamically
provider = create_provider_factory('open-meteo')
# or with API key
provider = create_provider_factory('openweathermap', api_key='your_key')
```

### Switching Providers Easily

```python
# Define common parameters
params = {
    'latitude': 52.5244,
    'longitude': 13.4105,
    'start_date': '2024-07-01',
    'end_date': '2024-07-03',
    'hourly_params': ['temperature_2m', 'relative_humidity_2m']
}

# Use different providers with same interface
providers = [
    OpenMeteoWeatherDataProvider(),
    MeteostatProvider(),  # if meteostat installed
    # OpenWeatherMapProvider(api_key="your_key"),  # if API key available
]

for provider in providers:
    try:
        raw_data = provider.fetch_weather_data(**params)
        df = provider.process_weather_data(raw_data, params['hourly_params'])
        print(f"{provider.__class__.__name__}: {len(df)} records")
    except Exception as e:
        print(f"{provider.__class__.__name__}: Error - {e}")
```

## Documentation

- **[WEATHER_PROVIDERS.md](WEATHER_PROVIDERS.md)**: Comprehensive documentation for all weather providers
- **[example_usage.py](example_usage.py)**: Complete examples and demos
- **[weather.ipynb](weather.ipynb)**: Interactive Jupyter notebook

## API Keys

To use API-based providers, you'll need to register and obtain API keys:

- **OpenWeatherMap**: https://openweathermap.org/api (free tier: 60 calls/minute)
- **Tomorrow.io**: https://tomorrow.io (free tier available)
- **WeatherAPI.com**: https://weatherapi.com (free tier: 1M calls/month)

## Contributing

To add a new weather provider:

1. Create a class inheriting from `WeatherDataProvider`
2. Implement the required abstract methods
3. Follow the standard data format
4. Add proper error handling
5. Update documentation

## License

This project is open source. Please check individual weather API terms of service for their usage requirements.

## Troubleshooting

- **Import errors**: Install required packages (`pip install meteostat` or `pip install python-weather`)
- **API errors**: Verify API keys and check rate limits
- **Missing data**: Some providers have geographic or temporal limitations

For more detailed troubleshooting, see [WEATHER_PROVIDERS.md](WEATHER_PROVIDERS.md).
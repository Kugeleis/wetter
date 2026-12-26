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
| ---------- | ------------------ | ------------------ | ----------- | ---------- |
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
    latitude=52.5244,  # Berlin
    longitude=13.4105,
    start_date="2024-07-01",
    end_date="2024-07-03",
    hourly_params=["temperature_2m", "relative_humidity_2m", "wind_speed_10m"],
)

# Process data
df = provider.process_weather_data(
    raw_data, ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"]
)

# Visualize data
plot_weather_data(df, "temperature_2m", "Temperature Over Time", "Temperature (°C)")
```

### Using API-based Providers

```python
from utilities.weather_providers import OpenWeatherMapProvider

# Initialize with API key
provider = OpenWeatherMapProvider(api_key="your_api_key")

# Same interface as other providers
raw_data = provider.fetch_weather_data(
    52.5244, 13.4105, "2024-07-01", "2024-07-03", ["temperature_2m"]
)
df = provider.process_weather_data(raw_data, ["temperature_2m"])
```

### Comparing Multiple Providers

```python
# Load configuration
from utilities.configuration import load_config, get_location_info, get_date_range

config = load_config()

# Compare data from multiple sources
# See provider_comparison.py for detailed examples
```

## Installation

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

### Install with uv

```bash
# Install uv if you haven't already
pip install uv

# Install dependencies
uv sync
```

### Core Dependencies

The project requires:

- `requests` - For API calls
- `pandas` - For data processing
- `matplotlib` - For visualization
- `pyyaml` - For configuration files
- `python-box` - For easy config access

### Optional Dependencies

```bash
# For Meteostat provider
uv add meteostat

# For python-weather provider
uv add python-weather
```

## Project Structure

```text
wetter/
├── utilities/
│   ├── __init__.py
│   ├── weather_utils.py         # Core abstraction + Open-Meteo implementation
│   ├── weather_providers.py     # Additional weather provider implementations
│   └── configuration.py        # Configuration loading and utilities
├── weather_providers_index.py    # Main index and overview (marimo)
├── open_meteo.py                 # Open-Meteo specific examples (marimo)
├── meteostat_notebook.py         # Meteostat specific examples (marimo)
├── openweathermap.py             # OpenWeatherMap specific examples (marimo)
├── provider_comparison.py        # Compare multiple providers (marimo)
├── provider_comparison_notebook.py # Minimal provider comparison (marimo)
├── weather_config.yaml          # Configuration file
├── CONFIG_DOCUMENTATION.md      # Configuration guide
├── pyproject.toml               # uv project configuration
├── uv.lock                      # uv lock file
└── README.md                    # This file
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
# Configuration-based provider creation
from utilities.configuration import load_config
from utilities.providers import OpenMeteoWeatherDataProvider, MeteostatProvider

config = load_config()
# Create providers as needed based on configuration
```

### Switching Providers Easily

```python
# Define common parameters
params = {
    "latitude": 52.5244,
    "longitude": 13.4105,
    "start_date": "2024-07-01",
    "end_date": "2024-07-03",
    "hourly_params": ["temperature_2m", "relative_humidity_2m"],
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
        df = provider.process_weather_data(raw_data, params["hourly_params"])
        print(f"{provider.__class__.__name__}: {len(df)} records")
    except Exception as e:
        print(f"{provider.__class__.__name__}: Error - {e}")
```

## Configuration System ⚙️

The project now uses a YAML-based configuration system for easy management:

- **`weather_config.yaml`**: Central configuration file with settings
- **python-box**: Easy dot-notation access to configuration values
- **Location management**: Set latitude, longitude, and location name
- **Parameter configuration**: Define weather parameters per provider
- **Visualization settings**: Colors, figure sizes, styling preferences
- **API key management**: Secure storage for required API keys

### Configuration-Based Usage

```python
from utilities.configuration import load_config, get_location_info, get_date_range

# Load configuration
config = load_config()

# Extract configured values
latitude, longitude, location_name = get_location_info(config)
start_date, end_date = get_date_range(config)

print(f"Fetching weather for {location_name}")
# Now use these values with any provider...
```

See `CONFIG_DOCUMENTATION.md` for detailed configuration instructions.

## Documentation

- **[CONFIG_DOCUMENTATION.md](CONFIG_DOCUMENTATION.md)**: Complete configuration guide
- **Interactive Examples**: Interactive examples for each provider

## API Keys

To use API-based providers, you'll need to register and obtain API keys:

- **OpenWeatherMap**: <https://openweathermap.org/api> (free tier: 60 calls/minute)
- **Tomorrow.io**: <https://tomorrow.io> (free tier available)
- **WeatherAPI.com**: <https://weatherapi.com> (free tier: 1M calls/month)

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

- **Import errors**: Install required packages (`uv add meteostat` or `uv add python-weather`)
- **API errors**: Verify API keys in `weather_config.yaml` and check rate limits
- **Missing data**: Some providers have geographic or temporal limitations

For detailed configuration help, see [CONFIG_DOCUMENTATION.md](CONFIG_DOCUMENTATION.md).

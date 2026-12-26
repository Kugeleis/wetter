# Configuration Management with YAML and python-box

This document explains how the weather data provider notebooks now use configuration files for easy management of settings, locations, and parameters.

## Overview

The notebooks now use a centralized configuration system based on:
- **YAML configuration file** (`weather_config.yaml`) for readable settings
- **python-box** library for easy dot-notation access to configuration values
- **Centralized utilities** in `notebook_utils.py` for configuration loading

## Configuration File Structure

### `weather_config.yaml`

```yaml
# Location settings
location:
  latitude: 52.52
  longitude: 13.41
  name: "Berlin, Germany"

# Date range for weather data
date_range:
  start_date: "2024-01-01"
  end_date: "2024-01-07"

# Weather parameters for each provider
weather_parameters:
  open_meteo:
    - temperature_2m
    - relative_humidity_2m
    - wind_speed_10m
    # ... more parameters

  meteostat:
    - temp
    - rhum
    - wspd
    # ... more parameters

# API keys (add your actual keys)
api_keys:
  openweathermap: "your_api_key_here"
  weatherapi: "your_api_key_here"
  tomorrow_io: "your_api_key_here"

# Visualization settings
visualization:
  figure_size:
    width: 12
    height: 6
  colors:
    temperature: "#FF6B6B"
    humidity: "#4ECDC4"
    wind_speed: "#45B7D1"
    precipitation: "#96CEB4"
    pressure: "#FECA57"

# Notebook behavior
notebook:
  display_warnings: false
  auto_plot: true
  max_data_points: 1000
```

## Usage in Notebooks

### Basic Configuration Loading

```python
from utilities.notebook_utils import (
    load_config,
    get_location_info,
    get_date_range,
    get_provider_parameters,
    setup_matplotlib_style,
)

# Load configuration
config = load_config()

# Extract values with helper functions
latitude, longitude, location_name = get_location_info(config)
start_date, end_date = get_date_range(config)
parameters = get_provider_parameters(config, "open_meteo")

# Set up matplotlib styling
setup_matplotlib_style(config)
```

### Direct Access with python-box

```python
# Access nested values with dot notation
print(f"Location: {config.location.name}")
print(f"Temperature color: {config.visualization.colors.temperature}")
print(f"Auto plot enabled: {config.notebook.auto_plot}")

# Access API keys
api_key = config.api_keys.openweathermap
```

### Provider-Specific Parameters

```python
# Get parameters for specific providers
open_meteo_params = get_provider_parameters(config, "open_meteo")
meteostat_params = get_provider_parameters(config, "meteostat")

# Use in provider calls
provider = OpenMeteoWeatherDataProvider()
raw_data = provider.fetch_weather_data(
    latitude=latitude,
    longitude=longitude,
    start_date=start_date,
    end_date=end_date,
    hourly_params=open_meteo_params,
)
```

## Configuration Helper Functions

### `load_config(config_path=None)`
Loads the YAML configuration file and returns a Box object for easy access.

### `get_location_info(config)`
Returns tuple of `(latitude, longitude, location_name)`.

### `get_date_range(config)`
Returns tuple of `(start_date, end_date)`.

### `get_provider_parameters(config, provider_name)`
Returns list of weather parameters for the specified provider.

### `setup_matplotlib_style(config)`
Configures matplotlib with settings from the configuration file.

## Benefits

### 1. **Centralized Management**
- All settings in one place
- Easy to modify without changing code
- Environment-specific configurations

### 2. **Consistent Styling**
- Unified color schemes across notebooks
- Consistent figure sizes
- Standardized plot formatting

### 3. **Simplified Notebook Code**
- Less hardcoded values
- Cleaner, more readable notebooks
- Focus on analysis rather than configuration

### 4. **Easy Customization**
- Change location by editing YAML
- Modify date ranges without code changes
- Adjust visualization settings globally

### 5. **API Key Management**
- Secure storage of API keys
- Easy switching between different keys
- Clear indication of configured vs. unconfigured keys

## Examples

### Change Location
```yaml
location:
  latitude: 40.7128
  longitude: -74.0060
  name: "New York City, USA"
```

### Adjust Date Range
```yaml
date_range:
  start_date: "2024-06-01"
  end_date: "2024-06-30"
```

### Customize Colors
```yaml
visualization:
  colors:
    temperature: "#FF0000"  # Red for temperature
    humidity: "#0000FF"     # Blue for humidity
    wind_speed: "#00FF00"   # Green for wind
```

### Add API Keys
```yaml
api_keys:
  openweathermap: "actual_api_key_here"
  weatherapi: "another_real_api_key"
```

## Migration Guide

### Before (Hardcoded Values)
```python
latitude = 52.52
longitude = 13.41
start_date = "2024-01-01"
end_date = "2024-01-07"
params = ["temperature_2m", "relative_humidity_2m"]
```

### After (Configuration-Driven)
```python
config = load_config()
latitude, longitude, location_name = get_location_info(config)
start_date, end_date = get_date_range(config)
params = get_provider_parameters(config, "open_meteo")
```

## Dependencies

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

Install dependencies:
```bash
uv sync
```

Core packages:
```
pyyaml>=6.0.0
python-box>=7.0.0
```

## Best Practices

1. **Keep API keys secure** - Don't commit real API keys to version control
2. **Use environment-specific configs** - Create separate config files for development/production
3. **Validate configuration** - Check for required values before using
4. **Document parameters** - Add comments to explain parameter choices
5. **Use consistent naming** - Follow the established naming conventions

## Troubleshooting

### Configuration Not Found
```python
# Specify explicit path if needed
config = load_config("/path/to/your/config.yaml")
```

### Missing Parameters
```python
# Check available parameters
print(f"Available providers: {list(config.weather_parameters.keys())}")
```

### API Key Issues
```python
# Check API key status
for api_name, key in config.api_keys.items():
    status = "Configured" if key and not key.startswith("your_") else "Not configured"
    print(f"{api_name}: {status}")
```

This configuration system makes the weather data provider notebooks more maintainable, customizable, and user-friendly while reducing code duplication across multiple notebooks.

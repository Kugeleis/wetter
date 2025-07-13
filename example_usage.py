"""
Example usage of the weather data provider abstraction.

This file demonstrates how to use different weather data providers
interchangeably thanks to the abstraction layer.
"""

from utilities.weather_utils import OpenMeteoWeatherDataProvider, plot_weather_data
from utilities.weather_providers import (
    OpenWeatherMapProvider, MeteostatProvider, TomorrowIOProvider,
    PythonWeatherProvider, WeatherAPIProvider
)


def example_open_meteo():
    """Example using Open-Meteo (no API key required)."""
    print("=== Open-Meteo Weather Provider ===")
    
    # Example coordinates (Berlin, Germany)
    latitude = 52.5244
    longitude = 13.4105
    start_date = "2024-07-01"
    end_date = "2024-07-03"
    hourly_params = ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"]
    
    provider = OpenMeteoWeatherDataProvider()
    
    try:
        raw_data = provider.fetch_weather_data(
            latitude, longitude, start_date, end_date, hourly_params
        )
        df = provider.process_weather_data(raw_data, hourly_params)
        
        print(f"✓ Fetched {len(df)} hourly records")
        print(f"  Columns: {df.columns.tolist()}")
        print(f"  Date range: {df['time'].min()} to {df['time'].max()}")
        
        # Plot the data
        plot_weather_data(df, 'temperature_2m', 'Temperature Over Time (Open-Meteo)', 'Temperature (°C)')
        
    except Exception as e:
        print(f"✗ Error: {e}")


def example_meteostat():
    """Example using Meteostat (no API key required, but needs meteostat package)."""
    print("\n=== Meteostat Weather Provider ===")
    
    latitude = 52.5244
    longitude = 13.4105
    start_date = "2024-07-01"
    end_date = "2024-07-03"
    hourly_params = ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"]
    
    try:
        provider = MeteostatProvider()
        raw_data = provider.fetch_weather_data(
            latitude, longitude, start_date, end_date, hourly_params
        )
        df = provider.process_weather_data(raw_data, hourly_params)
        
        print(f"✓ Fetched {len(df)} hourly records")
        print(f"  Columns: {df.columns.tolist()}")
        
    except ImportError as e:
        print(f"✗ Package not installed: {e}")
        print("  Install with: pip install meteostat")
    except Exception as e:
        print(f"✗ Error: {e}")


def example_with_api_key(api_provider_class, provider_name: str, api_key: str):
    """Generic example for providers that require API keys."""
    print(f"\n=== {provider_name} Weather Provider ===")
    
    latitude = 52.5244
    longitude = 13.4105
    start_date = "2024-07-01"
    end_date = "2024-07-03"
    hourly_params = ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"]
    
    if not api_key or api_key == "your_api_key_here":
        print(f"✗ API key required for {provider_name}")
        print(f"  Please provide a valid API key")
        return
    
    try:
        provider = api_provider_class(api_key)
        raw_data = provider.fetch_weather_data(
            latitude, longitude, start_date, end_date, hourly_params
        )
        df = provider.process_weather_data(raw_data, hourly_params)
        
        print(f"✓ Fetched {len(df)} hourly records")
        print(f"  Columns: {df.columns.tolist()}")
        
        if len(df) > 0:
            plot_weather_data(df, 'temperature_2m', f'Temperature Over Time ({provider_name})', 'Temperature (°C)')
        
    except ImportError as e:
        print(f"✗ Package not installed: {e}")
    except Exception as e:
        print(f"✗ Error: {e}")


def compare_providers_demo():
    """Demonstrate comparing data from multiple providers."""
    print("\n=== Provider Comparison Demo ===")
    
    latitude = 52.5244
    longitude = 13.4105
    start_date = "2024-07-01"
    end_date = "2024-07-02"
    hourly_params = ["temperature_2m", "relative_humidity_2m"]
    
    # Initialize providers (only those that don't require API keys)
    providers = []
    
    # Open-Meteo (always works)
    try:
        providers.append(("Open-Meteo", OpenMeteoWeatherDataProvider()))
    except Exception as e:
        print(f"Failed to initialize Open-Meteo: {e}")
    
    # Meteostat (if package is installed)
    try:
        providers.append(("Meteostat", MeteostatProvider()))
    except ImportError:
        print("Meteostat not available (package not installed)")
    except Exception as e:
        print(f"Failed to initialize Meteostat: {e}")
    
    # Compare data from available providers
    results = {}
    for name, provider in providers:
        try:
            print(f"Fetching data from {name}...")
            raw_data = provider.fetch_weather_data(
                latitude, longitude, start_date, end_date, hourly_params
            )
            df = provider.process_weather_data(raw_data, hourly_params)
            results[name] = df
            print(f"  ✓ {len(df)} records")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    # Simple comparison
    if len(results) > 1:
        print("\n--- Temperature Comparison ---")
        for name, df in results.items():
            if 'temperature_2m' in df.columns and len(df) > 0:
                avg_temp = df['temperature_2m'].mean()
                print(f"{name}: {avg_temp:.1f}°C average")


def demonstrate_all_providers():
    """Demonstrate all weather providers."""
    print("Weather Data Provider Demonstration")
    print("=" * 50)
    
    # Demo Open-Meteo (always works)
    example_open_meteo()
    
    # Demo Meteostat (if available)
    example_meteostat()
    
    # Demo API-based providers (need API keys)
    # Note: Replace with actual API keys to test
    api_keys = {
        "openweathermap": "your_openweathermap_api_key_here",
        "tomorrow_io": "your_tomorrow_io_api_key_here",
        "weatherapi": "your_weatherapi_com_api_key_here"
    }
    
    example_with_api_key(OpenWeatherMapProvider, "OpenWeatherMap", api_keys["openweathermap"])
    example_with_api_key(TomorrowIOProvider, "Tomorrow.io", api_keys["tomorrow_io"])
    example_with_api_key(WeatherAPIProvider, "WeatherAPI.com", api_keys["weatherapi"])
    
    # Demo python-weather (if available)
    print("\n=== Python-Weather Provider ===")
    try:
        provider = PythonWeatherProvider()
        print("✓ python-weather package available")
        print("  Note: This provider fetches forecast data only")
    except ImportError as e:
        print(f"✗ Package not installed: {e}")
        print("  Install with: pip install python-weather")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Provider comparison
    compare_providers_demo()


def create_provider_factory(provider_type: str, **kwargs):
    """
    Factory function to create weather providers dynamically.
    
    Args:
        provider_type: Type of provider ('open-meteo', 'meteostat', 'openweathermap', etc.)
        **kwargs: Additional arguments like API keys
    
    Returns:
        Weather provider instance
    """
    providers = {
        'open-meteo': lambda: OpenMeteoWeatherDataProvider(),
        'meteostat': lambda: MeteostatProvider(),
        'openweathermap': lambda: OpenWeatherMapProvider(kwargs.get('api_key', '')),
        'tomorrow-io': lambda: TomorrowIOProvider(kwargs.get('api_key', '')),
        'weatherapi': lambda: WeatherAPIProvider(kwargs.get('api_key', '')),
        'python-weather': lambda: PythonWeatherProvider()
    }
    
    if provider_type not in providers:
        raise ValueError(f"Unknown provider type: {provider_type}")
    
    # Validate API key for providers that require it
    api_key_required = ['openweathermap', 'tomorrow-io', 'weatherapi']
    if provider_type in api_key_required:
        api_key = kwargs.get('api_key')
        if not api_key:
            raise ValueError(f"API key is required for {provider_type} provider")
    
    return providers[provider_type]()


if __name__ == "__main__":
    demonstrate_all_providers()
    
    print("\n" + "=" * 50)
    print("Provider Factory Example:")
    
    # Example of using the factory
    try:
        provider = create_provider_factory('open-meteo')
        print("✓ Created Open-Meteo provider using factory")
    except Exception as e:
        print(f"✗ Factory error: {e}")

"""
Python Weather (python-weather) library provider implementation.

python-weather is a simple Python package that provides weather information
without requiring API keys for basic functionality.
"""

import asyncio
import pandas as pd
from datetime import datetime, timedelta
from typing import Any, Optional
from ..core import WeatherDataProvider, APIKeyError


class PythonWeatherProvider(WeatherDataProvider):
    """
    Weather data provider using the python-weather library.
    
    python-weather is a simple library that provides:
    - Current weather conditions
    - Short-term forecasts
    - No API key required for basic usage
    - Limited historical data
    - Good for quick prototyping and testing
    
    Note: Requires 'python-weather' package to be installed.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        # python-weather doesn't require an API key for basic functionality
        self.api_key = api_key
    
    async def _get_weather_async(self, city: str) -> Any:
        """Async method to get weather data."""
        try:
            import python_weather
        except ImportError:
            raise ImportError(
                "python-weather package is required. Install with: "
                "pip install python-weather"
            )
        
        async with python_weather.Client(unit=python_weather.METRIC) as client:
            weather = await client.get(city)
            return weather
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict[str, Any]:
        """Fetch weather data using python-weather library."""
        # Convert coordinates to nearest city (simplified approach)
        # In a production system, you might use a geocoding service
        location_str = f"{latitude},{longitude}"
        
        try:
            weather = asyncio.run(self._get_weather_async(location_str))
            
            # Convert python-weather data to our expected format
            weather_data = {
                'current': {
                    'location': location_str,
                    'temperature': weather.temperature,
                    'description': weather.description,
                    'humidity': getattr(weather, 'humidity', None),
                    'wind_speed': getattr(weather, 'wind_speed', None),
                    'pressure': getattr(weather, 'pressure', None)
                },
                'forecasts': []
            }
            
            # Add daily forecasts
            for forecast in weather.forecasts:
                daily_data = {
                    'date': forecast.date,
                    'temperature': forecast.temperature,
                    'description': forecast.description,
                    'hourly': []
                }
                
                # Add hourly data if available
                for hourly in forecast.hourly:
                    hourly_data = {
                        'time': hourly.time,
                        'temperature': hourly.temperature,
                        'description': hourly.description,
                        'humidity': getattr(hourly, 'humidity', None),
                        'wind_speed': getattr(hourly, 'wind_speed', None),
                        'precipitation': getattr(hourly, 'precipitation', None)
                    }
                    daily_data['hourly'].append(hourly_data)
                
                weather_data['forecasts'].append(daily_data)
            
            return weather_data
            
        except ImportError as e:
            raise ImportError(f"python-weather import error: {e}") from e
        except Exception as e:
            raise ValueError(f"python-weather error: {e}") from e
    
    def process_weather_data(self, raw_data: dict[str, Any], hourly_params: list[str]) -> pd.DataFrame:
        """Process python-weather response into standard DataFrame format."""
        try:
            processed_data = []
            
            # Handle empty raw data
            if not raw_data:
                return pd.DataFrame()
            
            # Process current weather if no forecasts available
            if not raw_data.get('forecasts'):
                current = raw_data.get('current', {})
                if current:  # Only add if current data exists
                    current_data = {
                        'time': pd.to_datetime(datetime.now()),
                        'temperature_2m': current.get('temperature'),
                        'relative_humidity_2m': current.get('humidity'),
                        'wind_speed_10m': current.get('wind_speed'),
                        'pressure_msl': current.get('pressure'),
                        'description': current.get('description')
                    }
                    processed_data.append(current_data)
            
            # Process forecast data
            for forecast in raw_data.get('forecasts', []):
                if 'hourly' in forecast and forecast['hourly']:
                    # Process hourly data
                    for hourly in forecast['hourly']:
                        try:
                            # Handle time conversion more robustly
                            time_val = hourly.get('time', forecast.get('date'))
                            if time_val:
                                hour_time = pd.to_datetime(time_val)
                            else:
                                hour_time = pd.to_datetime(datetime.now())
                        except (ValueError, TypeError):
                            hour_time = pd.to_datetime(datetime.now())
                        
                        hour_data = {
                            'time': hour_time,
                            'temperature_2m': hourly.get('temperature'),
                            'relative_humidity_2m': hourly.get('humidity'),
                            'wind_speed_10m': hourly.get('wind_speed'),
                            'precipitation': hourly.get('precipitation'),
                            'description': hourly.get('description')
                        }
                        processed_data.append(hour_data)
                else:
                    # Process daily data as single point
                    try:
                        # Handle date conversion more robustly
                        date_val = forecast.get('date')
                        if date_val:
                            daily_time = pd.to_datetime(date_val)
                        else:
                            daily_time = pd.to_datetime(datetime.now())
                    except (ValueError, TypeError):
                        daily_time = pd.to_datetime(datetime.now())
                    
                    daily_data = {
                        'time': daily_time,
                        'temperature_2m': forecast.get('temperature'),
                        'description': forecast.get('description')
                    }
                    processed_data.append(daily_data)
            
            df = pd.DataFrame(processed_data)
            
            # Ensure time column is properly formatted
            if 'time' in df.columns:
                df['time'] = pd.to_datetime(df['time'])
            
            return df
            
        except Exception as e:
            raise ValueError(f"Error processing python-weather data: {e}") from e
    
    def get_provider_info(self) -> dict[str, Any]:
        """Get information about this weather provider."""
        return {
            'name': 'python-weather',
            'description': 'Simple Python weather library',
            'website': 'https://pypi.org/project/python-weather/',
            'api_key_required': False,
            'free_tier': True,
            'rate_limits': 'Limited by underlying data source',
            'data_sources': 'Various weather services',
            'supported_parameters': [
                'temperature_2m',
                'relative_humidity_2m',
                'wind_speed_10m',
                'precipitation',
                'pressure_msl',
                'description'
            ],
            'historical_data': False,
            'forecast_days': 7,
            'update_frequency': 'Hourly'
        }

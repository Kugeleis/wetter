"""
Tomorrow.io weather data provider implementation.

Tomorrow.io provides real-time and forecast weather data with high accuracy.
Requires an API key from Tomorrow.io.
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Any
from ..core import WeatherDataProvider, APIKeyError


class TomorrowIOProvider(WeatherDataProvider):
    """
    Weather data provider for Tomorrow.io API.
    
    Tomorrow.io provides:
    - Real-time weather data
    - Weather forecasts
    - Historical weather data
    - High accuracy and resolution
    - Requires API key
    
    Website: https://tomorrow.io/
    """
    
    def __init__(self, api_key: str):
        if not api_key or api_key.startswith("your_"):
            raise APIKeyError("Valid Tomorrow.io API key is required")
        
        self.api_key = api_key
        self.base_url = "https://api.tomorrow.io/v4/timelines"
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict[str, Any]:
        """Fetch weather data from Tomorrow.io API."""
        # Map standard parameters to Tomorrow.io field names
        param_mapping = {
            'temperature_2m': 'temperature',
            'relative_humidity_2m': 'humidity',
            'wind_speed_10m': 'windSpeed',
            'wind_direction_10m': 'windDirection',
            'precipitation': 'precipitationIntensity',
            'pressure_msl': 'pressureSurfaceLevel',
            'cloud_cover': 'cloudCover'
        }
        
        # Convert to Tomorrow.io parameter names
        tomorrow_params = []
        for param in hourly_params:
            if param in param_mapping:
                tomorrow_params.append(param_mapping[param])
        
        payload = {
            "location": f"{latitude},{longitude}",
            "fields": tomorrow_params,
            "units": "metric",
            "timesteps": ["1h"],
            "startTime": f"{start_date}T00:00:00Z",
            "endTime": f"{end_date}T23:59:59Z"
        }
        
        headers = {
            "Accept": "application/json",
            "apikey": self.api_key
        }
        
        try:
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if "code" in data and data["code"] != 200:
                raise ValueError(f"Tomorrow.io API Error: {data.get('message', 'Unknown error')}")
            
            return data
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(f"Tomorrow.io API request error: {e}") from e
    
    def process_weather_data(self, raw_data: dict[str, Any], hourly_params: list[str]) -> pd.DataFrame:
        """Process Tomorrow.io response into standard DataFrame format."""
        try:
            timelines = raw_data.get('data', {}).get('timelines', [])
            if not timelines:
                raise KeyError("No timeline data found in response")
            
            if 'intervals' not in timelines[0]:
                raise KeyError("Missing expected key in Tomorrow.io response: 'intervals'")
            
            intervals = timelines[0]['intervals']
            
            processed_data = []
            for interval in intervals:
                start_time = interval['startTime']
                values = interval['values']
                
                # Map Tomorrow.io values back to standard format
                hour_data = {
                    'time': pd.to_datetime(start_time),
                    'temperature_2m': values.get('temperature'),
                    'relative_humidity_2m': values.get('humidity'),
                    'wind_speed_10m': values.get('windSpeed'),
                    'wind_direction_10m': values.get('windDirection'),
                    'precipitation': values.get('precipitationIntensity'),
                    'pressure_msl': values.get('pressureSurfaceLevel'),
                    'cloud_cover': values.get('cloudCover')
                }
                processed_data.append(hour_data)
            
            return pd.DataFrame(processed_data)
        except (KeyError, IndexError) as e:
            if "Missing expected key in Tomorrow.io response:" in str(e):
                # Re-raise the original KeyError without double-wrapping
                raise e
            else:
                raise KeyError(f"Missing expected key in Tomorrow.io response: {e}") from e

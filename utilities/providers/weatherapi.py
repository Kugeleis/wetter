"""
WeatherAPI.com weather data provider implementation.

WeatherAPI.com provides current weather, forecasts, and historical data.
Requires an API key with a generous free tier.
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Any
from ..core import WeatherDataProvider, APIKeyError


class WeatherAPIProvider(WeatherDataProvider):
    """
    Weather data provider for WeatherAPI.com.
    
    WeatherAPI.com provides:
    - Current weather conditions
    - Weather forecasts up to 10 days
    - Historical weather data
    - Global coverage
    - Generous free tier (1M calls/month)
    - Requires API key
    
    Website: https://weatherapi.com/
    """
    
    def __init__(self, api_key: str):
        if not api_key or api_key.startswith("your_"):
            raise APIKeyError("Valid WeatherAPI.com API key is required")
        
        self.api_key = api_key
        self.base_url = "http://api.weatherapi.com/v1"
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict[str, Any]:
        """Fetch weather data from WeatherAPI.com."""
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        now = datetime.now()
        
        # WeatherAPI.com has different endpoints for historical vs forecast data
        if end_dt < now:
            # Historical data
            return self._fetch_historical_data(latitude, longitude, start_date, end_date)
        else:
            # Forecast data
            return self._fetch_forecast_data(latitude, longitude, start_date, end_date)
    
    def _fetch_historical_data(self, latitude: float, longitude: float, start_date: str, end_date: str) -> dict[str, Any]:
        """Fetch historical weather data."""
        all_data = []
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        current_date = start_dt
        while current_date <= end_dt:
            date_str = current_date.strftime("%Y-%m-%d")
            
            params = {
                "key": self.api_key,
                "q": f"{latitude},{longitude}",
                "dt": date_str,
                "aqi": "no"
            }
            
            try:
                response = requests.get(f"{self.base_url}/history.json", params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                if "error" in data:
                    raise ValueError(f"WeatherAPI Error: {data['error']['message']}")
                
                # Extract hourly data
                if "forecast" in data and "forecastday" in data["forecast"]:
                    for day in data["forecast"]["forecastday"]:
                        if "hour" in day:
                            all_data.extend(day["hour"])
                
                current_date += timedelta(days=1)
            except requests.exceptions.RequestException as e:
                raise requests.exceptions.RequestException(f"WeatherAPI request error: {e}") from e
        
        return {"forecast": {"forecastday": [{"hour": all_data}]}}
    
    def _fetch_forecast_data(self, latitude: float, longitude: float, start_date: str, end_date: str) -> dict[str, Any]:
        """Fetch forecast weather data."""
        # Calculate days needed
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        days = (end_dt - start_dt).days + 1
        
        params = {
            "key": self.api_key,
            "q": f"{latitude},{longitude}",
            "days": min(days, 10),  # WeatherAPI.com max is 10 days
            "aqi": "no"
        }
        
        try:
            response = requests.get(f"{self.base_url}/forecast.json", params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if "error" in data:
                raise ValueError(f"WeatherAPI Error: {data['error']['message']}")
            
            return data
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(f"WeatherAPI request error: {e}") from e
    
    def process_weather_data(self, raw_data: dict[str, Any], hourly_params: list[str]) -> pd.DataFrame:
        """Process WeatherAPI.com response into standard DataFrame format."""
        try:
            processed_data = []
            
            if "forecast" not in raw_data:
                raise KeyError("Missing expected key in WeatherAPI response: 'forecast'")
            
            forecast_days = raw_data["forecast"].get("forecastday", [])
            
            for day in forecast_days:
                hours = day.get("hour", [])
                for hour in hours:
                    hour_data = {
                        'time': pd.to_datetime(hour['time']),
                        'temperature_2m': hour.get('temp_c'),
                        'relative_humidity_2m': hour.get('humidity'),
                        'wind_speed_10m': hour.get('wind_kph', 0) * 0.277778,  # Convert km/h to m/s
                        'wind_direction_10m': hour.get('wind_degree'),
                        'precipitation': hour.get('precip_mm', 0),
                        'pressure_msl': hour.get('pressure_mb'),
                        'cloud_cover': hour.get('cloud'),
                        'visibility': hour.get('vis_km')
                    }
                    processed_data.append(hour_data)
            
            return pd.DataFrame(processed_data)
        except KeyError as e:
            raise KeyError(f"Missing expected key in WeatherAPI response: {e}") from e

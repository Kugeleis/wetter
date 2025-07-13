"""
Implementation of additional weather data providers.

This file contains implementations for various weather APIs that extend
the WeatherDataProvider abstraction.
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
from .weather_utils import WeatherDataProvider


class OpenWeatherMapProvider(WeatherDataProvider):
    """
    Weather data provider for OpenWeatherMap API.
    
    Supports both current/forecast and historical data.
    Requires an API key from https://openweathermap.org/api
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.current_url = "https://api.openweathermap.org/data/2.5/forecast"
        self.historical_url = "https://api.openweathermap.org/data/3.0/onecall/timemachine"
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict:
        """Fetches weather data from OpenWeatherMap API."""
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        now = datetime.now()
        
        if start_dt > now:
            # Future data - use forecast API
            return self._fetch_forecast_data(latitude, longitude, start_date, end_date)
        else:
            # Historical data - use timemachine API
            return self._fetch_historical_data(latitude, longitude, start_date, end_date)
    
    def _fetch_forecast_data(self, latitude: float, longitude: float, start_date: str, end_date: str) -> dict:
        """Fetch forecast data for future dates."""
        params = {
            "lat": latitude,
            "lon": longitude,
            "appid": self.api_key,
            "units": "metric"
        }
        
        try:
            response = requests.get(self.current_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "cod" in data and str(data["cod"]) != "200":
                raise ValueError(f"API Error: {data.get('message', 'Unknown error')}")
            
            return data
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(f"Network or API request error: {e}") from e
    
    def _fetch_historical_data(self, latitude: float, longitude: float, start_date: str, end_date: str) -> dict:
        """Fetch historical data using timemachine API."""
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        all_data = []
        current_date = start_dt
        
        while current_date <= end_dt:
            timestamp = int(current_date.timestamp())
            params = {
                "lat": latitude,
                "lon": longitude,
                "dt": timestamp,
                "appid": self.api_key,
                "units": "metric"
            }
            
            try:
                response = requests.get(self.historical_url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if "data" in data:
                    all_data.extend(data["data"])
                
                current_date += timedelta(days=1)
            except requests.exceptions.RequestException as e:
                raise requests.exceptions.RequestException(f"Network or API request error: {e}") from e
        
        return {"list": all_data}
    
    def process_weather_data(self, raw_data: dict, hourly_params: list[str]) -> pd.DataFrame:
        """Process OpenWeatherMap response into standard DataFrame format."""
        try:
            if "list" in raw_data:
                # Forecast or historical data
                weather_data = raw_data["list"]
            else:
                # Historical timemachine data
                weather_data = raw_data.get("data", [])
            
            processed_data = []
            for item in weather_data:
                hour_data = {
                    'time': pd.to_datetime(item['dt'], unit='s'),
                    'temperature_2m': item.get('temp', item.get('main', {}).get('temp', 0)),
                    'relative_humidity_2m': item.get('humidity', item.get('main', {}).get('humidity', 0)),
                    'wind_speed_10m': item.get('wind_speed', item.get('wind', {}).get('speed', 0)),
                    'precipitation': (item.get('rain', {}).get('1h', 0) + 
                                   item.get('snow', {}).get('1h', 0))
                }
                processed_data.append(hour_data)
            
            return pd.DataFrame(processed_data)
        except KeyError as e:
            raise KeyError(f"Missing expected key in API response: {e}") from e


class MeteostatProvider(WeatherDataProvider):
    """
    Weather data provider for Meteostat API.
    
    Uses the meteostat Python library for historical weather data.
    No API key required, but requires meteostat package: pip install meteostat
    """
    
    def __init__(self):
        try:
            from meteostat import Point, Hourly
            self.Point = Point
            self.Hourly = Hourly
        except ImportError:
            raise ImportError("meteostat package is required. Install with: pip install meteostat")
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict:
        """Fetch weather data from Meteostat."""
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            
            # Create Point
            location = self.Point(latitude, longitude)
            
            # Get hourly data
            data = self.Hourly(location, start_dt, end_dt)
            df = data.fetch()
            
            # Convert to dictionary format for consistency
            return {"hourly": df.reset_index().to_dict('records')}
        except Exception as e:
            raise requests.exceptions.RequestException(f"Meteostat API error: {e}") from e
    
    def process_weather_data(self, raw_data: dict, hourly_params: list[str]) -> pd.DataFrame:
        """Process Meteostat response into standard DataFrame format."""
        try:
            hourly_data = raw_data['hourly']
            df = pd.DataFrame(hourly_data)
            
            # Rename columns to match standard format
            column_mapping = {
                'time': 'time',
                'temp': 'temperature_2m',
                'rhum': 'relative_humidity_2m',
                'wspd': 'wind_speed_10m',
                'prcp': 'precipitation'
            }
            
            # Rename available columns
            for old_col, new_col in column_mapping.items():
                if old_col in df.columns:
                    df = df.rename(columns={old_col: new_col})
            
            # Ensure time column is datetime
            if 'time' in df.columns:
                df['time'] = pd.to_datetime(df['time'])
            
            return df
        except KeyError as e:
            raise KeyError(f"Missing expected key in API response: {e}") from e


class TomorrowIOProvider(WeatherDataProvider):
    """
    Weather data provider for Tomorrow.io API.
    
    Requires an API key from https://tomorrow.io
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.tomorrow.io/v4/timelines"
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict:
        """Fetch weather data from Tomorrow.io API."""
        # Map our parameters to Tomorrow.io field names
        field_mapping = {
            'temperature_2m': 'temperature',
            'relative_humidity_2m': 'humidity',
            'wind_speed_10m': 'windSpeed',
            'precipitation': 'precipitationIntensity'
        }
        
        fields = [field_mapping.get(param, param) for param in hourly_params]
        
        params = {
            "location": f"{latitude},{longitude}",
            "fields": ",".join(fields),
            "timesteps": "1h",
            "startTime": f"{start_date}T00:00:00Z",
            "endTime": f"{end_date}T23:59:59Z",
            "units": "metric",
            "apikey": self.api_key
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "data" not in data:
                raise ValueError(f"API Error: {data.get('message', 'Unknown error')}")
            
            return data
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(f"Network or API request error: {e}") from e
    
    def process_weather_data(self, raw_data: dict, hourly_params: list[str]) -> pd.DataFrame:
        """Process Tomorrow.io response into standard DataFrame format."""
        try:
            timelines = raw_data['data']['timelines']
            if not timelines:
                raise KeyError("No timeline data found")
            
            intervals = timelines[0]['intervals']
            processed_data = []
            
            for interval in intervals:
                values = interval['values']
                hour_data = {
                    'time': pd.to_datetime(interval['startTime']),
                    'temperature_2m': values.get('temperature', 0),
                    'relative_humidity_2m': values.get('humidity', 0),
                    'wind_speed_10m': values.get('windSpeed', 0),
                    'precipitation': values.get('precipitationIntensity', 0)
                }
                processed_data.append(hour_data)
            
            return pd.DataFrame(processed_data)
        except KeyError as e:
            raise KeyError(f"Missing expected key in API response: {e}") from e


class PythonWeatherProvider(WeatherDataProvider):
    """
    Weather data provider using the python-weather library.
    
    Uses the python-weather package which aggregates multiple weather sources.
    Requires: pip install python-weather
    """
    
    def __init__(self):
        try:
            import python_weather
            self.python_weather = python_weather
        except ImportError:
            raise ImportError("python-weather package is required. Install with: pip install python-weather")
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict:
        """Fetch weather data using python-weather library."""
        import asyncio
        
        async def get_weather():
            async with self.python_weather.Client(unit=self.python_weather.METRIC) as client:
                # python-weather works with city names, so we'll use coordinates as location
                location = f"{latitude},{longitude}"
                weather = await client.get(location)
                
                all_data = []
                for daily in weather.daily_forecasts:
                    for hourly in daily.hourly_forecasts:
                        hour_data = {
                            'time': hourly.time,
                            'temperature': hourly.temperature,
                            'humidity': getattr(hourly, 'humidity', 0),
                            'wind_speed': getattr(hourly, 'wind_speed', 0),
                            'precipitation': getattr(hourly, 'precipitation', 0)
                        }
                        all_data.append(hour_data)
                
                return {"hourly": all_data}
        
        try:
            # Run the async function
            if hasattr(asyncio, 'run'):
                return asyncio.run(get_weather())
            else:
                # Fallback for older Python versions
                loop = asyncio.get_event_loop()
                return loop.run_until_complete(get_weather())
        except Exception as e:
            raise requests.exceptions.RequestException(f"python-weather error: {e}") from e
    
    def process_weather_data(self, raw_data: dict, hourly_params: list[str]) -> pd.DataFrame:
        """Process python-weather response into standard DataFrame format."""
        try:
            hourly_data = raw_data['hourly']
            processed_data = []
            
            for hour in hourly_data:
                hour_data = {
                    'time': pd.to_datetime(hour['time']),
                    'temperature_2m': hour.get('temperature', 0),
                    'relative_humidity_2m': hour.get('humidity', 0),
                    'wind_speed_10m': hour.get('wind_speed', 0),
                    'precipitation': hour.get('precipitation', 0)
                }
                processed_data.append(hour_data)
            
            return pd.DataFrame(processed_data)
        except KeyError as e:
            raise KeyError(f"Missing expected key in API response: {e}") from e


class WeatherAPIProvider(WeatherDataProvider):
    """
    Weather data provider for WeatherAPI.com.
    
    Requires an API key from https://weatherapi.com
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "http://api.weatherapi.com/v1/history.json"
        self.forecast_url = "http://api.weatherapi.com/v1/forecast.json"
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict:
        """Fetch weather data from WeatherAPI.com."""
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        now = datetime.now()
        
        all_data = []
        current_date = start_dt
        
        while current_date <= end_dt:
            date_str = current_date.strftime("%Y-%m-%d")
            
            # Choose API endpoint based on date
            if current_date > now:
                url = self.forecast_url
                params = {
                    "key": self.api_key,
                    "q": f"{latitude},{longitude}",
                    "dt": date_str,
                    "aqi": "no",
                    "alerts": "no"
                }
            else:
                url = self.base_url
                params = {
                    "key": self.api_key,
                    "q": f"{latitude},{longitude}",
                    "dt": date_str,
                    "aqi": "no",
                    "alerts": "no"
                }
            
            try:
                response = requests.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if "error" in data:
                    raise ValueError(f"API Error: {data['error']['message']}")
                
                if "forecast" in data:
                    all_data.extend(data["forecast"]["forecastday"])
                
                current_date += timedelta(days=1)
            except requests.exceptions.RequestException as e:
                raise requests.exceptions.RequestException(f"Network or API request error: {e}") from e
        
        return {"forecast": {"forecastday": all_data}}
    
    def process_weather_data(self, raw_data: dict, hourly_params: list[str]) -> pd.DataFrame:
        """Process WeatherAPI.com response into standard DataFrame format."""
        try:
            forecast_days = raw_data['forecast']['forecastday']
            processed_data = []
            
            for day in forecast_days:
                for hour in day['hour']:
                    hour_data = {
                        'time': pd.to_datetime(hour['time']),
                        'temperature_2m': hour['temp_c'],
                        'relative_humidity_2m': hour['humidity'],
                        'wind_speed_10m': hour['wind_kph'] / 3.6,  # Convert kph to m/s
                        'precipitation': hour['precip_mm']
                    }
                    processed_data.append(hour_data)
            
            return pd.DataFrame(processed_data)
        except KeyError as e:
            raise KeyError(f"Missing expected key in API response: {e}") from e

"""
OpenWeatherMap weather data provider implementation.

OpenWeatherMap provides comprehensive weather data including current conditions,
forecasts, and historical data. Requires an API key.
"""

from datetime import datetime, timedelta
from typing import Any

import pandas as pd
import requests

from ..core import APIKeyError, WeatherDataProvider


class OpenWeatherMapProvider(WeatherDataProvider):
    """
    Weather data provider for OpenWeatherMap API.

    OpenWeatherMap provides:
    - Current weather conditions
    - Weather forecasts up to 5 days
    - Historical weather data
    - Global coverage
    - Requires API key (free tier available)

    Website: https://openweathermap.org/api
    """

    def __init__(self, api_key: str):
        if not api_key or api_key.startswith("your_"):
            raise APIKeyError("Valid OpenWeatherMap API key is required")

        self.api_key = api_key
        self.current_url = "https://api.openweathermap.org/data/2.5/forecast"
        self.historical_url = (
            "https://api.openweathermap.org/data/3.0/onecall/timemachine"
        )

    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str],
    ) -> dict[str, Any]:
        """Fetches weather data from OpenWeatherMap API."""
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        now = datetime.now()

        if start_dt > now:
            # Future data - use forecast API
            return self._fetch_forecast_data(latitude, longitude, start_date, end_date)
        else:
            # Historical data - use timemachine API
            return self._fetch_historical_data(
                latitude, longitude, start_date, end_date
            )

    def _fetch_forecast_data(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]:
        """Fetch forecast data for future dates."""
        params = {
            "lat": latitude,
            "lon": longitude,
            "appid": self.api_key,
            "units": "metric",
        }

        try:
            response = requests.get(self.current_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if "cod" in data and str(data["cod"]) != "200":
                raise ValueError(f"API Error: {data.get('message', 'Unknown error')}")

            return data
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(
                f"Network or API request error: {e}"
            ) from e

    def _fetch_historical_data(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]:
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
                "units": "metric",
            }

            try:
                response = requests.get(self.historical_url, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()

                if "data" in data:
                    all_data.extend(data["data"])

                current_date += timedelta(days=1)
            except requests.exceptions.RequestException as e:
                raise requests.exceptions.RequestException(
                    f"Network or API request error: {e}"
                ) from e

        return {"list": all_data}

    def process_weather_data(
        self, raw_data: dict[str, Any], hourly_params: list[str]
    ) -> pd.DataFrame:
        """Process OpenWeatherMap response into standard DataFrame format."""
        try:
            if "list" in raw_data:
                # Forecast or historical data
                weather_data = raw_data["list"]
            elif "data" in raw_data:
                # Historical timemachine data
                weather_data = raw_data["data"]
            else:
                # Missing expected keys
                raise KeyError(
                    f"Missing expected key in API response: expected 'list' or 'data', got {list(raw_data.keys())}"
                )

            processed_data = []
            for item in weather_data:
                hour_data = {
                    "time": pd.to_datetime(item["dt"], unit="s"),
                    "temperature_2m": item.get(
                        "temp", item.get("main", {}).get("temp", None)
                    ),
                    "relative_humidity_2m": item.get(
                        "humidity", item.get("main", {}).get("humidity", None)
                    ),
                    "wind_speed_10m": item.get(
                        "wind_speed", item.get("wind", {}).get("speed", None)
                    ),
                    "precipitation": (
                        item.get("rain", {}).get("1h", 0)
                        + item.get("snow", {}).get("1h", 0)
                    ),
                }
                processed_data.append(hour_data)

            return pd.DataFrame(processed_data)
        except KeyError as e:
            raise KeyError(f"Missing expected key in API response: {e}") from e

"""
Open-Meteo weather data provider implementation.

Open-Meteo provides free weather data without requiring API keys.
Supports both historical data and forecasts with global coverage.
"""

from datetime import datetime
from typing import Any

import pandas as pd
import requests

from ..core import WeatherDataProvider


class OpenMeteoWeatherDataProvider(WeatherDataProvider):
    """
    Implementation of WeatherDataProvider for the Open-Meteo API.

    Open-Meteo is a free weather API that provides:
    - Historical weather data
    - Weather forecasts
    - Climate data
    - No API key required

    Website: https://open-meteo.com/
    """

    def __init__(self):
        self.api_base_url = "https://api.open-meteo.com/v1/forecast"
        self.archive_api_url = "https://archive-api.open-meteo.com/v1/archive"

    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str],
    ) -> dict[str, Any]:
        """
        Fetches hourly weather data from the Open-Meteo API.

        Args:
            latitude: The latitude of the location.
            longitude: The longitude of the location.
            start_date: The start date for the data in 'YYYY-MM-DD' format.
            end_date: The end date for the data in 'YYYY-MM-DD' format.
            hourly_params: A list of hourly weather parameters to fetch.

        Returns:
            A dictionary containing the raw API response.

        Raises:
            requests.exceptions.RequestException: If there's an issue with the API request.
            ValueError: If the API returns an error.
        """
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": ",".join(hourly_params),
            "start_date": start_date,
            "end_date": end_date,
            "timezone": "auto",
        }

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        now = datetime.now()
        use_archive = end_dt < now and (now - start_dt).days > 60
        api_url = self.archive_api_url if use_archive else self.api_base_url

        try:
            response = requests.get(api_url, params=params, timeout=30)
            response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
            data = response.json()
            if "error" in data:
                raise ValueError(f"API Error: {data.get('reason', 'Unknown error')}")
            return data
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(
                f"Network or API request error: {e}"
            ) from e

    def process_weather_data(
        self, raw_data: dict[str, Any], hourly_params: list[str]
    ) -> pd.DataFrame:
        """
        Processes the raw API response into a pandas DataFrame.

        Args:
            raw_data: The raw dictionary response from the weather API.
            hourly_params: The list of hourly parameters that were requested.

        Returns:
            A pandas DataFrame with 'time' as datetime objects and other columns for weather parameters.

        Raises:
            KeyError: If expected keys are missing from the raw data.
        """
        try:
            hourly_data = raw_data["hourly"]
            df = pd.DataFrame(hourly_data)
            df["time"] = pd.to_datetime(df["time"])
            return df
        except KeyError as e:
            raise KeyError(
                f"Missing expected key in API response: {e}. Raw data structure might be incorrect."
            ) from e

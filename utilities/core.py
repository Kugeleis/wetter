"""
Core weather data provider abstractions and base classes.

This module contains the fundamental interfaces and types that all weather
providers must implement for consistent behavior across different APIs.
"""

from abc import ABC, abstractmethod
import pandas as pd
from typing import Any


class WeatherDataProvider(ABC):
    """
    Abstract base class for weather data providers.
    
    This class defines the interface that all weather data providers must implement
    to ensure consistent behavior across different weather APIs.
    """
    
    @abstractmethod
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str]
    ) -> dict[str, Any]:
        """
        Fetches hourly weather data from the weather API.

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
        pass
    
    @abstractmethod
    def process_weather_data(self, raw_data: dict[str, Any], hourly_params: list[str]) -> pd.DataFrame:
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
        pass


# Common exceptions for weather data providers
class WeatherDataError(Exception):
    """Base exception for weather data related errors."""
    pass


class APIKeyError(WeatherDataError):
    """Raised when API key is missing or invalid."""
    pass


class LocationError(WeatherDataError):
    """Raised when location coordinates are invalid."""
    pass


class DateRangeError(WeatherDataError):
    """Raised when date range is invalid."""
    pass


class ParameterError(WeatherDataError):
    """Raised when weather parameters are invalid."""
    pass


# Type aliases for better readability
WeatherData = dict[str, Any]
ParameterList = list[str]
LocationCoords = tuple[float, float]  # (latitude, longitude)
DateRange = tuple[str, str]  # (start_date, end_date)

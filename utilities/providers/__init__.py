"""
Weather data providers package.

This package contains implementations of weather data providers for various APIs.
All providers implement the WeatherDataProvider interface for consistent usage.
"""

from .meteostat import MeteostatProvider
from .open_meteo import OpenMeteoWeatherDataProvider
from .openweathermap import OpenWeatherMapProvider
from .python_weather import PythonWeatherProvider
from .tomorrow_io import TomorrowIOProvider
from .weatherapi import WeatherAPIProvider

__all__: list[str] = [
    "MeteostatProvider",
    "OpenMeteoWeatherDataProvider",
    "OpenWeatherMapProvider",
    "PythonWeatherProvider",
    "TomorrowIOProvider",
    "WeatherAPIProvider",
]

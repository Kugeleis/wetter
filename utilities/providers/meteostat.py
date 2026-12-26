"""
Meteostat weather data provider implementation.

Meteostat provides historical weather data from meteorological stations worldwide.
Uses the meteostat Python package and requires no API key.
"""

from datetime import datetime
from typing import Any

import pandas as pd
import requests
from meteostat.api.timeseries import TimeSeries
from pandas.core.frame import DataFrame

from ..core import WeatherDataProvider


class MeteostatProvider(WeatherDataProvider):
    """
    Weather data provider for Meteostat API.

    Meteostat provides:
    - Historical weather data from meteorological stations
    - High-quality, validated data
    - Global coverage (where stations exist)
    - No API key required
    - Requires meteostat Python package

    Installation: pip install meteostat
    Website: https://meteostat.net/
    """

    def __init__(self):
        try:
            from meteostat import Point, hourly, nearby

            self.Point = Point
            self.Hourly = hourly
            self.nearby = nearby
        except ImportError as e:
            raise ImportError(
                "meteostat package is required. Install with: uv add meteostat"
            ) from e

    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        hourly_params: list[str],
    ) -> dict[str, Any]:
        """Fetch weather data from Meteostat."""
        try:
            start_dt: datetime = datetime.strptime(start_date, "%Y-%m-%d")
            end_dt: datetime = datetime.strptime(end_date, "%Y-%m-%d")

            # Create Point - resolve nearby weather station(s) for Meteostat 2.x
            location = self.Point(latitude, longitude)
            stations: DataFrame = self.nearby(location)
            candidate_stations: list[Any] = (
                list(stations.index[:5])
                if stations is not None and not stations.empty
                else [location]
            )

            # Get hourly data from the nearest station with records in range
            df = None
            for station in candidate_stations:
                data: TimeSeries = self.Hourly(station, start_dt, end_dt)
                candidate_df: DataFrame | None = data.fetch()
                if candidate_df is not None and not candidate_df.empty:
                    df: DataFrame = candidate_df
                    break

            if df is None or df.empty:
                raise ValueError(
                    f"No weather data found for location ({latitude}, {longitude}) "
                    f"in date range {start_date} to {end_date}. "
                    "Try a different location or date range."
                )

            # Convert to dictionary format for consistency
            return {"hourly": df.reset_index().to_dict("records")}

        except Exception as e:
            if "meteostat" in str(e).lower():
                raise requests.exceptions.RequestException(
                    f"Meteostat API error: {e}"
                ) from e
            raise

    def process_weather_data(
        self, raw_data: dict[str, Any], hourly_params: list[str]
    ) -> pd.DataFrame:
        """Process Meteostat response into standard DataFrame format."""
        try:
            hourly_data = raw_data["hourly"]
            df = pd.DataFrame(hourly_data)

            # Meteostat column mapping to standard format
            column_mapping: dict[str, str] = {
                "time": "time",
                "temp": "temperature_2m",
                "rhum": "relative_humidity_2m",
                "wspd": "wind_speed_10m",
                "wdir": "wind_direction_10m",
                "prcp": "precipitation",
                "pres": "pressure_msl",
                "tsun": "sunshine_duration",
            }

            # Rename available columns
            for old_col, new_col in column_mapping.items():
                if old_col in df.columns:
                    df: DataFrame = df.rename(columns={old_col: new_col})

            # Ensure time column is datetime
            if "time" in df.columns:
                df["time"] = pd.to_datetime(df["time"])

            # Fill missing values with NaN for consistency
            for col in df.columns:
                if col != "time":
                    df[col] = pd.to_numeric(df[col], errors="coerce")

            return df

        except KeyError as e:
            raise KeyError(f"Missing expected key in Meteostat response: {e}") from e

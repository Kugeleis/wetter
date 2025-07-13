import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from typing import Dict, List, Any

API_BASE_URL: str = "https://api.open-meteo.com/v1/forecast"

def fetch_weather_data(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    hourly_params: List[str]
) -> Dict[str, Any]:
    """
    Fetches hourly weather data from the Open-Meteo API.

    Args:
        latitude: The latitude of the location.
        longitude: The longitude of the location.
        start_date: The start date for the data in 'YYYY-MM-DD' format.
        end_date: The end date for the data in 'YYYY-MM-DD' format.
        hourly_params: A list of hourly weather parameters to fetch (e.g., ['temperature_2m', 'relative_humidity_2m']).

    Returns:
        A dictionary containing the raw API response.

    Raises:
        requests.exceptions.RequestException: If there's an issue with the API request.
        ValueError: If the API returns an error.
    """
    params: Dict[str, Any] = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(hourly_params),
        "start_date": start_date,
        "end_date": end_date,
        "timezone": "auto",
    }

    try:
        response = requests.get(API_BASE_URL, params=params)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
        data: Dict[str, Any] = response.json()
        if "error" in data:
            raise ValueError(f"API Error: {data['reason']}")
        return data
    except requests.exceptions.RequestException as e:
        raise requests.exceptions.RequestException(f"Network or API request error: {e}") from e

def process_weather_data(raw_data: Dict[str, Any], hourly_params: List[str]) -> pd.DataFrame:
    """
    Processes the raw API response into a pandas DataFrame.

    Args:
        raw_data: The raw dictionary response from the weather API.
        hourly_params: The list of hourly parameters that were requested.

    Returns:
        A pandas DataFrame with 'time' as datetime objects and other columns for weather parameters.

    Raises:
        KeyError: If expected keys (e.g., 'hourly', 'time') are missing from the raw data.
    """
    try:
        hourly_data = raw_data['hourly']
        df = pd.DataFrame(hourly_data)
        df['time'] = pd.to_datetime(df['time'])
        return df
    except KeyError as e:
        raise KeyError(f"Missing expected key in API response: {e}. Raw data structure might be incorrect.") from e

def plot_weather_data(df: pd.DataFrame, column: str, title: str, y_label: str) -> None:
    """
    Plots a specified weather data column over time.

    Args:
        df: The pandas DataFrame containing the weather data.
        column: The name of the column to plot (e.g., 'temperature_2m').
        title: The title of the plot.
        y_label: The label for the y-axis.
    """
    if column not in df.columns:
        print(f"Warning: Column '{column}' not found in DataFrame. Available columns: {df.columns.tolist()}")
        return
        
    plt.figure(figsize=(12, 6))
    plt.plot(df['time'], df[column])
    plt.xlabel('Time')
    plt.ylabel(y_label)
    plt.title(title)
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

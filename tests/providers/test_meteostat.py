from datetime import datetime
from unittest.mock import Mock, patch

import pandas as pd
import pytest

from utilities.providers.meteostat import MeteostatProvider


# Mock the meteostat library
class MockPoint:
    def __init__(self, lat, lon):
        self.lat = lat
        self.lon = lon


class MockHourly:
    def __init__(self, station, start, end):
        self.station = station
        self.start = start
        self.end = end

    def fetch(self):
        # Return a sample DataFrame for testing
        if self.station == "10389":
            return pd.DataFrame(
                {
                    "time": pd.to_datetime(
                        ["2023-01-01 00:00:00", "2023-01-01 01:00:00"]
                    ),
                    "temp": [5.0, 4.5],
                    "rhum": [80.0, 82.0],
                    "wspd": [10.0, 12.0],
                    "prcp": [0.0, 0.1],
                }
            ).set_index("time")
        else:
            return pd.DataFrame()  # Empty DataFrame for no data found scenario


def mock_nearby(location):
    if location.lat == 10.0 and location.lon == 20.0:
        return pd.DataFrame({"distance": [583.2]}, index=["10389"])
    return pd.DataFrame()


@pytest.fixture
def mock_meteostat_modules():
    mock_meteostat = Mock()
    mock_meteostat.Point = MockPoint
    mock_meteostat.hourly = MockHourly
    mock_meteostat.nearby = mock_nearby
    with patch.dict(
        "sys.modules",
        {
            "meteostat": mock_meteostat,
            "meteostat.Point": Mock(return_value=MockPoint(0, 0)),
            "meteostat.hourly": Mock(return_value=MockHourly("00000", None, None)),
            "meteostat.nearby": Mock(return_value=pd.DataFrame()),
        },
    ):
        yield


@pytest.fixture
def meteostat_provider(mock_meteostat_modules):
    return MeteostatProvider()


def test_init_meteostat_installed(meteostat_provider):
    assert meteostat_provider.Point is MockPoint
    assert meteostat_provider.Hourly is MockHourly
    assert meteostat_provider.nearby is mock_nearby


def test_init_meteostat_not_installed():
    with (
        patch.dict("sys.modules", {"meteostat": None}),
        pytest.raises(ImportError, match="meteostat package is required"),
    ):
        MeteostatProvider()


def test_fetch_weather_data_success(meteostat_provider):
    data = meteostat_provider.fetch_weather_data(
        latitude=10.0,
        longitude=20.0,
        start_date="2023-01-01",
        end_date="2023-01-01",
        hourly_params=[],
    )
    assert "hourly" in data
    assert len(data["hourly"]) == 2
    assert data["hourly"][0]["temp"] == 5.0


def test_fetch_weather_data_no_data(meteostat_provider):
    with pytest.raises(ValueError, match="No weather data found for location"):
        meteostat_provider.fetch_weather_data(
            latitude=1.0,
            longitude=1.0,
            start_date="2023-01-01",
            end_date="2023-01-01",
            hourly_params=[],
        )


def test_fetch_weather_data_none_result(meteostat_provider):
    class MockHourlyNone:
        def __init__(self, location, start, end):
            pass

        def fetch(self):
            return None

    meteostat_provider.Hourly = MockHourlyNone
    with pytest.raises(ValueError, match="No weather data found for location"):
        meteostat_provider.fetch_weather_data(
            latitude=10.0,
            longitude=20.0,
            start_date="2023-01-01",
            end_date="2023-01-01",
            hourly_params=[],
        )


def test_process_weather_data_success(meteostat_provider):
    raw_data = {
        "hourly": [
            {
                "time": datetime(2023, 1, 1, 0, 0),
                "temp": 5.0,
                "rhum": 80.0,
                "wspd": 10.0,
                "prcp": 0.0,
            },
            {
                "time": datetime(2023, 1, 1, 1, 0),
                "temp": 4.5,
                "rhum": 82.0,
                "wspd": 12.0,
                "prcp": 0.1,
            },
        ]
    }
    df = meteostat_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert "relative_humidity_2m" in df.columns
    assert "wind_speed_10m" in df.columns
    assert "precipitation" in df.columns
    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["time"])


def test_process_weather_data_missing_hourly_key(meteostat_provider):
    raw_data = {"some_other_key": []}
    with pytest.raises(
        KeyError, match="Missing expected key in Meteostat response: 'hourly'"
    ):
        meteostat_provider.process_weather_data(raw_data, [])

from datetime import datetime
from unittest.mock import Mock, patch

import pandas as pd
import pytest
from box import Box

from utilities.comparison import (
    analyze_provider_differences,
    compare_weather_providers,
    get_provider_info_comparison,
)


# Mock configuration functions
@pytest.fixture
def mock_config_functions():
    with (
        patch("utilities.comparison.load_config") as mock_load_config,
        patch("utilities.comparison.get_location_info") as mock_get_location_info,
        patch("utilities.comparison.get_date_range") as mock_get_date_range,
        patch(
            "utilities.comparison.get_provider_parameters"
        ) as mock_get_provider_parameters,
    ):
        mock_load_config.return_value = Box(
            {
                "location": {
                    "latitude": 10.0,
                    "longitude": 20.0,
                    "name": "Test Location",
                },
                "date_range": {"start_date": "2023-01-01", "end_date": "2023-01-02"},
                "weather_parameters": {
                    "meteostat": ["temperature_2m", "relative_humidity_2m"],
                    "open_meteo": ["temperature_2m", "relative_humidity_2m"],
                },
            }
        )
        mock_get_location_info.return_value = (10.0, 20.0, "Test Location")
        mock_get_date_range.return_value = ("2023-01-01", "2023-01-02")
        mock_get_provider_parameters.side_effect = lambda config, provider_name: (
            config.weather_parameters.get(provider_name, [])
        )
        yield


# Mock provider classes
@pytest.fixture
def mock_providers():
    with (
        patch("utilities.comparison.MeteostatProvider") as MockMeteostatProvider,
        patch(
            "utilities.comparison.OpenMeteoWeatherDataProvider"
        ) as MockOpenMeteoWeatherDataProvider,
    ):
        # Configure mock MeteostatProvider (not async)
        mock_meteostat_instance = Mock()
        mock_meteostat_instance.get_provider_info.return_value = {
            "name": "Meteostat",
            "available": True,
        }
        mock_meteostat_instance.fetch_weather_data.return_value = {
            "hourly": [
                {"time": datetime(2023, 1, 1, 0, 0), "temp": 5.0, "rhum": 80.0},
                {"time": datetime(2023, 1, 1, 1, 0), "temp": 5.5, "rhum": 81.0},
            ]
        }
        mock_meteostat_instance.process_weather_data.return_value = pd.DataFrame(
            {
                "time": pd.to_datetime(["2023-01-01T00:00", "2023-01-01T01:00"]),
                "temperature_2m": [5.0, 5.5],
                "relative_humidity_2m": [80.0, 81.0],
            }
        )
        # Ensure no async behavior in this mock
        mock_meteostat_instance._get_weather_async = None
        MockMeteostatProvider.return_value = mock_meteostat_instance

        # Configure mock OpenMeteoWeatherDataProvider
        mock_open_meteo_instance = Mock()
        mock_open_meteo_instance.get_provider_info.return_value = {
            "name": "Open-Meteo",
            "available": True,
        }
        mock_open_meteo_instance.fetch_weather_data.return_value = {
            "hourly": {
                "time": ["2023-01-01T00:00", "2023-01-01T01:00"],
                "temperature_2m": [5.2, 5.7],
                "relative_humidity_2m": [79.0, 80.0],
            }
        }
        mock_open_meteo_instance.process_weather_data.return_value = pd.DataFrame(
            {
                "time": pd.to_datetime(["2023-01-01T00:00", "2023-01-01T01:00"]),
                "temperature_2m": [5.2, 5.7],
                "relative_humidity_2m": [79.0, 80.0],
            }
        )
        MockOpenMeteoWeatherDataProvider.return_value = mock_open_meteo_instance

        yield MockMeteostatProvider, MockOpenMeteoWeatherDataProvider


@patch("builtins.print")
def test_compare_weather_providers_success(
    mock_print, mock_config_functions, mock_providers
):
    results = compare_weather_providers()
    assert "meteostat" in results
    assert "open_meteo" in results
    assert isinstance(results["meteostat"], pd.DataFrame)
    assert isinstance(results["open_meteo"], pd.DataFrame)
    assert mock_print.called


@patch("builtins.print")
def test_compare_weather_providers_unknown_provider(
    mock_print, mock_config_functions, mock_providers
):
    results = compare_weather_providers(providers_to_compare=["unknown_provider"])
    assert "unknown_provider" not in results
    # Check that the error message was printed
    printed_messages = [str(call) for call in mock_print.call_args_list]
    assert any("unknown_provider" in msg for msg in printed_messages)


@patch("builtins.print")
def test_compare_weather_providers_fetch_error(
    mock_print, mock_config_functions, mock_providers
):
    MockMeteostatProvider, _ = mock_providers
    MockMeteostatProvider.return_value.fetch_weather_data.side_effect = Exception(
        "Fetch error"
    )
    results = compare_weather_providers()
    assert "meteostat" not in results  # Should not be in results if error occurred
    # Check that the error message was printed
    printed_messages = [str(call) for call in mock_print.call_args_list]
    assert any("Fetch error" in msg for msg in printed_messages)


@patch("builtins.print")
def test_analyze_provider_differences_success(mock_print):
    df1 = pd.DataFrame(
        {
            "time": pd.to_datetime(["2023-01-01T00:00", "2023-01-01T01:00"]),
            "temperature_2m": [5.0, 5.5],
        }
    )
    df2 = pd.DataFrame(
        {
            "time": pd.to_datetime(["2023-01-01T00:00", "2023-01-01T01:00"]),
            "temperature_2m": [5.2, 5.7],
        }
    )
    results = {"ProviderA": df1, "ProviderB": df2}
    analyze_provider_differences(results, "temperature_2m")
    assert any(
        "Average difference:" in call.args[0] for call in mock_print.call_args_list
    )


@patch("builtins.print")
def test_analyze_provider_differences_less_than_two_providers(mock_print):
    results = {"ProviderA": pd.DataFrame()}
    analyze_provider_differences(results, "temperature_2m")
    assert any(
        "❌ Need at least 2 providers to analyze differences" in call.args[0]
        for call in mock_print.call_args_list
    )


@patch("builtins.print")
def test_analyze_provider_differences_no_common_time_points(mock_print):
    df1 = pd.DataFrame(
        {"time": pd.to_datetime(["2023-01-01T00:00"]), "temperature_2m": [5.0]}
    )
    df2 = pd.DataFrame(
        {"time": pd.to_datetime(["2023-01-02T00:00"]), "temperature_2m": [5.2]}
    )
    results = {"ProviderA": df1, "ProviderB": df2}
    analyze_provider_differences(results, "temperature_2m")
    assert any(
        "❌ No common time points found for temperature_2m" in call.args[0]
        for call in mock_print.call_args_list
    )


def test_get_provider_info_comparison():
    # Patch the actual provider classes to avoid real imports/instantiations
    with (
        patch("utilities.comparison.MeteostatProvider") as MockMeteostatProvider,
        patch(
            "utilities.comparison.OpenMeteoWeatherDataProvider"
        ) as MockOpenMeteoWeatherDataProvider,
    ):
        # Configure mock provider instances to have get_provider_info method
        mock_meteostat_instance = Mock()
        mock_meteostat_instance.get_provider_info.return_value = {
            "name": "Meteostat",
            "available": True,
        }
        MockMeteostatProvider.return_value = mock_meteostat_instance

        mock_open_meteo_instance = Mock()
        mock_open_meteo_instance.get_provider_info.return_value = {
            "name": "Open-Meteo",
            "available": True,
        }
        MockOpenMeteoWeatherDataProvider.return_value = mock_open_meteo_instance

        info = get_provider_info_comparison()
        assert "meteostat" in info
        assert "open_meteo" in info
        assert info["meteostat"]["name"] == "Meteostat"
        assert info["open_meteo"]["name"] == "Open-Meteo"


@patch(
    "utilities.comparison.MeteostatProvider",
    side_effect=ImportError("Meteostat not installed"),
)
def test_get_provider_info_comparison_error_handling(mock_meteostat_provider_class):
    # Only patch one provider to test error handling for a specific provider
    with patch(
        "utilities.comparison.OpenMeteoWeatherDataProvider"
    ) as MockOpenMeteoWeatherDataProvider:
        mock_open_meteo_instance = Mock()
        mock_open_meteo_instance.get_provider_info.return_value = {
            "name": "Open-Meteo",
            "available": True,
        }
        MockOpenMeteoWeatherDataProvider.return_value = mock_open_meteo_instance

        info = get_provider_info_comparison()
        assert "meteostat" in info
        assert info["meteostat"]["available"] is False
        assert "error" in info["meteostat"]
        assert "open_meteo" in info
        assert info["open_meteo"]["available"] is True

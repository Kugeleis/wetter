import os
import tempfile

import matplotlib.pyplot as plt
import pytest
import yaml
from box import Box

from utilities.configuration import (
    get_api_key,
    get_date_range,
    get_location_info,
    get_provider_parameters,
    load_config,
    setup_matplotlib_style,
    validate_config,
)


@pytest.fixture(scope="module")
def temp_config_file():
    # Create a temporary config file for tests
    config_content = """
location:
  latitude: 52.52
  longitude: 13.41
  name: Berlin
date_range:
  start_date: 2024-01-01
  end_date: 2024-01-07
weather_parameters:
  open_meteo:
    - temperature_2m
    - relative_humidity_2m
  openweathermap:
    - temp
api_keys:
  openweathermap: your_openweathermap_api_key
  weatherapi: test_weatherapi_key
visualization:
  figure_size:
    width: 10
    height: 5
"""
    # Create a temporary file that will be automatically cleaned up
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".yaml", delete=False, encoding="utf-8"
    ) as f:
        f.write(config_content)
        temp_path = f.name

    yield temp_path

    # Clean up the temporary file
    if os.path.exists(temp_path):
        os.remove(temp_path)


@pytest.fixture
def mock_config():
    return Box(
        {
            "location": {"latitude": 10.0, "longitude": 20.0, "name": "Test Location"},
            "date_range": {"start_date": "2023-01-01", "end_date": "2023-01-02"},
            "weather_parameters": {"test_provider": ["param1", "param2"]},
            "api_keys": {"test_provider": "test_key"},  # Removed placeholder key
            "visualization": {"figure_size": {"width": 8, "height": 4}},
        }
    )


@pytest.fixture
def mock_config_with_placeholder():
    return Box(
        {
            "location": {"latitude": 10.0, "longitude": 20.0, "name": "Test Location"},
            "date_range": {"start_date": "2023-01-01", "end_date": "2023-01-02"},
            "weather_parameters": {"test_provider": ["param1", "param2"]},
            "api_keys": {
                "test_provider": "test_key",
                "placeholder_provider": "your_key",
            },
            "visualization": {"figure_size": {"width": 8, "height": 4}},
        }
    )


def test_load_config_success(temp_config_file):
    config = load_config(temp_config_file)
    assert isinstance(config, Box)
    assert config.location.name == "Berlin"


def test_load_config_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_config("non_existent_config.yaml")


def test_load_config_malformed_yaml():
    malformed_content = "key: - value\n  another_key: value"
    # Use tempfile for malformed config test too
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".yaml", delete=False, encoding="utf-8"
    ) as f:
        f.write(malformed_content)
        malformed_path = f.name

    try:
        with pytest.raises(yaml.YAMLError):
            load_config(malformed_path)
    finally:
        # Always clean up the temporary file
        if os.path.exists(malformed_path):
            os.remove(malformed_path)


def test_get_provider_parameters_success(mock_config):
    params = get_provider_parameters(mock_config, "test_provider")
    assert params == ["param1", "param2"]


def test_get_provider_parameters_key_error(mock_config):
    with pytest.raises(
        KeyError, match="Provider 'non_existent' not found in configuration."
    ):
        get_provider_parameters(mock_config, "non_existent")


def test_get_location_info_success(mock_config):
    lat, lon, name = get_location_info(mock_config)
    assert lat == 10.0
    assert lon == 20.0
    assert name == "Test Location"


def test_get_location_info_key_error():
    with pytest.raises(
        KeyError, match="Location information missing from configuration"
    ):
        get_location_info(Box({}))


def test_get_date_range_success(mock_config):
    start, end = get_date_range(mock_config)
    assert start == "2023-01-01"
    assert end == "2023-01-02"


def test_get_date_range_key_error():
    with pytest.raises(
        KeyError, match="Date range information missing from configuration"
    ):
        get_date_range(Box({}))


def test_get_api_key_success(mock_config):
    api_key = get_api_key(mock_config, "test_provider")
    assert api_key == "test_key"


def test_get_api_key_placeholder(mock_config_with_placeholder):
    api_key = get_api_key(mock_config_with_placeholder, "placeholder_provider")
    assert api_key is None


def test_get_api_key_not_found(mock_config):
    api_key = get_api_key(mock_config, "non_existent_key")
    assert api_key is None


def test_setup_matplotlib_style_success(mock_config):
    setup_matplotlib_style(mock_config)
    assert plt.rcParams["figure.figsize"] == [8, 4]
    assert plt.rcParams["axes.grid"] is True


def test_setup_matplotlib_style_default_on_missing_config():
    setup_matplotlib_style(Box({}))  # Empty config should trigger defaults
    assert plt.rcParams["figure.figsize"] == [12, 6]
    assert plt.rcParams["axes.grid"] is True


def test_validate_config_no_issues(mock_config):
    issues = validate_config(mock_config)
    assert not issues["warnings"]
    assert not issues["errors"]


def test_validate_config_missing_sections():
    config = Box({"location": {"latitude": 0, "longitude": 0, "name": "Test"}})
    issues = validate_config(config)
    assert "Missing required section: date_range" in issues["errors"]
    assert "Missing required section: weather_parameters" in issues["errors"]


def test_validate_config_invalid_location():
    config = Box(
        {
            "location": {"latitude": 91.0, "longitude": 0.0, "name": "Test"},
            "date_range": {"start_date": "2023-01-01", "end_date": "2023-01-02"},
            "weather_parameters": {"test": []},
        }
    )
    issues = validate_config(config)
    assert "Invalid latitude: 91.0 (must be -90 to 90)" in issues["errors"]

    config = Box(
        {
            "location": {"latitude": 0.0, "longitude": 181.0, "name": "Test"},
            "date_range": {"start_date": "2023-01-01", "end_date": "2023-01-02"},
            "weather_parameters": {"test": []},
        }
    )
    issues = validate_config(config)
    assert "Invalid longitude: 181.0 (must be -180 to 180)" in issues["errors"]


def test_validate_config_placeholder_api_key():
    config = Box(
        {
            "location": {"latitude": 0, "longitude": 0, "name": "Test"},
            "date_range": {"start_date": "2023-01-01", "end_date": "2023-01-02"},
            "weather_parameters": {"test": []},
            "api_keys": {"test_provider": "your_api_key"},
        }
    )
    issues = validate_config(config)
    assert "API key for test_provider appears to be a placeholder" in issues["warnings"]

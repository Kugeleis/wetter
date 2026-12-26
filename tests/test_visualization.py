import matplotlib
import pandas as pd
import pytest

matplotlib.use("Agg")  # Use the Agg backend to prevent TclError
from unittest.mock import Mock, patch

import matplotlib.pyplot as plt
from box import Box

from utilities.plot_factory import (
    _get_parameter_color,
    create_plotter,
    get_available_plot_types,
    plot_weather_data,
)
from utilities.visualization import (
    create_summary_dashboard,
    plot_all_parameters,
    plot_comparison,
)


@pytest.fixture
def sample_dataframe():
    data = {
        "time": pd.to_datetime(
            ["2023-01-01T00:00", "2023-01-01T01:00", "2023-01-01T02:00"]
        ),
        "temperature_2m": [10.0, 11.0, 10.5],
        "relative_humidity_2m": [80.0, 79.0, 81.0],
        "wind_speed_10m": [5.0, 6.0, 5.5],
        "precipitation": [0.0, 0.1, 0.0],
    }
    return pd.DataFrame(data)


@pytest.fixture
def mock_config():
    return Box(
        {
            "visualization": {
                "figure_size": {"width": 10, "height": 5},
                "colors": {
                    "temperature": "#FF0000",
                    "humidity": "#00FF00",
                    "wind_speed": "#0000FF",
                    "precipitation": "#FFFF00",
                },
            }
        }
    )


@patch("matplotlib.pyplot.show")
@patch("matplotlib.pyplot.figure")
@patch("matplotlib.pyplot.gca")
def test_plot_weather_data(
    mock_gca, mock_figure, mock_show, sample_dataframe, mock_config
):
    # Mock the figure and axes objects
    mock_fig_instance = Mock()
    mock_ax_instance = Mock()
    mock_figure.return_value = mock_fig_instance
    mock_gca.return_value = mock_ax_instance

    # Mock spines
    mock_spines = {"top": Mock(), "right": Mock()}
    mock_ax_instance.spines = mock_spines
    mock_ax_instance.get_xticklabels.return_value = [Mock()]
    mock_ax_instance.get_xticks.return_value = [Mock()]

    # Test default line plot
    plot_weather_data(
        sample_dataframe, "temperature_2m", "Temperature Plot", "Temp (°C)", mock_config
    )

    # Verify that figure was called with the right size (allow multiple calls)
    mock_figure.assert_any_call(figsize=(10, 5))
    mock_show.assert_called_with()
    mock_ax_instance.spines["top"].set_visible.assert_called_with(False)
    mock_ax_instance.spines["right"].set_visible.assert_called_with(False)

    # Test with different plot types
    for plot_type in ["scatter", "bar", "area", "step"]:
        mock_show.reset_mock()
        plot_weather_data(
            sample_dataframe,
            "temperature_2m",
            "Test Plot",
            "Temp (°C)",
            plot_type=plot_type,
        )
        mock_show.assert_called_with()

    # Test with column not found
    with patch("builtins.print") as mock_print:
        plot_weather_data(sample_dataframe, "non_existent_column", "Title", "Label")
        # Check that warning message was printed (it prints two messages)
        assert mock_print.call_count == 2
        mock_print.assert_any_call(
            "⚠️  Warning: Column 'non_existent_column' not found in DataFrame"
        )
        mock_print.assert_any_call(
            "Available columns: ['temperature_2m', 'relative_humidity_2m', 'wind_speed_10m', 'precipitation']"
        )  # Test with invalid plot type
        with patch("builtins.print") as mock_print:
            plot_weather_data(
                sample_dataframe,
                "temperature_2m",
                "Title",
                "Label",
                plot_type="invalid",
            )
            # Error message now includes pandas plot types, so just check the key parts
            print_calls = [str(call) for call in mock_print.call_args_list]
            error_message = print_calls[-1] if print_calls else ""
            assert "Unsupported plot type 'invalid'" in error_message
            assert "Available types:" in error_message
            assert "line, scatter, bar" in error_message


@patch("matplotlib.pyplot.show")
def test_plot_all_parameters(mock_show, sample_dataframe, mock_config):
    with patch("matplotlib.pyplot.subplots") as mock_subplots:
        mock_subplots.return_value = (
            plt.figure(),
            [plt.gca(), plt.gca(), plt.gca(), plt.gca()],
        )  # Mock figure and axes
        plot_all_parameters(sample_dataframe, "All Parameters", mock_config)
        mock_subplots.assert_called_once()
        mock_show.assert_called_once()

    # Test with no numerical columns
    empty_df = pd.DataFrame({"time": pd.to_datetime(["2023-01-01"])})
    with patch("builtins.print") as mock_print:
        plot_all_parameters(empty_df, "Empty")
        mock_print.assert_called_with("No numerical columns found for plotting")


@patch("matplotlib.pyplot.show")
def test_plot_comparison(mock_show, sample_dataframe, mock_config):
    providers_data = {
        "ProviderA": sample_dataframe,
        "ProviderB": sample_dataframe.copy(),
    }
    with (
        patch("matplotlib.pyplot.figure") as mock_figure,
        patch("matplotlib.pyplot.plot") as mock_plot,
    ):
        plot_comparison(providers_data, "temperature_2m", mock_config)
        mock_figure.assert_called_once()
        assert mock_plot.call_count == 2  # Called for each provider
        mock_show.assert_called_once()

    # Test with less than 2 providers
    with patch("builtins.print") as mock_print:
        plot_comparison({"ProviderA": sample_dataframe}, "temperature_2m")
        mock_print.assert_called_with("⚠️  Need at least 2 providers to compare")

    # Test with parameter not found in enough datasets
    with patch("builtins.print") as mock_print:
        plot_comparison(
            {
                "ProviderA": sample_dataframe,
                "ProviderB": pd.DataFrame({"time": [], "other_param": []}),
            },
            "temperature_2m",
        )
        mock_print.assert_called_with(
            "⚠️  Parameter 'temperature_2m' not found in enough datasets for comparison"
        )


@patch("matplotlib.pyplot.show")
def test_create_summary_dashboard(mock_show, sample_dataframe, mock_config):
    with patch("matplotlib.pyplot.subplots") as mock_subplots:
        mock_subplots.return_value = (
            plt.figure(),
            [plt.gca(), plt.gca(), plt.gca(), plt.gca()],
        )  # Mock figure and axes
        create_summary_dashboard(sample_dataframe, "Test Provider", mock_config)
        mock_subplots.assert_called_once()
        mock_show.assert_called_once()

    # Test with no recognizable parameters
    empty_df = pd.DataFrame(
        {"time": pd.to_datetime(["2023-01-01"]), "unknown_param": [1]}
    )
    with patch("builtins.print") as mock_print:
        create_summary_dashboard(empty_df, "Test Provider")
        mock_print.assert_called_with(
            "No recognizable weather parameters found in Test Provider data"
        )


def test_get_parameter_color(mock_config):
    # Test with config colors
    assert _get_parameter_color("temperature_2m", mock_config) == "#FF0000"
    assert _get_parameter_color("relative_humidity_2m", mock_config) == "#00FF00"
    assert _get_parameter_color("wind_speed_10m", mock_config) == "#0000FF"
    assert _get_parameter_color("precipitation", mock_config) == "#FFFF00"

    # Test with default colors (no config)
    assert _get_parameter_color("temperature_2m", None) == "#FF6B6B"
    assert _get_parameter_color("relative_humidity_2m", None) == "#4ECDC4"
    assert _get_parameter_color("wind_speed_10m", None) == "#45B7D1"
    assert _get_parameter_color("precipitation", None) == "#96CEB4"
    assert _get_parameter_color("pressure", None) == "#FECA57"
    assert _get_parameter_color("unknown_param", None) == "#1f77b4"

    # Test with config but no specific color for parameter
    config_no_colors = Box(
        {"visualization": {"figure_size": {"width": 10, "height": 5}}}
    )
    assert _get_parameter_color("temperature_2m", config_no_colors) == "#FF6B6B"


# Factory Pattern Tests
def test_get_available_plot_types():
    """Test that get_available_plot_types returns expected plot types."""
    available_types = get_available_plot_types()
    expected_matplotlib_types = [
        "line",
        "scatter",
        "bar",
        "area",
        "step",
        "box",
        "histogram",
    ]
    expected_pandas_types = [
        "pandas",
        "pandas_line",
        "pandas_bar",
        "pandas_barh",
        "pandas_hist",
        "pandas_box",
        "pandas_kde",
        "pandas_density",
        "pandas_area",
        "pandas_pie",
        "pandas_scatter",
        "pandas_hexbin",
    ]
    expected_types = expected_matplotlib_types + expected_pandas_types
    assert set(available_types) == set(expected_types)
    assert len(available_types) == 19  # 7 matplotlib + 12 pandas types
    assert len(available_types) == len(expected_types)


def test_create_plotter():
    """Test the factory function for creating plotters."""
    # Test valid plot types
    for plot_type in ["line", "scatter", "bar", "area", "step", "box", "histogram"]:
        plotter = create_plotter(plot_type)
        assert hasattr(plotter, "plot")
        assert callable(plotter.plot)

    # Test case insensitivity
    plotter = create_plotter("LINE")
    assert plotter is not None

    # Test invalid plot type
    with pytest.raises(ValueError) as excinfo:
        create_plotter("invalid_type")
    assert "Unsupported plot type 'invalid_type'" in str(excinfo.value)
    assert "Available types:" in str(excinfo.value)


@patch("matplotlib.pyplot.show")
@patch("matplotlib.pyplot.figure")
def test_plotter_classes(mock_figure, mock_show, sample_dataframe):
    """Test individual plotter classes."""

    # Test that each plotter can be instantiated and called
    plot_types = ["line", "scatter", "bar", "area", "step"]

    for plot_type in plot_types:
        plotter = create_plotter(plot_type)

        # Mock the plotting calls
        with (
            patch("matplotlib.pyplot.plot") as mock_plot,
            patch("matplotlib.pyplot.scatter") as mock_scatter,
            patch("matplotlib.pyplot.bar") as mock_bar,
            patch("matplotlib.pyplot.fill_between") as mock_fill,
            patch("matplotlib.pyplot.step") as mock_step,
            patch("matplotlib.pyplot.xlabel"),
            patch("matplotlib.pyplot.ylabel"),
            patch("matplotlib.pyplot.title"),
            patch("matplotlib.pyplot.grid"),
            patch("matplotlib.pyplot.xticks"),
            patch("matplotlib.pyplot.tight_layout"),
            patch("matplotlib.pyplot.gca"),
        ):
            plotter.plot(
                sample_dataframe,
                "temperature_2m",
                "Test Title",
                "Test Y Label",
                (10, 6),
                "#FF0000",
            )

            mock_figure.assert_called_with(figsize=(10, 6))

            # Verify the correct plotting function was called
            if plot_type == "line":
                mock_plot.assert_called_once()
            elif plot_type == "scatter":
                mock_scatter.assert_called_once()
            elif plot_type == "bar":
                mock_bar.assert_called_once()
            elif plot_type == "area":
                mock_fill.assert_called_once()
                mock_plot.assert_called_once()
            elif plot_type == "step":
                mock_step.assert_called_once()

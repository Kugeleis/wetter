import marimo
from box.box import Box

__generated_with = "0.26.1"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Weather Provider Comparison

    This notebook demonstrates how to compare data from multiple weather providers using our unified weather data abstraction.

    ## Available Providers

    | Provider | API Key | Package | Data Type | Coverage |
    |----------|---------|---------|-----------|----------|
    | **Open-Meteo** | ❌ No | ❌ No | Historical + Forecast | Global |
    | **Meteostat** | ❌ No | ✅ meteostat | Historical | Global (stations) |
    | **OpenWeatherMap** | ✅ Yes | ❌ No | All types | Global |
    | **Tomorrow.io** | ✅ Yes | ❌ No | All types | Global |
    | **WeatherAPI.com** | ✅ Yes | ❌ No | All types | Global |

    ## Benefits of Provider Comparison

    - **Data Validation** - Cross-verify measurements from multiple sources
    - **Data Quality Assessment** - Identify outliers and inconsistencies
    - **Coverage Optimization** - Choose the best provider for your location/time period
    - **Redundancy** - Fallback options if one provider fails
    - **Cost Optimization** - Balance free vs. paid services
    """)


@app.cell
def _():
    # Import necessary libraries
    import matplotlib.pyplot as plt

    from utilities.analysis import compare_providers
    from utilities.configuration import (
        get_date_range,
        get_location_info,
        get_provider_parameters,
        load_config,
        setup_matplotlib_style,
    )
    from utilities.plot_factory import (
        get_available_plot_types,
        plot_weather_data,
        plot_weather_data_comparison,
    )
    from utilities.providers import (
        MeteostatProvider,
        OpenMeteoWeatherDataProvider,
    )

    config: Box = load_config()
    setup_matplotlib_style(config)
    latitude, longitude, _location_name = get_location_info(config)
    start_date, end_date = get_date_range(config)
    parameters: list[str] = get_provider_parameters(config, "open_meteo")

    # Show available plot types for comparison visualizations
    print(
        f"📊 Available plot types for enhanced comparison: {', '.join(get_available_plot_types())}"
    )
    return (
        MeteostatProvider,
        OpenMeteoWeatherDataProvider,
        compare_providers,
        end_date,
        latitude,
        longitude,
        parameters,
        plot_weather_data,
        plot_weather_data_comparison,
        plt,
        start_date,
    )


@app.cell
def _(
    MeteostatProvider,
    OpenMeteoWeatherDataProvider,
    end_date,
    latitude,
    longitude,
    parameters,
    start_date,
):
    # Compare Weather Providers
    print("🔍 Comparing weather data from multiple providers...")
    providers = [("Open-Meteo", OpenMeteoWeatherDataProvider())]
    # Initialize providers (only those that don't require API keys)
    try:
        providers.append(("Meteostat", MeteostatProvider()))
    except (ImportError, RuntimeError) as error:
        print(f"⚠️ Meteostat not available: {error}")
    # Try to add Meteostat if available
    print(f"🚀 Initialized {len(providers)} providers for comparison")
    provider_data = {}
    for _name, provider in providers:
        try:
            print(f"🔄 Fetching data from {_name}...")
            raw_data = provider.fetch_weather_data(
                latitude=latitude,
                longitude=longitude,
                start_date=start_date,
                end_date=end_date,
                hourly_params=parameters,
            )
            _df = provider.process_weather_data(raw_data, parameters)
            # Fetch data from all providers
            provider_data[_name] = _df
            print(f"✅ {_name}: {len(_df)} records fetched")
        except Exception as e:  # noqa: BLE001
            error_msg = f"{_name} error: {e}"
            print(error_msg)
    print(
        f"\n📊 Successfully collected data from {len(provider_data)} providers"
    )  # Fetch raw data  # Process data
    return (provider_data,)


@app.cell
def _(compare_providers, plt, provider_data):
    # Analyze and Compare Provider Data
    if len(provider_data) >= 1:
        print("📈 Generating comparison analysis...")
        compare_providers(provider_data)
        if len(provider_data) > 1:  # Use the comparison utility
            plt.figure(figsize=(15, 8))
            for i, (_name, _df) in enumerate(provider_data.items()):
                if (
                    "temperature_2m" in _df.columns and len(_df) > 0
                ):  # Create side-by-side temperature comparison plot
                    plt.subplot(2, 2, i + 1)
                    plt.plot(
                        _df["time"], _df["temperature_2m"], label=_name, linewidth=2
                    )
                    plt.title(f"Temperature - {_name}")
                    plt.xlabel("Time")
                    plt.ylabel("Temperature (°C)")
                    plt.grid(True, alpha=0.3)
                    plt.xticks(rotation=45)
            plt.tight_layout()
            plt.show()
            plt.figure(figsize=(14, 6))
            for _name, _df in provider_data.items():
                if "temperature_2m" in _df.columns and len(_df) > 0:
                    plt.plot(
                        _df["time"],
                        _df["temperature_2m"],
                        label=_name,
                        linewidth=2,
                        alpha=0.8,
                    )
            plt.title("Temperature Comparison - All Providers")
            plt.xlabel("Time")
            plt.ylabel("Temperature (°C)")
            plt.legend()  # Create overlay comparison
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.show()
        print("✅ Comparison analysis complete!")
    else:
        print(
            "❌ No data available for comparison. Please run the previous cell first."
        )


@app.cell
def _(plot_weather_data, plot_weather_data_comparison, provider_data):
    # Enhanced Visualization with Factory Pattern
    if len(provider_data) >= 1:
        print("🎨 Creating enhanced visualizations using the factory pattern...\n")

        # Get the first available dataset for individual plot type demonstration
        first_provider_name, first_df = next(iter(provider_data.items()))

        print(f"🔍 Demonstrating different plot types with {first_provider_name} data:")

        # Temperature analysis with different plot types
        if "temperature_2m" in first_df.columns:
            print("   📈 Temperature visualizations:")

            # Line plot (traditional)
            plot_weather_data(
                first_df,
                column="temperature_2m",
                title=f"Temperature Trend - {first_provider_name} (Line Plot)",
                y_label="Temperature (°C)",
                plot_type="line",
            )

            # Scatter plot (data points)
            plot_weather_data(
                first_df,
                column="temperature_2m",
                title=f"Temperature Data Points - {first_provider_name} (Scatter Plot)",
                y_label="Temperature (°C)",
                plot_type="scatter",
            )

            # Area plot (filled visualization)
            plot_weather_data(
                first_df,
                column="temperature_2m",
                title=f"Temperature Distribution - {first_provider_name} (Area Plot)",
                y_label="Temperature (°C)",
                plot_type="area",
            )

            # Statistical analysis
            print("   📊 Statistical analysis:")

            # Histogram for distribution
            plot_weather_data(
                first_df,
                column="temperature_2m",
                title=f"Temperature Distribution - {first_provider_name} (Histogram)",
                y_label="Frequency",
                plot_type="histogram",
            )

            # Box plot for patterns
            plot_weather_data(
                first_df,
                column="temperature_2m",
                title=f"Temperature Patterns by Hour - {first_provider_name} (Box Plot)",
                y_label="Temperature (°C)",
                plot_type="box",
            )

        # Multi-plot comparison for temperature
        if "temperature_2m" in first_df.columns:
            print("   🔄 Multi-type comparison for temperature:")
            plot_weather_data_comparison(
                first_df,
                column="temperature_2m",
                title=f"Temperature Analysis Comparison - {first_provider_name}",
                y_label="Temperature (°C)",
                plot_types=["line", "scatter", "area", "step"],
            )

        # If we have humidity data, demonstrate with that too
        if "relative_humidity_2m" in first_df.columns:
            print("   💧 Humidity visualization comparison:")
            plot_weather_data_comparison(
                first_df,
                column="relative_humidity_2m",
                title=f"Humidity Analysis - {first_provider_name}",
                y_label="Relative Humidity (%)",
                plot_types=["line", "bar", "area"],
            )

        print("\n✅ Enhanced visualization demonstration complete!")
        print(
            "💡 The factory pattern allows for easy switching between plot types while maintaining"
        )
        print(
            "   consistent styling and configuration support across all visualizations."
        )


if __name__ == "__main__":
    app.run()

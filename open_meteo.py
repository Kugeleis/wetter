import marimo

__generated_with = "0.26.1"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Open-Meteo Weather Data Provider

    This notebook demonstrates how to use the **Open-Meteo** weather API for fetching and analyzing weather data.

    ## About Open-Meteo

    - ✅ **Free to use** - No API key required
    - ✅ **High-quality data** - Meteorological forecasts and historical data
    - ✅ **Global coverage** - Weather data for locations worldwide
    - ✅ **Multiple variables** - Temperature, humidity, precipitation, wind, and more
    - ✅ **Real-time and historical** - Both current forecasts and past weather data

    **Website**: https://open-meteo.com/

    ## Features
    - No registration required
    - High-resolution weather models
    - Hourly and daily data
    - Multiple weather parameters
    - JSON API responses
    """)


@app.cell
def _():
    # Import required libraries and load configuration
    import sys
    from pathlib import Path

    # Add utilities to path
    sys.path.append(str(Path.cwd()))

    from utilities.analysis import display_data_info
    from utilities.configuration import (
        get_date_range,
        get_location_info,
        get_provider_parameters,
        load_config,
        setup_matplotlib_style,
    )
    from utilities.providers.open_meteo import OpenMeteoWeatherDataProvider
    from utilities.visualization import plot_all_parameters

    # Load configuration
    config = load_config()
    setup_matplotlib_style(config)

    # Extract configuration values
    latitude, longitude, location_name = get_location_info(config)
    start_date, end_date = get_date_range(config)
    parameters = get_provider_parameters(config, "open_meteo")

    print("🌤️ Open-Meteo Weather Data Provider")
    print(f"📍 Location: {location_name}")
    print(f"📅 Date range: {start_date} to {end_date}")
    print(f"📊 Parameters: {parameters}")
    print(
        f"🎨 Using figure size: {config.visualization.figure_size.width}x{config.visualization.figure_size.height}"
    )
    return (
        OpenMeteoWeatherDataProvider,
        display_data_info,
        end_date,
        latitude,
        location_name,
        longitude,
        parameters,
        plot_all_parameters,
        start_date,
    )


@app.cell
def _(
    OpenMeteoWeatherDataProvider,
    display_data_info,
    end_date,
    latitude,
    location_name,
    longitude,
    parameters,
    start_date,
):
    # Create Open-Meteo provider and fetch data using configuration
    provider = OpenMeteoWeatherDataProvider()

    weather_df = None
    print("🔄 Fetching weather data from Open-Meteo API...")

    try:
        # Use configuration values for the API call
        raw_data = provider.fetch_weather_data(
            latitude=latitude,
            longitude=longitude,
            start_date=start_date,
            end_date=end_date,
            hourly_params=parameters,
        )

        # Process the data
        weather_df = provider.process_weather_data(raw_data, parameters)

        print(f"✅ Successfully fetched {len(weather_df)} hours of weather data")
        print(f"📊 Available columns: {weather_df.columns.tolist()}")

        # Display basic information about the data
        display_data_info(weather_df, f"Open-Meteo Data for {location_name}")

    except Exception as e:  # noqa: BLE001
        print(f"❌ Error fetching data: {e}")
        print("Please check your internet connection and try again.")
    return (weather_df,)


@app.cell
def _(plot_all_parameters, weather_df):
    # Generate visualizations
    print("📊 Generating weather plots...")

    if weather_df is None:
        print("❌ No data available. Please check the previous cell output.")
    else:
        try:
            # Plot all available parameters
            plot_all_parameters(weather_df, "Open-Meteo")

            print("✅ All visualizations generated successfully!")

        except Exception as e:  # noqa: BLE001
            print(f"❌ Error generating plots: {e}")


if __name__ == "__main__":
    app.run()

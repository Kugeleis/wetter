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
    # OpenWeatherMap Weather Data Provider

    This notebook demonstrates how to use the **OpenWeatherMap** API for fetching weather data including current conditions, forecasts, and historical data.

    ## About OpenWeatherMap

    - ⚠️ **API key required** - Free tier available (60 calls/minute)
    - ✅ **Current & forecast data** - Real-time and future weather
    - ✅ **Historical data** - Access to past weather records
    - ✅ **Global coverage** - Weather data worldwide
    - ✅ **Comprehensive data** - Temperature, humidity, wind, pressure, and more

    **Website**: https://openweathermap.org/
    **API Documentation**: https://openweathermap.org/api

    ## Setup Required

    1. **Register** at https://openweathermap.org/api
    2. **Get your free API key** from the dashboard
    3. **Update the API key** in the configuration below

    ### Free Tier Limits
    - 60 calls per minute
    - 1,000 calls per day
    - Current weather, 5-day forecast, and basic historical data
    """)


@app.cell
def _():
    # Import required libraries and load configuration
    from utilities.analysis import display_data_info
    from utilities.configuration import (
        get_api_key,
        get_date_range,
        get_location_info,
        get_provider_parameters,
        load_config,
        setup_matplotlib_style,
    )
    from utilities.providers import OpenWeatherMapProvider
    from utilities.visualization import plot_all_parameters

    _config = load_config()
    setup_matplotlib_style(_config)
    latitude, longitude, _location_name = get_location_info(_config)
    start_date, end_date = get_date_range(_config)
    parameters = get_provider_parameters(_config, "openweathermap")
    API_KEY = get_api_key(_config, "openweathermap")

    print("✅ All imports successful!")
    print(f"📍 Using location: {_location_name}")
    print(f"📅 Date range: {start_date} to {end_date}")
    print(f"📊 Parameters: {parameters}")
    if API_KEY is None:
        print("Please configure openweathermap in weather_config.yaml")
    else:
        print("API key configured")
    return (
        API_KEY,
        OpenWeatherMapProvider,
        display_data_info,
        end_date,
        latitude,
        longitude,
        parameters,
        plot_all_parameters,
        start_date,
    )


@app.cell
def _(
    API_KEY,
    OpenWeatherMapProvider,
    display_data_info,
    end_date,
    latitude,
    longitude,
    parameters,
    start_date,
):
    # Initialize OpenWeatherMap Weather Provider
    weather_df = None
    print("🌍 Initializing OpenWeatherMap Weather Provider...")
    try:
        # Check if API key is configured
        if API_KEY is None:
            raise ValueError(
                "API key not configured. Please update the API_KEY variable."
            )

        # Create the provider instance
        provider = OpenWeatherMapProvider(api_key=API_KEY)
        print("✅ OpenWeatherMap provider initialized successfully")

        # Fetch weather data
        print("🔄 Fetching weather data from OpenWeatherMap...")
        raw_data = provider.fetch_weather_data(
            latitude=latitude,
            longitude=longitude,
            start_date=start_date,
            end_date=end_date,
            hourly_params=parameters,
        )
        print("✅ Raw data fetched successfully")

        # Process the data
        print("🔄 Processing weather data...")
        weather_df = provider.process_weather_data(raw_data, parameters)
        print("✅ Data processed successfully")

        # Display data information
        display_data_info(weather_df, "OpenWeatherMap")
    except Exception as e:  # noqa: BLE001
        error_msg = f"OpenWeatherMap error: {e}"
        print(error_msg)
    return (weather_df,)


@app.cell
def _(plot_all_parameters, weather_df):
    # Generate visualizations
    print("📊 Generating OpenWeatherMap data plots...")

    if weather_df is None:
        print(
            "❌ No data available. Configure an API key and check the previous cell output."
        )
    else:
        try:
            # Plot all available parameters
            plot_all_parameters(weather_df, "OpenWeatherMap")

            print("✅ All visualizations generated successfully!")

        except Exception as e:  # noqa: BLE001
            print(f"❌ Error generating plots: {e}")


if __name__ == "__main__":
    app.run()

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
    # Weather Data Providers - Complete Guide

    Welcome to the **Weather Data Providers** collection! This is your central hub for accessing weather data from multiple APIs using a unified interface.

    ## 🌤️ Available Notebooks

    ### Individual Provider Notebooks

    1. **[Open-Meteo](./open_meteo.py)**
       - ✅ No API key required
       - ✅ Global coverage
       - ✅ Historical + forecast data
       - Perfect for: Getting started, free usage

    2. **[Meteostat](./meteostat_notebook.py)**
       - ✅ No API key required
       - ✅ Weather station data
       - ✅ Historical focus
       - Perfect for: Historical analysis, academic research

    3. **[OpenWeatherMap](./openweathermap.py)**
       - ⚠️ API key required (free tier available)
       - ✅ Comprehensive data
       - ✅ Current + forecast + historical
       - Perfect for: Production applications, detailed forecasts

    4. **[Provider Comparison](./provider_comparison.py)** / **[Minimal Comparison](./provider_comparison_notebook.py)**
       - Compare multiple providers side-by-side
       - Data validation and quality assessment
       - Perfect for: Research, data verification

    ## 🚀 Quick Start Guide

    ### For Beginners
    Start with **Open-Meteo** - no setup required, just run the notebook!

    ### For Developers
    Try **OpenWeatherMap** for production-ready applications with comprehensive data.

    ### For Researchers
    Use **Meteostat** for historical weather station data and academic research.

    ### For Data Scientists
    Use **Provider Comparison** to validate data quality across multiple sources.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🏗️ Architecture Overview

    Our weather data system uses a **unified abstraction** that allows you to switch between different weather APIs seamlessly.

    ### Key Components

    ```
    Weather Data Providers System
    ├── utilities/
    │   ├── core.py                   # Core WeatherDataProvider abstraction
    │   ├── providers/                # Weather provider implementations
    │   ├── configuration.py          # Configuration loading and helpers
    │   ├── analysis.py               # Analysis and comparison utilities
    │   ├── visualization.py          # Plotting utilities
    │   └── plot_factory.py           # Plot factory pattern
    ├── Individual Provider Notebooks/
    │   ├── open_meteo.py
    │   ├── meteostat_notebook.py
    │   ├── openweathermap.py
    │   ├── provider_comparison.py
    │   └── provider_comparison_notebook.py
    └── weather_providers_index.py    # This file
    ```

    ### Benefits

    - **Consistent Interface**: All providers use the same methods
    - **Easy Switching**: Change providers with minimal code changes
    - **Standardized Output**: All data in the same pandas DataFrame format
    - **Error Handling**: Uniform error handling across all providers
    - **Extensible**: Easy to add new weather APIs
    """)


@app.cell
def _():
    # Import required libraries and configuration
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
    from utilities.providers import OpenMeteoWeatherDataProvider

    # Load configuration
    config = load_config()

    print("✅ Configuration loaded successfully!")
    print(f"📍 Location: {config.location.name}")
    print(
        f"📅 Date range: {config.date_range.start_date} to {config.date_range.end_date}"
    )
    print(f"⚙️ Available providers: {list(config.weather_parameters.keys())}")

    # Set up matplotlib with config preferences
    setup_matplotlib_style(config)
    return (
        OpenMeteoWeatherDataProvider,
        config,
        display_data_info,
        get_date_range,
        get_location_info,
        get_provider_parameters,
    )


@app.cell
def _(config, get_date_range, get_location_info, get_provider_parameters):
    # Extract configuration values for easy access
    latitude, longitude, location_name = get_location_info(config)
    start_date, end_date = get_date_range(config)

    print("Configuration Details:")
    print(f"  📍 Location: {location_name} ({latitude}, {longitude})")
    print(f"  📅 Date Range: {start_date} to {end_date}")
    print(
        f"  🎨 Figure Size: {config.visualization.figure_size.width}x{config.visualization.figure_size.height}"
    )
    print(f"  🔧 Auto Plot: {config.display.auto_plot}")

    # Show available parameters for each provider
    print("\n📊 Available Parameters by Provider:")
    for provider_name in config.weather_parameters:
        params = get_provider_parameters(config, provider_name)
        print(
            f"  {provider_name}: {params[:3]}..."
            if len(params) > 3
            else f"  {provider_name}: {params}"
        )
    return end_date, latitude, location_name, longitude, start_date


@app.cell
def _(
    OpenMeteoWeatherDataProvider,
    config,
    display_data_info,
    end_date,
    get_provider_parameters,
    latitude,
    location_name,
    longitude,
    start_date,
):
    # Example: Create and test a provider using configuration
    print("🧪 Testing Open-Meteo Provider with Configuration")

    # Create provider
    provider = OpenMeteoWeatherDataProvider()

    # Get parameters from config
    parameters = get_provider_parameters(config, "open_meteo")
    print(f"Using parameters from config: {parameters}")

    try:
        # Fetch weather data using config values
        raw_data = provider.fetch_weather_data(
            latitude=latitude,
            longitude=longitude,
            start_date=start_date,
            end_date=end_date,
            hourly_params=parameters[:4],  # Use first 4 parameters for demo
        )

        # Process the data
        df = provider.process_weather_data(raw_data, parameters[:4])

        print(f"✅ Successfully fetched {len(df)} hours of data for {location_name}")
        print(f"📊 Data columns: {df.columns.tolist()}")

        # Display basic info
        display_data_info(df, "Open-Meteo Provider (Config-driven)")

    except Exception as e:  # noqa: BLE001
        print(f"❌ Error testing provider: {e}")
        print("This may be due to network issues or API limitations")


if __name__ == "__main__":
    app.run()

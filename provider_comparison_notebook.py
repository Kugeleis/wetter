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

    Compare weather data from the configured providers using the modular utility package.
    """)


@app.cell
def _():
    from utilities.analysis import compare_providers
    from utilities.configuration import (
        get_date_range,
        get_location_info,
        get_provider_parameters,
        load_config,
        setup_matplotlib_style,
    )
    from utilities.providers import MeteostatProvider, OpenMeteoWeatherDataProvider

    config: Box = load_config()
    setup_matplotlib_style(config)
    latitude, longitude, location_name = get_location_info(config)
    start_date, end_date = get_date_range(config)

    print(f"Location: {location_name}")
    print(f"Date range: {start_date} to {end_date}")
    return (
        MeteostatProvider,
        OpenMeteoWeatherDataProvider,
        compare_providers,
        config,
        end_date,
        get_provider_parameters,
        latitude,
        longitude,
        start_date,
    )


@app.cell
def _(
    MeteostatProvider,
    OpenMeteoWeatherDataProvider,
    config,
    end_date,
    get_provider_parameters,
    latitude,
    longitude,
    start_date,
):
    parameters = get_provider_parameters(config, "open_meteo")
    provider_data = {}

    providers = [("Open-Meteo", OpenMeteoWeatherDataProvider())]
    try:
        providers.append(("Meteostat", MeteostatProvider()))
    except (ImportError, RuntimeError) as error:
        print(f"Meteostat unavailable: {error}")

    for name, provider in providers:
        try:
            raw_data = provider.fetch_weather_data(
                latitude=latitude,
                longitude=longitude,
                start_date=start_date,
                end_date=end_date,
                hourly_params=parameters,
            )
            provider_data[name] = provider.process_weather_data(raw_data, parameters)
        except Exception as error:  # noqa: BLE001
            print(f"{name}: {error}")
    return (provider_data,)


@app.cell
def _(compare_providers, provider_data):
    if len(provider_data) >= 2:
        compare_providers(provider_data)
    else:
        print("At least two provider datasets are required for comparison")


if __name__ == "__main__":
    app.run()

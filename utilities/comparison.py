"""
Weather provider comparison utilities.

This module provides functions for comparing data from multiple weather providers,
enabling users to evaluate different data sources for accuracy and completeness.
"""

from typing import Any

import pandas as pd

from .configuration import (
    get_date_range,
    get_location_info,
    get_provider_parameters,
    load_config,
)
from .providers import MeteostatProvider, OpenMeteoWeatherDataProvider


def compare_weather_providers(
    config: Any = None, providers_to_compare: list[str] | None = None
) -> dict[str, pd.DataFrame]:
    """
    Compare weather data from multiple providers using configuration settings.

    Args:
        config: Configuration object. If None, will load from config file.
        providers_to_compare: List of provider names to compare.
                              Defaults to ["meteostat", "open_meteo"]

    Returns:
        Dictionary with provider names as keys and DataFrames as values
    """
    if config is None:
        config = load_config()

    if providers_to_compare is None:
        providers_to_compare = ["meteostat", "open_meteo"]

    # Get configuration values
    latitude, longitude, location_name = get_location_info(config)
    start_date, end_date = get_date_range(config)

    # Map provider names to classes
    provider_classes = {
        "meteostat": MeteostatProvider,
        "open_meteo": OpenMeteoWeatherDataProvider,
    }

    # Common parameters for comparison
    common_params = [
        "temperature_2m",
        "relative_humidity_2m",
        "wind_speed_10m",
        "precipitation",
    ]

    results = {}

    print(f"📍 Comparing providers for {location_name}")
    print(f"📅 Date range: {start_date} to {end_date}")
    print(f"📊 Parameters: {common_params}")
    print()

    for provider_name in providers_to_compare:
        if provider_name not in provider_classes:
            print(f"❌ Unknown provider: {provider_name}")
            continue

        try:
            print(f"🔄 Fetching data from {provider_name.title()}...")

            # Get provider-specific parameters if available
            try:
                params = get_provider_parameters(config, provider_name)
                # Use intersection of common params and provider-specific params
                params = (
                    [p for p in common_params if p in params]
                    if params
                    else common_params
                )
            except KeyError, AttributeError:
                params = common_params

            # Initialize provider
            provider_class = provider_classes[provider_name]
            provider = provider_class()

            # Fetch and process data
            raw_data = provider.fetch_weather_data(
                latitude, longitude, start_date, end_date, params
            )
            df = provider.process_weather_data(raw_data, params)

            results[provider_name] = df
            print(f"✅ {provider_name.title()}: {len(df)} records")

        except Exception as e:  # noqa: BLE001
            print(f"❌ {provider_name.title()}: {e}")

    # Display comparison summary
    if len(results) >= 2:
        print("\n📊 Comparison Summary:")
        print("-" * 50)

        for param in common_params:
            param_data = {}
            for name, df in results.items():
                if param in df.columns and len(df) > 0:
                    values = df[param].dropna()
                    if len(values) > 0:
                        param_data[name] = {
                            "mean": values.mean(),
                            "min": values.min(),
                            "max": values.max(),
                            "count": len(values),
                        }

            if len(param_data) >= 2:
                print(f"\n{param}:")
                for provider, stats in param_data.items():
                    print(
                        f"  {provider.title()}: avg={stats['mean']:.1f}, "
                        f"min={stats['min']:.1f}, max={stats['max']:.1f}, "
                        f"records={stats['count']}"
                    )

    return results


def analyze_provider_differences(
    results: dict[str, pd.DataFrame], parameter: str = "temperature_2m"
) -> None:
    """
    Analyze differences between providers for a specific parameter.

    Args:
        results: Dictionary of provider results from compare_weather_providers
        parameter: Parameter to analyze (default: temperature_2m)
    """
    if len(results) < 2:
        print("❌ Need at least 2 providers to analyze differences")
        return

    # Find common time points
    common_times = None
    valid_providers = []

    for name, df in results.items():
        if parameter in df.columns and "time" in df.columns:
            df_times = set(df["time"].dt.floor("h"))  # Round to nearest hour
            if common_times is None:
                common_times = df_times
            else:
                common_times = common_times.intersection(df_times)
            valid_providers.append((name, df))

    if len(valid_providers) < 2 or not common_times:
        print(f"❌ No common time points found for {parameter}")
        return

    print(f"\n🔍 Analyzing differences for {parameter}")
    print(f"📅 Common time points: {len(common_times)}")

    # Compare values at common times
    differences = []

    for time_point in sorted(common_times):
        values = {}
        for name, df in valid_providers:
            # Find closest time match
            time_matches = df[df["time"].dt.floor("h") == time_point]
            if len(time_matches) > 0 and not pd.isna(time_matches[parameter].iloc[0]):
                values[name] = time_matches[parameter].iloc[0]

        if len(values) >= 2:
            vals = list(values.values())
            max_diff = max(vals) - min(vals)
            differences.append(max_diff)

    if differences:
        avg_diff = sum(differences) / len(differences)
        max_diff = max(differences)
        print(f"📈 Average difference: {avg_diff:.2f}")
        print(f"📈 Maximum difference: {max_diff:.2f}")
        print(f"📊 Total comparisons: {len(differences)}")
    else:
        print("❌ No valid comparisons found")


def get_provider_info_comparison() -> dict[str, dict[str, Any]]:
    """
    Get information about all available providers for comparison.

    Returns:
        Dictionary with provider info for each available provider
    """
    provider_classes = {
        "meteostat": MeteostatProvider,
        "open_meteo": OpenMeteoWeatherDataProvider,
    }

    info = {}
    for name, provider_class in provider_classes.items():
        try:
            provider = provider_class()
            get_provider_info = getattr(provider, "get_provider_info", None)
            if callable(get_provider_info):
                info[name] = get_provider_info()
            else:
                info[name] = {
                    "name": name,
                    "description": f"{name.title()} weather provider",
                    "available": True,
                }
        except Exception as e:  # noqa: BLE001
            info[name] = {
                "name": name,
                "description": f"{name.title()} weather provider",
                "available": False,
                "error": str(e),
            }

    return info

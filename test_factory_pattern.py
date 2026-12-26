"""
Test script to demonstrate the new factory pattern for weather data plotting.
"""

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from utilities.plot_factory import (
    get_available_plot_types,
    plot_weather_data,
    plot_weather_data_comparison,
)


def create_sample_data():
    """Create sample weather data for testing."""
    # Generate sample time series data
    start_date: datetime = datetime.now() - timedelta(days=7)
    dates: list[datetime] = [
        start_date + timedelta(hours=i) for i in range(0, 168, 6)
    ]  # Every 6 hours for 1 week

    # Generate realistic weather data
    np.random.seed(42)
    temperatures = (
        20
        + 10 * np.sin(np.linspace(0, 14 * np.pi, len(dates)))
        + np.random.normal(0, 2, len(dates))
    )
    humidity = (
        50
        + 30 * np.sin(np.linspace(0, 7 * np.pi, len(dates)))
        + np.random.normal(0, 5, len(dates))
    )
    wind_speed = 5 + 3 * np.random.exponential(1, len(dates))

    # Ensure humidity stays within realistic bounds
    humidity = np.clip(humidity, 10, 100)

    return pd.DataFrame(
        {
            "time": dates,
            "temperature": temperatures,
            "humidity": humidity,
            "wind_speed": wind_speed,
        }
    )


def test_factory_pattern():
    """Test the factory pattern implementation."""
    print("🧪 Testing Weather Data Visualization Factory Pattern\n")

    # Create sample data
    df = create_sample_data()
    print(f"Created sample data with {len(df)} data points")
    print(f"Available columns: {list(df.columns)}")

    # Show available plot types
    available_types = get_available_plot_types()
    print(f"\n📊 Available plot types: {', '.join(available_types)}")

    # Test individual plot types
    print("\n🎯 Testing individual plot types:")
    for plot_type in available_types:
        try:
            print(f"  - Creating {plot_type} plot...")
            plot_weather_data(
                df=df,
                column="temperature",
                title=f"Temperature Over Time ({plot_type.title()} Plot)",
                y_label="Temperature (°C)",
                plot_type=plot_type,
            )
            print(f"  ✅ {plot_type} plot created successfully")
        except Exception as e:  # noqa: BLE001
            print(f"  ❌ Error with {plot_type} plot: {e}")

    # Test comparison plot
    print("\n🔍 Testing comparison plot with multiple types...")
    try:
        plot_weather_data_comparison(
            df=df,
            column="humidity",
            title="Humidity Analysis",
            y_label="Humidity (%)",
            plot_types=["line", "scatter", "area", "box", "histogram"],
        )
        print("  ✅ Comparison plot created successfully")
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Error with comparison plot: {e}")

    # Test error handling
    print("\n🚫 Testing error handling:")
    try:
        plot_weather_data(
            df=df,
            column="temperature",
            title="Test",
            y_label="Test",
            plot_type="invalid_type",
        )
    except Exception as e:  # noqa: BLE001
        print(f"  ✅ Error handling works: {e}")

    print("\n🎉 Factory pattern testing completed!")


if __name__ == "__main__":
    test_factory_pattern()

"""
Common notebook utilities for weather data analysis.

This module contains shared functions and configurations used across
all weather provider notebooks.
"""

import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime


def get_common_config():
    """Get common configuration for all weather notebooks."""
    return {
        'location': {
            'name': 'Berlin, Germany',
            'latitude': 52.52,
            'longitude': 13.41
        },
        'date_range': {
            'start_date': '2024-07-01',
            'end_date': '2024-07-07'
        },
        'parameters': [
            'temperature_2m',
            'relative_humidity_2m',
            'precipitation',
            'wind_speed_10m'
        ]
    }


def display_data_info(df: pd.DataFrame, provider_name: str) -> None:
    """Display information about the fetched weather data."""
    print(f"\n📊 Data Summary for {provider_name}")
    print("=" * 50)
    print(f"Records: {len(df)}")
    print(f"Date range: {df['time'].min()} to {df['time'].max()}")
    print(f"Columns: {df.columns.tolist()}")
    
    if len(df) > 0:
        print(f"\nSample data (first 3 rows):")
        print(df.head(3).to_string())


def plot_all_parameters(df: pd.DataFrame, provider_name: str) -> None:
    """Plot all available weather parameters."""
    plots_config = [
        ('temperature_2m', f'Temperature Over Time ({provider_name})', 'Temperature (°C)'),
        ('relative_humidity_2m', f'Relative Humidity Over Time ({provider_name})', 'Relative Humidity (%)'),
        ('precipitation', f'Precipitation Over Time ({provider_name})', 'Precipitation (mm)'),
        ('wind_speed_10m', f'Wind Speed Over Time ({provider_name})', 'Wind Speed (m/s)'),
        ('cloud_cover', f'Cloud Cover Over Time ({provider_name})', 'Cloud Cover (%)')
    ]
    
    plots_generated = 0
    for column, title, ylabel in plots_config:
        if column in df.columns:
            plot_weather_data(df, column, title, ylabel)
            plots_generated += 1
    
    print(f"✓ Generated {plots_generated} plots")


def plot_weather_data(df: pd.DataFrame, column: str, title: str, y_label: str) -> None:
    """
    Plot a weather parameter over time with enhanced styling.
    
    Args:
        df: DataFrame with weather data
        column: Column name to plot
        title: Plot title
        y_label: Y-axis label
    """
    if column not in df.columns:
        print(f"⚠️  Warning: Column '{column}' not found in DataFrame")
        return
    
    plt.figure(figsize=(14, 6))
    plt.plot(df['time'], df[column], linewidth=2, alpha=0.8)
    plt.xlabel('Time', fontsize=12)
    plt.ylabel(y_label, fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Add some styling
    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)
    
    plt.show()


def compare_providers(providers_data: dict) -> None:
    """
    Compare data from multiple weather providers.
    
    Args:
        providers_data: Dict with provider names as keys and DataFrames as values
    """
    if len(providers_data) < 2:
        print("⚠️  Need at least 2 providers to compare")
        return
    
    print(f"\n🔍 Comparing {len(providers_data)} Weather Providers")
    print("=" * 50)
    
    # Compare record counts
    print("📊 Record Counts:")
    for name, df in providers_data.items():
        print(f"  {name}: {len(df)} records")
    
    # Compare temperature averages
    print("\n🌡️  Average Temperature:")
    for name, df in providers_data.items():
        if 'temperature_2m' in df.columns and len(df) > 0:
            avg_temp = df['temperature_2m'].mean()
            print(f"  {name}: {avg_temp:.1f}°C")
    
    # Compare humidity averages
    print("\n💧 Average Humidity:")
    for name, df in providers_data.items():
        if 'relative_humidity_2m' in df.columns and len(df) > 0:
            avg_humidity = df['relative_humidity_2m'].mean()
            print(f"  {name}: {avg_humidity:.1f}%")


def handle_provider_errors(provider_name: str, error: Exception) -> str:
    """
    Handle and format provider-specific errors.
    
    Args:
        provider_name: Name of the weather provider
        error: The exception that occurred
        
    Returns:
        Formatted error message with helpful suggestions
    """
    error_type = type(error).__name__
    error_msg = str(error)
    
    suggestions = {
        'ImportError': [
            f"Install required package for {provider_name}",
            "Check the installation requirements in the notebook"
        ],
        'RequestException': [
            "Check your internet connection",
            "Verify API endpoints are accessible",
            "Try again in a few minutes"
        ],
        'ValueError': [
            "Check your API key (if required)",
            "Verify location coordinates are valid",
            "Check date format (YYYY-MM-DD)"
        ],
        'KeyError': [
            "API response format may have changed",
            "Check if the requested parameters are supported",
            "Try with different date ranges"
        ]
    }
    
    message = f"❌ {provider_name} Error ({error_type}): {error_msg}"
    
    if error_type in suggestions:
        message += "\n💡 Suggestions:"
        for suggestion in suggestions[error_type]:
            message += f"\n   • {suggestion}"
    
    return message


def create_installation_instructions(provider_name: str, package_name: str | None = None, api_key_required: bool = False) -> str:
    """
    Create installation instructions for a weather provider.
    
    Args:
        provider_name: Name of the weather provider
        package_name: Package to install (if required)
        api_key_required: Whether an API key is required
        
    Returns:
        Formatted installation instructions
    """
    instructions = f"## {provider_name} Setup\n\n"
    
    if package_name:
        instructions += f"### Installation\n"
        instructions += f"```bash\n"
        instructions += f"pip install {package_name}\n"
        instructions += f"```\n\n"
    
    if api_key_required:
        instructions += f"### API Key Required\n"
        instructions += f"You need to register and get an API key for {provider_name}.\n"
        instructions += f"Update the code with your API key before running.\n\n"
    else:
        instructions += f"### No API Key Required\n"
        instructions += f"{provider_name} is free to use without registration.\n\n"
    
    return instructions


# Standard configuration for all notebooks
STANDARD_CONFIG = get_common_config()
STANDARD_LOCATION = STANDARD_CONFIG['location']
STANDARD_DATES = STANDARD_CONFIG['date_range']
STANDARD_PARAMS = STANDARD_CONFIG['parameters']

"""
Visualization utilities for weather data analysis.

This module contains plotting and chart functions for displaying weather data
from various providers with consistent styling and configuration support.
"""

import pandas as pd
import matplotlib.pyplot as plt
from box import Box


def plot_weather_data(df: pd.DataFrame, column: str, title: str, y_label: str, config: Box | None = None) -> None:
    """
    Plot a weather parameter over time with enhanced styling.
    
    Args:
        df: DataFrame with weather data
        column: Column name to plot
        title: Plot title
        y_label: Y-axis label
        config: Optional configuration Box object for styling
    """
    if column not in df.columns:
        print(f"⚠️  Warning: Column '{column}' not found in DataFrame")
        available_cols = [col for col in df.columns if col != 'time']
        print(f"Available columns: {available_cols}")
        return
    
    # Determine figure size and color from config
    if config and hasattr(config, 'visualization'):
        figsize = (
            config.visualization.figure_size.width,
            config.visualization.figure_size.height
        )
        # Get color based on parameter type
        color = _get_parameter_color(column, config)
    else:
        figsize = (14, 6)
        color = '#1f77b4'  # Default matplotlib blue
    
    plt.figure(figsize=figsize)
    plt.plot(df['time'], df[column], linewidth=2, alpha=0.8, color=color)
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


def plot_all_parameters(df: pd.DataFrame, title: str, config: Box | None = None) -> None:
    """
    Create plots for all numerical parameters in the DataFrame.
    
    Args:
        df: DataFrame containing weather data
        title: Main title for the plots
        config: Optional configuration Box object for styling
    """
    # Get numerical columns (exclude 'time')
    numerical_cols = df.select_dtypes(include=['number']).columns.tolist()
    
    if not numerical_cols:
        print("No numerical columns found for plotting")
        return
    
    # Set up subplot grid
    n_cols = min(3, len(numerical_cols))
    n_rows = (len(numerical_cols) + n_cols - 1) // n_cols
    
    # Use config figure size if available
    if config and hasattr(config, 'visualization'):
        base_width = config.visualization.figure_size.width
        base_height = config.visualization.figure_size.height
        figsize = (base_width, base_height * n_rows / 2)
    else:
        figsize = (15, 5 * n_rows)
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=figsize)
    fig.suptitle(title, fontsize=16, fontweight='bold')
    
    # Flatten axes array for easier indexing
    if n_rows == 1:
        axes = [axes] if n_cols == 1 else axes
    else:
        # Handle both numpy arrays and lists
        if hasattr(axes, 'flatten'):
            axes = axes.flatten()
        elif isinstance(axes, list):
            # If it's already a list, flatten it if nested
            flat_axes = []
            for ax in axes:
                if isinstance(ax, list):
                    flat_axes.extend(ax)
                else:
                    flat_axes.append(ax)
            axes = flat_axes
    
    for i, col in enumerate(numerical_cols):
        ax = axes[i]
        
        # Choose color based on parameter type
        color = _get_parameter_color(col, config) if config else '#1f77b4'
        
        ax.plot(df['time'], df[col], color=color, linewidth=1.5)
        ax.set_title(col.replace('_', ' ').title(), fontsize=12)
        ax.set_xlabel('Time')
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)
        
        # Style the subplot
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    
    # Hide empty subplots
    for i in range(len(numerical_cols), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()


def plot_comparison(providers_data: dict[str, pd.DataFrame], parameter: str, config: Box | None = None) -> None:
    """
    Plot comparison of a specific parameter across multiple providers.
    
    Args:
        providers_data: Dict with provider names as keys and DataFrames as values
        parameter: Weather parameter to compare
        config: Optional configuration Box object for styling
    """
    if len(providers_data) < 2:
        print("⚠️  Need at least 2 providers to compare")
        return
    
    # Check if parameter exists in all datasets
    valid_providers = {}
    for name, df in providers_data.items():
        if parameter in df.columns and len(df) > 0:
            valid_providers[name] = df
    
    if len(valid_providers) < 2:
        print(f"⚠️  Parameter '{parameter}' not found in enough datasets for comparison")
        return
    
    # Set up figure
    if config and hasattr(config, 'visualization'):
        figsize = (
            config.visualization.figure_size.width,
            config.visualization.figure_size.height
        )
    else:
        figsize = (14, 8)
    
    plt.figure(figsize=figsize)
    
    # Plot each provider's data
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
    for i, (name, df) in enumerate(valid_providers.items()):
        color = colors[i % len(colors)]
        plt.plot(df['time'], df[parameter], label=name, linewidth=2, alpha=0.8, color=color)
    
    plt.xlabel('Time', fontsize=12)
    plt.ylabel(parameter.replace('_', ' ').title(), fontsize=12)
    plt.title(f'Provider Comparison: {parameter.replace("_", " ").title()}', fontsize=14, fontweight='bold')
    
    # Only add legend if there are labeled artists
    if valid_providers and len(valid_providers) > 0:
        # Safely try to add legend
        try:
            ax = plt.gca()
            handles, labels = ax.get_legend_handles_labels()
            if handles and labels:
                plt.legend()
        except (ValueError, AttributeError):
            # Skip legend if there are issues (e.g., in test environments)
            pass
    
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Style the plot
    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)
    
    plt.show()


def create_summary_dashboard(df: pd.DataFrame, provider_name: str, config: Box | None = None) -> None:
    """
    Create a comprehensive dashboard showing multiple weather parameters.
    
    Args:
        df: DataFrame with weather data
        provider_name: Name of the weather provider
        config: Optional configuration Box object for styling
    """
    # Get key parameters to display
    key_params = []
    param_mapping = {
        'temperature': ['temperature_2m', 'temp', 'temperature'],
        'humidity': ['relative_humidity_2m', 'rhum', 'humidity'],
        'wind_speed': ['wind_speed_10m', 'wspd', 'wind_speed'],
        'precipitation': ['precipitation', 'prcp', 'rain']
    }
    
    for param_type, possible_names in param_mapping.items():
        for name in possible_names:
            if name in df.columns:
                key_params.append((param_type, name))
                break
    
    if not key_params:
        print(f"No recognizable weather parameters found in {provider_name} data")
        return
    
    # Set up subplot grid
    n_params = len(key_params)
    n_cols = 2 if n_params > 1 else 1
    n_rows = (n_params + n_cols - 1) // n_cols
    
    if config and hasattr(config, 'visualization'):
        base_width = config.visualization.figure_size.width
        base_height = config.visualization.figure_size.height
        figsize = (base_width, base_height * n_rows / 2)
    else:
        figsize = (14, 6 * n_rows)
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=figsize)
    fig.suptitle(f'{provider_name} Weather Dashboard', fontsize=16, fontweight='bold')
    
    # Flatten axes array
    if n_params == 1:
        axes = [axes]
    elif n_rows == 1:
        axes = axes if n_cols > 1 else [axes]
    else:
        # Handle both numpy arrays and lists
        if hasattr(axes, 'flatten'):
            axes = axes.flatten()
        elif isinstance(axes, list):
            # If it's already a list, flatten it if nested
            flat_axes = []
            for ax in axes:
                if isinstance(ax, list):
                    flat_axes.extend(ax)
                else:
                    flat_axes.append(ax)
            axes = flat_axes
    
    for i, (param_type, column) in enumerate(key_params):
        ax = axes[i]
        
        # Get color for parameter type
        color = _get_parameter_color(column, config) if config else '#1f77b4'
        
        ax.plot(df['time'], df[column], color=color, linewidth=2)
        ax.set_title(param_type.replace('_', ' ').title(), fontsize=12)
        ax.set_xlabel('Time')
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)
        
        # Style the subplot
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    
    # Hide empty subplots
    for i in range(len(key_params), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()


def _get_parameter_color(parameter: str, config: Box | None) -> str:
    """
    Get color for a weather parameter based on configuration or defaults.
    
    Args:
        parameter: Parameter name
        config: Configuration Box object
    
    Returns:
        Hex color string
    """
    default_colors = {
        'temperature': '#FF6B6B',
        'humidity': '#4ECDC4', 
        'wind_speed': '#45B7D1',
        'precipitation': '#96CEB4',
        'pressure': '#FECA57'
    }
    
    # Try to get color from config first
    if config and hasattr(config, 'visualization') and hasattr(config.visualization, 'colors'):
        colors = config.visualization.colors
        
        # Match parameter to color type
        param_lower = parameter.lower()
        if 'temp' in param_lower:
            return getattr(colors, 'temperature', default_colors['temperature'])
        elif 'hum' in param_lower:
            return getattr(colors, 'humidity', default_colors['humidity'])
        elif 'wind' in param_lower:
            return getattr(colors, 'wind_speed', default_colors['wind_speed'])
        elif 'prec' in param_lower or 'rain' in param_lower:
            return getattr(colors, 'precipitation', default_colors['precipitation'])
        elif 'pres' in param_lower:
            return getattr(colors, 'pressure', default_colors['pressure'])
    
    # Fall back to default colors
    param_lower = parameter.lower()
    if 'temp' in param_lower:
        return default_colors['temperature']
    elif 'hum' in param_lower:
        return default_colors['humidity']
    elif 'wind' in param_lower:
        return default_colors['wind_speed']
    elif 'prec' in param_lower or 'rain' in param_lower:
        return default_colors['precipitation']
    elif 'pres' in param_lower:
        return default_colors['pressure']
    
    return '#1f77b4'  # Default matplotlib blue

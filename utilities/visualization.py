"""
Visualization utilities for weather data analysis.

This module contains plotting and chart functions for displaying weather data
from various providers with consistent styling and configuration support.
"""

import pandas as pd
import matplotlib.pyplot as plt
from box import Box
from .plot_factory import _get_parameter_color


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

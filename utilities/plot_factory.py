"""
Factory pattern for weather data plotting.

This module provides a factory pattern implementation for creating different types
of weather data visualizations with consistent styling and configuration support.
"""

import pandas as pd
import matplotlib.pyplot as plt
from box import Box
from typing import Protocol


class PlotterProtocol(Protocol):
    """Protocol defining the interface for weather data plotters."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create a plot of the specified type."""
        ...


class LinePlotter:
    """Creates line plots for weather data."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create a line plot."""
        plt.figure(figsize=figsize)
        plt.plot(df['time'], df[column], linewidth=2, alpha=0.8, color=color)
        self._apply_common_styling(title, y_label)
    
    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel('Time', fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines['top'].set_visible(False)
        plt.gca().spines['right'].set_visible(False)


class ScatterPlotter:
    """Creates scatter plots for weather data."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create a scatter plot."""
        plt.figure(figsize=figsize)
        plt.scatter(df['time'], df[column], alpha=0.6, color=color, s=30)
        self._apply_common_styling(title, y_label)
    
    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel('Time', fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines['top'].set_visible(False)
        plt.gca().spines['right'].set_visible(False)


class BarPlotter:
    """Creates bar charts for weather data."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create a bar chart."""
        plt.figure(figsize=figsize)
        plt.bar(df['time'], df[column], alpha=0.7, color=color, width=0.8)
        self._apply_common_styling(title, y_label)
    
    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel('Time', fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='y')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines['top'].set_visible(False)
        plt.gca().spines['right'].set_visible(False)


class AreaPlotter:
    """Creates area plots for weather data."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create an area plot."""
        plt.figure(figsize=figsize)
        # Use x, y1, y2=0 format for fill_between
        plt.fill_between(df['time'], df[column], 0, alpha=0.5, color=color)  # type: ignore
        plt.plot(df['time'], df[column], linewidth=1.5, color=color)
        self._apply_common_styling(title, y_label)
    
    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel('Time', fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines['top'].set_visible(False)
        plt.gca().spines['right'].set_visible(False)


class StepPlotter:
    """Creates step plots for weather data."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create a step plot."""
        plt.figure(figsize=figsize)
        plt.step(df['time'], df[column], linewidth=2, alpha=0.8, color=color, where='post')
        self._apply_common_styling(title, y_label)
    
    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel('Time', fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines['top'].set_visible(False)
        plt.gca().spines['right'].set_visible(False)


class BoxPlotter:
    """Creates box plots for weather data distribution analysis."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create a box plot."""
        plt.figure(figsize=figsize)
        # Group data by hour for box plot
        df_with_hour = df.copy()
        df_with_hour['hour'] = pd.to_datetime(df['time']).dt.hour
        hourly_data = [df_with_hour[df_with_hour['hour'] == h][column].dropna() 
                      for h in sorted(df_with_hour['hour'].unique())]
        
        # Only plot if we have data
        if hourly_data and any(len(data) > 0 for data in hourly_data):
            box_plot = plt.boxplot(hourly_data, patch_artist=True)
            for patch in box_plot['boxes']:
                patch.set_facecolor(color)
                patch.set_alpha(0.7)
        
        self._apply_common_styling(title, y_label)
    
    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel('Hour of Day', fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.gca().spines['top'].set_visible(False)
        plt.gca().spines['right'].set_visible(False)


class HistogramPlotter:
    """Creates histograms for weather data distribution analysis."""
    
    def plot(self, df: pd.DataFrame, column: str, title: str, y_label: str, 
             figsize: tuple[int, int], color: str) -> None:
        """Create a histogram."""
        plt.figure(figsize=figsize)
        plt.hist(df[column].dropna(), bins=20, alpha=0.7, color=color, edgecolor='black')
        self._apply_common_styling(title, y_label)
    
    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel('Value', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.gca().spines['top'].set_visible(False)
        plt.gca().spines['right'].set_visible(False)


def create_plotter(plot_type: str) -> PlotterProtocol:
    """
    Factory function to create appropriate plotter based on plot type.
    
    Args:
        plot_type: Type of plot ('line', 'scatter', 'bar', 'area', 'step', 'box', 'histogram')
    
    Returns:
        Plotter instance implementing PlotterProtocol
    
    Raises:
        ValueError: If plot_type is not supported
    """
    plotters = {
        'line': LinePlotter(),
        'scatter': ScatterPlotter(), 
        'bar': BarPlotter(),
        'area': AreaPlotter(),
        'step': StepPlotter(),
        'box': BoxPlotter(),
        'histogram': HistogramPlotter()
    }
    
    if plot_type.lower() not in plotters:
        available_types = ', '.join(plotters.keys())
        raise ValueError(f"Unsupported plot type '{plot_type}'. Available types: {available_types}")
    
    return plotters[plot_type.lower()]


def get_available_plot_types() -> list[str]:
    """
    Get list of available plot types.
    
    Returns:
        List of supported plot type names
    """
    return ['line', 'scatter', 'bar', 'area', 'step', 'box', 'histogram']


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


def plot_weather_data(df: pd.DataFrame, column: str, title: str, y_label: str, 
                     config: Box | None = None, plot_type: str = 'line') -> None:
    """
    Plot a weather parameter over time with enhanced styling using factory pattern.
    
    Args:
        df: DataFrame with weather data
        column: Column name to plot
        title: Plot title
        y_label: Y-axis label
        config: Optional configuration Box object for styling
        plot_type: Type of plot to create ('line', 'scatter', 'bar', 'area', 'step', 'box', 'histogram')
    
    Raises:
        ValueError: If plot_type is not supported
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
    
    # Use factory pattern to create appropriate plotter
    try:
        plotter = create_plotter(plot_type)
        plotter.plot(df, column, title, y_label, figsize, color)
        plt.show()
    except ValueError as e:
        print(f"⚠️  Error: {e}")
        return


def plot_weather_data_comparison(df: pd.DataFrame, column: str, title: str, y_label: str, 
                                config: Box | None = None, plot_types: list[str] | None = None) -> None:
    """
    Create multiple plots of the same data using different plot types for comparison.
    
    Args:
        df: DataFrame with weather data
        column: Column name to plot
        title: Base title for the plots
        y_label: Y-axis label
        config: Optional configuration Box object for styling
        plot_types: List of plot types to create. If None, uses ['line', 'scatter', 'bar']
    """
    if plot_types is None:
        plot_types = ['line', 'scatter', 'bar']
    
    if column not in df.columns:
        print(f"⚠️  Warning: Column '{column}' not found in DataFrame")
        available_cols = [col for col in df.columns if col != 'time']
        print(f"Available columns: {available_cols}")
        return
    
    # Determine figure size and color from config
    if config and hasattr(config, 'visualization'):
        base_width = config.visualization.figure_size.width
        base_height = config.visualization.figure_size.height
        color = _get_parameter_color(column, config)
    else:
        base_width, base_height = 14, 6
        color = '#1f77b4'
    
    # Create subplot grid
    n_plots = len(plot_types)
    n_cols = min(3, n_plots)
    n_rows = (n_plots + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(base_width, base_height * n_rows))
    fig.suptitle(f'{title} - Plot Type Comparison', fontsize=16, fontweight='bold')
    
    # Flatten axes array for easier indexing
    if n_plots == 1:
        axes = [axes]
    elif n_rows == 1:
        axes = axes if n_cols > 1 else [axes]
    else:
        axes = axes.flatten() if hasattr(axes, 'flatten') else axes
    
    for i, plot_type in enumerate(plot_types):
        try:
            # Set current subplot
            plt.sca(axes[i])
            
            # Create plot based on type
            if plot_type == 'line':
                plt.plot(df['time'], df[column], linewidth=2, alpha=0.8, color=color)
            elif plot_type == 'scatter':
                plt.scatter(df['time'], df[column], alpha=0.6, color=color, s=30)
            elif plot_type == 'bar':
                plt.bar(df['time'], df[column], alpha=0.7, color=color, width=0.8)
            elif plot_type == 'area':
                plt.fill_between(df['time'], df[column], 0, alpha=0.5, color=color)  # type: ignore
                plt.plot(df['time'], df[column], linewidth=1.5, color=color)
            elif plot_type == 'step':
                plt.step(df['time'], df[column], linewidth=2, alpha=0.8, color=color, where='post')
            elif plot_type == 'histogram':
                plt.hist(df[column].dropna(), bins=15, alpha=0.7, color=color, edgecolor='black')
                plt.xlabel('Value')
                plt.ylabel('Frequency')
            else:
                raise ValueError(f"Unsupported plot type: {plot_type}")
            
            # Apply styling
            plt.title(f'{plot_type.title()} Plot', fontsize=12)
            if plot_type != 'histogram':
                plt.xlabel('Time')
                plt.ylabel(y_label)
            plt.grid(True, alpha=0.3)
            if plot_type not in ['histogram', 'box']:
                plt.tick_params(axis='x', rotation=45)
            plt.gca().spines['top'].set_visible(False)
            plt.gca().spines['right'].set_visible(False)
            
        except ValueError as e:
            print(f"⚠️  Error creating {plot_type} plot: {e}")
            continue
    
    # Hide empty subplots
    for i in range(len(plot_types), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()

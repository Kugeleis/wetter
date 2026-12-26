"""
Factory pattern for weather data plotting.

This module provides a factory pattern implementation for creating different types
of weather data visualizations with consistent styling and configuration support.
"""

from typing import Protocol

import matplotlib.pyplot as plt
import pandas as pd
from box import Box


class PlotterProtocol(Protocol):
    """Protocol defining the interface for weather data plotters."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a plot of the specified type."""
        ...


class LinePlotter:
    """Creates line plots for weather data."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a line plot."""
        plt.figure(figsize=figsize)
        plt.plot(df["time"], df[column], linewidth=2, alpha=0.8, color=color)
        self._apply_common_styling(title, y_label)

    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel("Time", fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight="bold")
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines["top"].set_visible(False)
        plt.gca().spines["right"].set_visible(False)


class ScatterPlotter:
    """Creates scatter plots for weather data."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a scatter plot."""
        plt.figure(figsize=figsize)
        plt.scatter(df["time"], df[column], alpha=0.6, color=color, s=30)
        self._apply_common_styling(title, y_label)

    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel("Time", fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight="bold")
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines["top"].set_visible(False)
        plt.gca().spines["right"].set_visible(False)


class BarPlotter:
    """Creates bar charts for weather data."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a bar chart."""
        plt.figure(figsize=figsize)
        plt.bar(df["time"], df[column], alpha=0.7, color=color, width=0.8)
        self._apply_common_styling(title, y_label)

    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel("Time", fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight="bold")
        plt.grid(True, alpha=0.3, axis="y")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines["top"].set_visible(False)
        plt.gca().spines["right"].set_visible(False)


class AreaPlotter:
    """Creates area plots for weather data."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create an area plot."""
        plt.figure(figsize=figsize)
        # Use x, y1, y2=0 format for fill_between
        plt.fill_between(df["time"], df[column], 0, alpha=0.5, color=color)
        plt.plot(df["time"], df[column], linewidth=1.5, color=color)
        self._apply_common_styling(title, y_label)

    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel("Time", fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight="bold")
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines["top"].set_visible(False)
        plt.gca().spines["right"].set_visible(False)


class StepPlotter:
    """Creates step plots for weather data."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a step plot."""
        plt.figure(figsize=figsize)
        plt.step(
            df["time"], df[column], linewidth=2, alpha=0.8, color=color, where="post"
        )
        self._apply_common_styling(title, y_label)

    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel("Time", fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight="bold")
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.gca().spines["top"].set_visible(False)
        plt.gca().spines["right"].set_visible(False)


class BoxPlotter:
    """Creates box plots for weather data distribution analysis."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a box plot."""
        plt.figure(figsize=figsize)
        # Group data by hour for box plot
        df_with_hour = df.copy()
        df_with_hour["hour"] = pd.to_datetime(df["time"]).dt.hour
        hourly_data = [
            df_with_hour[df_with_hour["hour"] == h][column].dropna()
            for h in sorted(df_with_hour["hour"].unique())
        ]

        # Only plot if we have data
        if hourly_data and any(len(data) > 0 for data in hourly_data):
            box_plot = plt.boxplot(hourly_data, patch_artist=True)
            for patch in box_plot["boxes"]:
                patch.set_facecolor(color)
                patch.set_alpha(0.7)

        self._apply_common_styling(title, y_label)

    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel("Hour of Day", fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.title(title, fontsize=14, fontweight="bold")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.gca().spines["top"].set_visible(False)
        plt.gca().spines["right"].set_visible(False)


class HistogramPlotter:
    """Creates histograms for weather data distribution analysis."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a histogram."""
        plt.figure(figsize=figsize)
        plt.hist(
            df[column].dropna(), bins=20, alpha=0.7, color=color, edgecolor="black"
        )
        self._apply_common_styling(title, y_label)

    def _apply_common_styling(self, title: str, y_label: str) -> None:
        """Apply common styling to the plot."""
        plt.xlabel("Value", fontsize=12)
        plt.ylabel("Frequency", fontsize=12)
        plt.title(title, fontsize=14, fontweight="bold")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.gca().spines["top"].set_visible(False)
        plt.gca().spines["right"].set_visible(False)


class PandasNativePlotter:
    """Creates plots using pandas native plotting functionality."""

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a plot using pandas native plotting."""
        # Create a subset DataFrame with just time and the target column
        plot_df = df[["time", column]].copy()
        plot_df = plot_df.set_index("time")

        # Create the plot using pandas native plotting
        ax = plot_df[column].plot(
            figsize=figsize, color=color, linewidth=2, alpha=0.8, title=title
        )

        self._apply_common_styling(ax, title, y_label)

    def _apply_common_styling(self, ax, title: str, y_label: str) -> None:
        """Apply common styling to the pandas plot."""
        ax.set_xlabel("Time", fontsize=12)
        ax.set_ylabel(y_label, fontsize=12)
        ax.set_title(title, fontsize=14, fontweight="bold")
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis="x", rotation=45)

        # Style the plot
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        plt.tight_layout()


class PandasKindPlotter:
    """Creates plots using pandas native plotting with different 'kind' parameters."""

    def __init__(self, kind: str):
        """Initialize with specific pandas plot kind."""
        self.kind = kind
        self.valid_kinds = [
            "line",
            "bar",
            "barh",
            "hist",
            "box",
            "kde",
            "density",
            "area",
            "pie",
            "scatter",
            "hexbin",
        ]

        if kind not in self.valid_kinds:
            raise ValueError(
                f"Invalid pandas plot kind '{kind}'. Valid kinds: {', '.join(self.valid_kinds)}"
            )

    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None:
        """Create a plot using pandas native plotting with specified kind."""
        # Create a subset DataFrame with just time and the target column
        plot_df = df[["time", column]].copy()

        # Handle different plot types
        if self.kind in ["hist", "kde", "density"]:
            # For distribution plots, we don't need time index
            ax = plot_df[column].plot(
                kind=self.kind, figsize=figsize, color=color, alpha=0.7, title=title
            )
        elif self.kind == "box":
            # Box plots don't support alpha parameter
            ax = plot_df[column].plot(
                kind=self.kind, figsize=figsize, color=color, title=title
            )
        elif self.kind in ["pie"]:
            # Pie charts need value counts or aggregation
            value_counts = plot_df[column].value_counts().head(10)  # Top 10 values
            ax = value_counts.plot(
                kind=self.kind, figsize=figsize, title=title, autopct="%1.1f%%"
            )
        elif self.kind in ["scatter", "hexbin"]:
            # Scatter and hexbin need x and y columns
            time_dt = pd.to_datetime(plot_df["time"])
            if time_dt.dt.tz is not None:
                time_dt = time_dt.dt.tz_convert("UTC").dt.tz_localize(None)
            plot_df["time_numeric"] = (
                time_dt - pd.Timestamp("1970-01-01")
            ) // pd.Timedelta("1s")
            ax = plot_df.plot(
                kind=self.kind,
                x="time_numeric",
                y=column,
                figsize=figsize,
                color=color,
                alpha=0.6,
                title=title,
            )
        else:
            # For time series plots, set time as index
            plot_df = plot_df.set_index("time")
            ax = plot_df[column].plot(
                kind=self.kind, figsize=figsize, color=color, alpha=0.7, title=title
            )

        self._apply_common_styling(ax, title, y_label)

    def _apply_common_styling(self, ax, title: str, y_label: str) -> None:
        """Apply common styling to the pandas plot."""
        if self.kind not in ["pie"]:  # Pie charts don't need typical axis labels
            if self.kind in ["hist", "kde", "density"]:
                ax.set_xlabel("Value", fontsize=12)
                ax.set_ylabel("Frequency/Density", fontsize=12)
            elif self.kind == "box":
                ax.set_ylabel(y_label, fontsize=12)
            else:
                ax.set_xlabel("Time", fontsize=12)
                ax.set_ylabel(y_label, fontsize=12)

        ax.set_title(title, fontsize=14, fontweight="bold")

        if self.kind not in ["pie", "box"]:
            ax.grid(True, alpha=0.3)

        if self.kind not in ["hist", "box", "pie", "kde", "density"]:
            ax.tick_params(axis="x", rotation=45)

        # Style the plot
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        plt.tight_layout()


def create_plotter(plot_type: str) -> PlotterProtocol:
    """
    Factory function to create appropriate plotter based on plot type.

    Args:
        plot_type: Type of plot ('line', 'scatter', 'bar', 'area', 'step', 'box', 'histogram',
                                 'pandas', 'pandas_line', 'pandas_bar', 'pandas_hist',
                                 'pandas_box', 'pandas_kde', 'pandas_area', 'pandas_scatter',
                                 'pandas_pie', 'pandas_hexbin', 'pandas_barh', 'pandas_density')

    Returns:
        Plotter instance implementing PlotterProtocol

    Raises:
        ValueError: If plot_type is not supported
    """
    plotters = {
        # Matplotlib-based plotters
        "line": LinePlotter(),
        "scatter": ScatterPlotter(),
        "bar": BarPlotter(),
        "area": AreaPlotter(),
        "step": StepPlotter(),
        "box": BoxPlotter(),
        "histogram": HistogramPlotter(),
        # Pandas native plotters
        "pandas": PandasNativePlotter(),
        "pandas_line": PandasKindPlotter("line"),
        "pandas_bar": PandasKindPlotter("bar"),
        "pandas_barh": PandasKindPlotter("barh"),
        "pandas_hist": PandasKindPlotter("hist"),
        "pandas_box": PandasKindPlotter("box"),
        "pandas_kde": PandasKindPlotter("kde"),
        "pandas_density": PandasKindPlotter("density"),
        "pandas_area": PandasKindPlotter("area"),
        "pandas_pie": PandasKindPlotter("pie"),
        "pandas_scatter": PandasKindPlotter("scatter"),
        "pandas_hexbin": PandasKindPlotter("hexbin"),
    }

    if plot_type.lower() not in plotters:
        available_types = ", ".join(plotters.keys())
        raise ValueError(
            f"Unsupported plot type '{plot_type}'. Available types: {available_types}"
        )

    return plotters[plot_type.lower()]


def get_available_plot_types() -> list[str]:
    """
    Get list of available plot types.

    Returns:
        List of supported plot type names
    """
    return [
        # Matplotlib-based
        "line",
        "scatter",
        "bar",
        "area",
        "step",
        "box",
        "histogram",
        # Pandas native
        "pandas",
        "pandas_line",
        "pandas_bar",
        "pandas_barh",
        "pandas_hist",
        "pandas_box",
        "pandas_kde",
        "pandas_density",
        "pandas_area",
        "pandas_pie",
        "pandas_scatter",
        "pandas_hexbin",
    ]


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
        "temperature": "#FF6B6B",
        "humidity": "#4ECDC4",
        "wind_speed": "#45B7D1",
        "precipitation": "#96CEB4",
        "pressure": "#FECA57",
    }

    # Try to get color from config first
    if (
        config
        and hasattr(config, "visualization")
        and hasattr(config.visualization, "colors")
    ):
        colors = config.visualization.colors

        # Match parameter to color type
        param_lower = parameter.lower()
        if "temp" in param_lower:
            return getattr(colors, "temperature", default_colors["temperature"])
        elif "hum" in param_lower:
            return getattr(colors, "humidity", default_colors["humidity"])
        elif "wind" in param_lower:
            return getattr(colors, "wind_speed", default_colors["wind_speed"])
        elif "prec" in param_lower or "rain" in param_lower:
            return getattr(colors, "precipitation", default_colors["precipitation"])
        elif "pres" in param_lower:
            return getattr(colors, "pressure", default_colors["pressure"])

    # Fall back to default colors
    param_lower = parameter.lower()
    if "temp" in param_lower:
        return default_colors["temperature"]
    elif "hum" in param_lower:
        return default_colors["humidity"]
    elif "wind" in param_lower:
        return default_colors["wind_speed"]
    elif "prec" in param_lower or "rain" in param_lower:
        return default_colors["precipitation"]
    elif "pres" in param_lower:
        return default_colors["pressure"]

    return "#1f77b4"  # Default matplotlib blue


def plot_weather_data(
    df: pd.DataFrame,
    column: str,
    title: str,
    y_label: str,
    config: Box | None = None,
    plot_type: str = "line",
) -> None:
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
        available_cols = [col for col in df.columns if col != "time"]
        print(f"Available columns: {available_cols}")
        return

    # Determine figure size and color from config
    if config and hasattr(config, "visualization"):
        figsize = (
            config.visualization.figure_size.width,
            config.visualization.figure_size.height,
        )
        # Get color based on parameter type
        color = _get_parameter_color(column, config)
    else:
        figsize = (14, 6)
        color = "#1f77b4"  # Default matplotlib blue

    # Use factory pattern to create appropriate plotter
    try:
        plotter = create_plotter(plot_type)
        plotter.plot(df, column, title, y_label, figsize, color)
        plt.show()
    except ValueError as e:
        print(f"⚠️  Error: {e}")
        return


def plot_weather_data_comparison(
    df: pd.DataFrame,
    column: str,
    title: str,
    y_label: str,
    config: Box | None = None,
    plot_types: list[str] | None = None,
) -> None:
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
        plot_types = ["line", "scatter", "bar"]

    if column not in df.columns:
        print(f"⚠️  Warning: Column '{column}' not found in DataFrame")
        available_cols = [col for col in df.columns if col != "time"]
        print(f"Available columns: {available_cols}")
        return

    # Determine figure size and color from config
    if config and hasattr(config, "visualization"):
        base_width = config.visualization.figure_size.width
        base_height = config.visualization.figure_size.height
        color = _get_parameter_color(column, config)
    else:
        base_width, base_height = 14, 6
        color = "#1f77b4"

    # Create subplot grid
    n_plots = len(plot_types)
    n_cols = min(3, n_plots)
    n_rows = (n_plots + n_cols - 1) // n_cols

    fig, axes = plt.subplots(n_rows, n_cols, figsize=(base_width, base_height * n_rows))
    fig.suptitle(f"{title} - Plot Type Comparison", fontsize=16, fontweight="bold")

    # Flatten axes array for easier indexing
    if n_plots == 1:
        axes = [axes]
    elif n_rows == 1:
        axes = axes if n_cols > 1 else [axes]
    else:
        axes = axes.flatten() if hasattr(axes, "flatten") else axes

    for i, plot_type in enumerate(plot_types):
        try:
            # Set current subplot
            plt.sca(axes[i])

            # Use factory pattern for consistency
            if plot_type.startswith("pandas"):
                # For pandas plots, use the factory plotter but capture the axis
                try:
                    # Save current axis
                    current_ax = axes[i]

                    # Temporarily create a subplot for the plotter
                    plt.sca(current_ax)

                    # Create a minimal subplot for pandas to use
                    if plot_type in [
                        "pandas_hist",
                        "pandas_kde",
                        "pandas_density",
                        "pandas_box",
                        "pandas_pie",
                    ]:
                        # For distribution plots, use series plot
                        plot_df = df[[column]].copy()
                        if plot_type == "pandas_box":
                            # Box plots don't support alpha parameter
                            ax = plot_df[column].plot(
                                kind="box",
                                ax=current_ax,
                                color=color,
                                title=f"{plot_type.replace('_', ' ').title()} Plot",
                            )
                        else:
                            ax = plot_df[column].plot(
                                kind=plot_type.replace("pandas_", ""),
                                ax=current_ax,
                                color=color,
                                alpha=0.7,
                                title=f"{plot_type.replace('_', ' ').title()} Plot",
                            )
                    elif plot_type in ["pandas_scatter", "pandas_hexbin"]:
                        # Scatter and hexbin need numeric x and y columns
                        plot_df = df[["time", column]].copy()
                        time_dt = pd.to_datetime(plot_df["time"])
                        if time_dt.dt.tz is not None:
                            time_dt = time_dt.dt.tz_convert("UTC").dt.tz_localize(None)
                        plot_df["time_numeric"] = (
                            time_dt - pd.Timestamp("1970-01-01")
                        ) // pd.Timedelta("1s")
                        ax = plot_df.plot(
                            kind=plot_type.replace("pandas_", ""),
                            x="time_numeric",
                            y=column,
                            ax=current_ax,
                            color=color,
                            alpha=0.6,
                            title=f"{plot_type.replace('_', ' ').title()} Plot",
                        )
                    else:
                        # For time series plots
                        plot_df = df[["time", column]].copy()
                        plot_df = plot_df.set_index("time")
                        ax = plot_df[column].plot(
                            kind=plot_type.replace("pandas_", "")
                            if plot_type != "pandas"
                            else "line",
                            ax=current_ax,
                            color=color,
                            alpha=0.7,
                            title=f"{plot_type.replace('_', ' ').title()} Plot",
                        )

                    # Apply styling
                    if plot_type not in [
                        "pandas_hist",
                        "pandas_kde",
                        "pandas_density",
                        "pandas_pie",
                    ]:
                        ax.set_xlabel("Time")
                        ax.set_ylabel(y_label)
                        ax.tick_params(axis="x", rotation=45)
                    else:
                        ax.set_xlabel("Value")
                        ax.set_ylabel("Frequency/Density")

                    ax.grid(True, alpha=0.3)
                    ax.spines["top"].set_visible(False)
                    ax.spines["right"].set_visible(False)

                except Exception as e:  # noqa: BLE001
                    print(f"⚠️  Error creating {plot_type} plot: {e}")
                    # Fallback to matplotlib plotting
                    plt.sca(axes[i])
                    plt.plot(
                        df["time"], df[column], linewidth=2, alpha=0.8, color=color
                    )
                    plt.title(f"{plot_type.title()} Plot (Fallback)", fontsize=12)
                    plt.xlabel("Time")
                    plt.ylabel(y_label)
                    plt.grid(True, alpha=0.3)
                    plt.tick_params(axis="x", rotation=45)
                    plt.gca().spines["top"].set_visible(False)
                    plt.gca().spines["right"].set_visible(False)
            else:
                # Use matplotlib plotting for non-pandas types
                if plot_type == "line":
                    plt.plot(
                        df["time"], df[column], linewidth=2, alpha=0.8, color=color
                    )
                elif plot_type == "scatter":
                    plt.scatter(df["time"], df[column], alpha=0.6, color=color, s=30)
                elif plot_type == "bar":
                    plt.bar(df["time"], df[column], alpha=0.7, color=color, width=0.8)
                elif plot_type == "area":
                    plt.fill_between(df["time"], df[column], 0, alpha=0.5, color=color)
                    plt.plot(df["time"], df[column], linewidth=1.5, color=color)
                elif plot_type == "step":
                    plt.step(
                        df["time"],
                        df[column],
                        linewidth=2,
                        alpha=0.8,
                        color=color,
                        where="post",
                    )
                elif plot_type == "histogram":
                    plt.hist(
                        df[column].dropna(),
                        bins=15,
                        alpha=0.7,
                        color=color,
                        edgecolor="black",
                    )
                    plt.xlabel("Value")
                    plt.ylabel("Frequency")
                elif plot_type == "box":
                    # Create box plot by hour
                    df_with_hour = df.copy()
                    df_with_hour["hour"] = pd.to_datetime(df["time"]).dt.hour
                    hourly_data = [
                        df_with_hour[df_with_hour["hour"] == h][column].dropna()
                        for h in sorted(df_with_hour["hour"].unique())
                    ]
                    if hourly_data and any(len(data) > 0 for data in hourly_data):
                        box_plot = plt.boxplot(hourly_data, patch_artist=True)
                        for patch in box_plot["boxes"]:
                            patch.set_facecolor(color)
                            patch.set_alpha(0.7)
                    plt.xlabel("Hour of Day")
                    plt.ylabel(y_label)
                else:
                    raise ValueError(f"Unsupported plot type: {plot_type}")

                # Apply styling for matplotlib plots
                plt.title(f"{plot_type.title()} Plot", fontsize=12)
                if plot_type != "histogram":
                    plt.xlabel("Time")
                    plt.ylabel(y_label)
                plt.grid(True, alpha=0.3)
                if plot_type not in ["histogram", "box"]:
                    plt.tick_params(axis="x", rotation=45)
                plt.gca().spines["top"].set_visible(False)
                plt.gca().spines["right"].set_visible(False)

        except ValueError as e:
            print(f"⚠️  Error creating {plot_type} plot: {e}")
            continue

    # Hide empty subplots
    for i in range(len(plot_types), len(axes)):
        axes[i].set_visible(False)

    plt.tight_layout()
    plt.show()

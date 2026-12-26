# Weather Data Visualization Factory Pattern

## Overview

The `plot_weather_data` function has been enhanced with a factory pattern that supports multiple plot types for visualizing weather data. This provides flexibility in how data is presented while maintaining consistent styling and configuration support.

## Available Plot Types

The factory pattern supports the following plot types:

1. **Line Plot** (`'line'`) - Default, shows continuous trends over time
2. **Scatter Plot** (`'scatter'`) - Shows individual data points, good for identifying outliers
3. **Bar Chart** (`'bar'`) - Displays data as vertical bars, useful for discrete time intervals
4. **Area Plot** (`'area'`) - Filled area under the line, emphasizes magnitude
5. **Step Plot** (`'step'`) - Step-wise changes, good for discrete state changes

## Usage Examples

### Basic Usage with Different Plot Types

```python
from utilities.visualization import plot_weather_data, get_available_plot_types
import pandas as pd

# Get available plot types
available_types = get_available_plot_types()
print(f"Available types: {available_types}")

# Create different plot types for the same data
plot_weather_data(
    df, "temperature", "Temperature Trend", "Temperature (°C)", plot_type="line"
)
plot_weather_data(
    df, "temperature", "Temperature Points", "Temperature (°C)", plot_type="scatter"
)
plot_weather_data(
    df, "humidity", "Humidity Distribution", "Humidity (%)", plot_type="bar"
)
plot_weather_data(df, "wind_speed", "Wind Speed Area", "Speed (m/s)", plot_type="area")
plot_weather_data(
    df, "pressure", "Pressure Changes", "Pressure (hPa)", plot_type="step"
)
```

### Comparison of Multiple Plot Types

```python
from utilities.visualization import plot_weather_data_comparison

# Create a comparison view with multiple plot types
plot_weather_data_comparison(
    df=weather_df,
    column="temperature",
    title="Temperature Analysis",
    y_label="Temperature (°C)",
    plot_types=["line", "scatter", "area"],
)
```

### Using with Configuration

```python
from box import Box

# Configuration with custom styling
config = Box(
    {
        "visualization": {
            "figure_size": {"width": 16, "height": 8},
            "colors": {
                "temperature": "#FF6B6B",
                "humidity": "#4ECDC4",
                "wind_speed": "#45B7D1",
            },
        }
    }
)

# Use with configuration
plot_weather_data(
    df=df,
    column="temperature",
    title="Temperature with Custom Styling",
    y_label="Temperature (°C)",
    config=config,
    plot_type="area",
)
```

## Factory Pattern Architecture

The implementation uses a factory pattern with the following components:

### 1. PlotterProtocol
Defines the interface that all plotters must implement:
```python
class PlotterProtocol(Protocol):
    def plot(
        self,
        df: pd.DataFrame,
        column: str,
        title: str,
        y_label: str,
        figsize: tuple[int, int],
        color: str,
    ) -> None: ...
```

### 2. Concrete Plotter Classes
- `LinePlotter` - Creates line plots
- `ScatterPlotter` - Creates scatter plots
- `BarPlotter` - Creates bar charts
- `AreaPlotter` - Creates area plots
- `StepPlotter` - Creates step plots

### 3. Factory Function
```python
def create_plotter(plot_type: str) -> PlotterProtocol:
    """Factory function to create appropriate plotter based on plot type."""
```

### 4. Enhanced Main Function
The `plot_weather_data` function now accepts a `plot_type` parameter:
```python
def plot_weather_data(df: pd.DataFrame, column: str, title: str, y_label: str,
                     config: Box | None = None, plot_type: str = 'line') -> None:
```

## Benefits

1. **Extensibility** - Easy to add new plot types by creating new plotter classes
2. **Consistency** - All plot types follow the same interface and styling rules
3. **Backward Compatibility** - Existing code continues to work (defaults to line plot)
4. **Type Safety** - Uses Protocol for type checking
5. **Error Handling** - Graceful handling of unsupported plot types
6. **Configuration Support** - All plot types respect the existing configuration system

## Error Handling

The factory pattern includes robust error handling:

```python
# Invalid plot type
plot_weather_data(df, "temp", "Title", "Label", plot_type="invalid")
# Output: ⚠️  Error: Unsupported plot type 'invalid'. Available types: line, scatter, bar, area, step

# Missing column
plot_weather_data(df, "missing_column", "Title", "Label")
# Output: ⚠️  Warning: Column 'missing_column' not found in DataFrame
```

## Testing

Run the test script to see all plot types in action:

```bash
python test_factory_pattern.py
```

This will create sample weather data and demonstrate all available plot types.

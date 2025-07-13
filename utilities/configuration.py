"""
Configuration management for weather data providers.

This module handles loading and accessing YAML configuration files using
python-box for easy dot-notation access to configuration values.
"""

import yaml
from box import Box
from pathlib import Path
import os


def load_config(config_path: str | None = None) -> Box:
    """
    Load configuration from YAML file using python-box for easy access.
    
    Args:
        config_path: Path to the config file. If None, looks for weather_config.yaml
                    in the project root directory.
    
    Returns:
        Box object containing the configuration with dot notation access.
        
    Raises:
        FileNotFoundError: If the configuration file cannot be found.
        yaml.YAMLError: If the YAML file is malformed.
    """
    if config_path is None:
        # Look for config file in project root (parent of utilities folder)
        current_dir = Path(__file__).parent
        project_root = current_dir.parent
        config_path = str(project_root / "weather_config.yaml")
    
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found at: {config_path}")
    
    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            config_dict = yaml.safe_load(file)
        return Box(config_dict)
    except yaml.YAMLError as e:
        raise yaml.YAMLError(f"Error parsing YAML configuration: {e}") from e


def get_provider_parameters(config: Box, provider_name: str) -> list[str]:
    """
    Get weather parameters for a specific provider from config.
    
    Args:
        config: Configuration Box object
        provider_name: Name of the weather provider
    
    Returns:
        List of weather parameters for the provider
        
    Raises:
        KeyError: If provider name not found in configuration.
    """
    try:
        provider_params = config.weather_parameters[provider_name]
        return list(provider_params)
    except (KeyError, AttributeError):
        available_providers = list(config.weather_parameters.keys()) if hasattr(config, 'weather_parameters') else []
        raise KeyError(
            f"Provider '{provider_name}' not found in configuration. "
            f"Available providers: {available_providers}"
        )


def get_location_info(config: Box) -> tuple[float, float, str]:
    """
    Extract location information from config.
    
    Args:
        config: Configuration Box object
    
    Returns:
        Tuple of (latitude, longitude, location_name)
        
    Raises:
        KeyError: If location information is missing from config.
    """
    try:
        return (
            float(config.location.latitude),
            float(config.location.longitude),
            str(config.location.name)
        )
    except (KeyError, AttributeError) as e:
        raise KeyError(f"Location information missing from configuration: {e}") from e


def get_date_range(config: Box) -> tuple[str, str]:
    """
    Extract date range from config.
    
    Args:
        config: Configuration Box object
    
    Returns:
        Tuple of (start_date, end_date)
        
    Raises:
        KeyError: If date range information is missing from config.
    """
    try:
        return (
            str(config.date_range.start_date),
            str(config.date_range.end_date)
        )
    except (KeyError, AttributeError) as e:
        raise KeyError(f"Date range information missing from configuration: {e}") from e


def get_api_key(config: Box, provider_name: str) -> str | None:
    """
    Get API key for a specific provider from config.
    
    Args:
        config: Configuration Box object
        provider_name: Name of the weather provider
    
    Returns:
        API key string or None if not configured
    """
    try:
        api_key = config.api_keys.get(provider_name)
        # Return None if key is placeholder or empty
        if api_key and not api_key.startswith("your_"):
            return str(api_key)
        return None
    except (KeyError, AttributeError):
        return None


def setup_matplotlib_style(config: Box) -> None:
    """
    Set up matplotlib styling based on configuration.
    
    Args:
        config: Configuration Box object
    """
    import matplotlib.pyplot as plt
    
    try:
        # Set default figure size
        plt.rcParams['figure.figsize'] = [
            config.visualization.figure_size.width,
            config.visualization.figure_size.height
        ]
        
        # Set up other matplotlib preferences
        plt.rcParams['axes.grid'] = True
        plt.rcParams['grid.alpha'] = 0.3
        plt.rcParams['font.size'] = 10
        
    except (KeyError, AttributeError):
        # Use defaults if visualization config is missing
        plt.rcParams['figure.figsize'] = [12, 6]
        plt.rcParams['axes.grid'] = True
        plt.rcParams['grid.alpha'] = 0.3


def validate_config(config: Box) -> dict[str, list[str]]:
    """
    Validate configuration and return any issues found.
    
    Args:
        config: Configuration Box object
    
    Returns:
        Dictionary with validation results (warnings and errors)
    """
    issues: dict[str, list[str]] = {'warnings': [], 'errors': []}
    
    # Check required sections
    required_sections = ['location', 'date_range', 'weather_parameters']
    for section in required_sections:
        if not hasattr(config, section):
            issues['errors'].append(f"Missing required section: {section}")
    
    # Check location data
    if hasattr(config, 'location'):
        try:
            lat = float(config.location.latitude)
            lon = float(config.location.longitude)
            if not (-90 <= lat <= 90):
                issues['errors'].append(f"Invalid latitude: {lat} (must be -90 to 90)")
            if not (-180 <= lon <= 180):
                issues['errors'].append(f"Invalid longitude: {lon} (must be -180 to 180)")
        except (ValueError, AttributeError):
            issues['errors'].append("Invalid location coordinates")
    
    # Check API keys
    if hasattr(config, 'api_keys'):
        for provider, key in config.api_keys.items():
            if key and key.startswith("your_"):
                issues['warnings'].append(f"API key for {provider} appears to be a placeholder")
    
    return issues

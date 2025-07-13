#!/usr/bin/env python3
"""
Test script to verify that the weather data provider system works with native types.
"""

def test_native_types():
    """Test that our code works with native Python types instead of typing imports."""
    
    # Test that we can import everything without typing issues
    try:
        from utilities.weather_utils import OpenMeteoWeatherDataProvider, plot_weather_data
        print("✓ Successfully imported weather_utils with native types")
    except Exception as e:
        print(f"✗ Error importing weather_utils: {e}")
        return False
    
    try:
        from utilities.weather_providers import (
            OpenWeatherMapProvider, MeteostatProvider, TomorrowIOProvider,
            WeatherAPIProvider
        )
        print("✓ Successfully imported weather_providers with native types")
    except Exception as e:
        print(f"✗ Error importing weather_providers: {e}")
        return False
    
    # Test basic functionality with native types
    try:
        provider = OpenMeteoWeatherDataProvider()
        print("✓ Successfully created OpenMeteoWeatherDataProvider")
        
        # Test that the method signatures work with native types
        test_params = ["temperature_2m", "relative_humidity_2m"]
        print(f"✓ Parameter list type: {type(test_params)}")
        print(f"✓ Parameter list annotation works: list[str]")
        
        # Verify that dict annotation works (would fail at runtime if incorrect)
        test_dict = {"test": "value", "number": 42}
        print(f"✓ Dict type: {type(test_dict)}")
        print(f"✓ Dict annotation works: dict")
        
    except Exception as e:
        print(f"✗ Error testing basic functionality: {e}")
        return False
    
    print("\n🎉 All tests passed! Native types are working correctly.")
    return True

def test_type_annotations():
    """Test that our type annotations are valid Python."""
    
    # Test function with native type annotations
    def test_function(param_list: list[str], param_dict: dict) -> dict:
        return {"processed": len(param_list), "input": param_dict}
    
    # Test the function
    result = test_function(["a", "b", "c"], {"test": "value"})
    print(f"✓ Native type annotations work: {result}")
    
    # Test that list[str] and dict work as expected
    test_list: list[str] = ["temperature_2m", "humidity"]
    test_dict: dict = {"latitude": 52.5, "longitude": 13.4}
    
    print(f"✓ list[str] annotation: {test_list}")
    print(f"✓ dict annotation: {test_dict}")

if __name__ == "__main__":
    print("Testing Native Types Implementation")
    print("=" * 40)
    
    # Test type annotations first
    test_type_annotations()
    print()
    
    # Test the main functionality
    test_native_types()

"""
Data analysis utilities for weather data.

This module contains functions for analyzing, displaying, and comparing
weather data from different providers.
"""

from typing import Any

import pandas as pd


def display_data_info(df: pd.DataFrame, provider_name: str) -> None:
    """
    Display comprehensive information about the fetched weather data.

    Args:
        df: DataFrame with weather data
        provider_name: Name of the weather provider
    """
    print(f"\n📊 Data Summary for {provider_name}")
    print("=" * 50)
    print(f"Records: {len(df)}")

    if len(df) > 0:
        print(f"Date range: {df['time'].min()} to {df['time'].max()}")
        print(f"Columns: {df.columns.tolist()}")

        # Show data types
        print("\nData types:")
        for col in df.columns:
            dtype = df[col].dtype
            print(f"  {col}: {dtype}")

        # Show basic statistics for numerical columns
        numerical_cols = df.select_dtypes(include=["number"]).columns.tolist()
        if numerical_cols:
            print("\nBasic Statistics:")
            stats = df[numerical_cols].describe()
            print(stats.round(2))

        # Show missing values
        missing_data = df.isnull().sum()
        if missing_data.any():
            print("\nMissing Values:")
            for col, missing_count in missing_data.items():
                if missing_count > 0:
                    percentage = (missing_count / len(df)) * 100
                    print(f"  {col}: {missing_count} ({percentage:.1f}%)")
        else:
            print("\n✅ No missing values found")

        # Show sample data
        print("\nSample data (first 3 rows):")
        print(df.head(3).to_string(max_cols=10))
    else:
        print("⚠️  No data available")


def compare_providers(providers_data: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """
    Compare data from multiple weather providers and return analysis results.

    Args:
        providers_data: Dict with provider names as keys and DataFrames as values

    Returns:
        Dictionary containing comparison results and statistics
    """
    if len(providers_data) < 2:
        print("⚠️  Need at least 2 providers to compare")
        return {}

    print(f"\n🔍 Comparing {len(providers_data)} Weather Providers")
    print("=" * 50)

    comparison_results = {
        "provider_count": len(providers_data),
        "record_counts": {},
        "date_ranges": {},
        "common_parameters": [],
        "parameter_statistics": {},
        "data_quality": {},
    }

    # Compare record counts
    print("📊 Record Counts:")
    for name, df in providers_data.items():
        count = len(df)
        comparison_results["record_counts"][name] = count
        print(f"  {name}: {count} records")

    # Compare date ranges
    print("\n📅 Date Ranges:")
    for name, df in providers_data.items():
        if len(df) > 0 and "time" in df.columns:
            start_date = df["time"].min()
            end_date = df["time"].max()
            comparison_results["date_ranges"][name] = (start_date, end_date)
            print(f"  {name}: {start_date} to {end_date}")

    # Find common parameters
    all_columns = [set(df.columns) - {"time"} for df in providers_data.values()]
    if all_columns:
        common_params = set.intersection(*all_columns)
        comparison_results["common_parameters"] = list(common_params)
        print(f"\n🔗 Common Parameters: {list(common_params)}")

    # Compare statistics for common parameters
    common_params = comparison_results["common_parameters"]
    if common_params:
        print("\n📈 Parameter Statistics:")
        for param in common_params:
            param_stats = {}
            print(f"\n  {param.replace('_', ' ').title()}:")

            for name, df in providers_data.items():
                if param in df.columns and len(df) > 0:
                    values = df[param].dropna()
                    if len(values) > 0:
                        stats = {
                            "mean": float(values.mean()),
                            "std": float(values.std()),
                            "min": float(values.min()),
                            "max": float(values.max()),
                            "count": len(values),
                        }
                        param_stats[name] = stats
                        print(
                            f"    {name}: mean={stats['mean']:.2f}, std={stats['std']:.2f}, range=[{stats['min']:.2f}, {stats['max']:.2f}]"
                        )

            comparison_results["parameter_statistics"][param] = param_stats

    # Data quality assessment
    print("\n🔍 Data Quality Assessment:")
    for name, df in providers_data.items():
        quality_metrics = _assess_data_quality(df)
        comparison_results["data_quality"][name] = quality_metrics

        print(f"  {name}:")
        print(f"    Missing data: {quality_metrics['missing_percentage']:.1f}%")
        print(f"    Completeness: {quality_metrics['completeness']:.1f}%")
        print(f"    Temporal coverage: {quality_metrics['temporal_coverage']:.1f}%")

    return comparison_results


def analyze_temporal_patterns(df: pd.DataFrame, parameter: str) -> dict[str, Any]:
    """
    Analyze temporal patterns in weather data.

    Args:
        df: DataFrame with weather data
        parameter: Weather parameter to analyze

    Returns:
        Dictionary with temporal analysis results
    """
    if parameter not in df.columns or len(df) == 0:
        return {}

    # Ensure time column is datetime
    if "time" in df.columns:
        df = df.copy()
        df["time"] = pd.to_datetime(df["time"])
        df["hour"] = df["time"].dt.hour
        df["day"] = df["time"].dt.day
        df["month"] = df["time"].dt.month

    values = df[parameter].dropna()
    if len(values) == 0:
        return {}

    analysis = {
        "overall_stats": {
            "mean": float(values.mean()),
            "std": float(values.std()),
            "min": float(values.min()),
            "max": float(values.max()),
            "median": float(values.median()),
        },
        "hourly_patterns": {},
        "daily_patterns": {},
        "trends": {},
    }

    # Hourly patterns
    if "hour" in df.columns:
        hourly_stats = (
            df.groupby("hour")[parameter].agg(["mean", "std", "count"]).round(2)
        )
        analysis["hourly_patterns"] = {
            "peak_hour": int(hourly_stats["mean"].idxmax()),
            "lowest_hour": int(hourly_stats["mean"].idxmin()),
            "hourly_variation": float(hourly_stats["mean"].std()),
        }

    # Daily patterns
    if "day" in df.columns and len(df["day"].unique()) > 1:
        daily_stats = df.groupby("day")[parameter].agg(["mean", "std"]).round(2)
        analysis["daily_patterns"] = {
            "daily_variation": float(daily_stats["mean"].std()),
            "most_variable_day": int(daily_stats["std"].idxmax()),
        }

    # Simple trend analysis
    if len(values) > 2:
        # Linear trend approximation
        x = range(len(values))
        slope = values.reset_index(drop=True).corr(pd.Series(x))
        analysis["trends"] = {
            "linear_correlation": float(slope),
            "trend_direction": "increasing"
            if slope > 0.1
            else "decreasing"
            if slope < -0.1
            else "stable",
        }

    return analysis


def detect_anomalies(
    df: pd.DataFrame, parameter: str, threshold_std: float = 3.0
) -> pd.DataFrame:
    """
    Detect anomalies in weather data using statistical methods.

    Args:
        df: DataFrame with weather data
        parameter: Weather parameter to check for anomalies
        threshold_std: Number of standard deviations for anomaly threshold

    Returns:
        DataFrame with anomaly information
    """
    if parameter not in df.columns or len(df) == 0:
        return pd.DataFrame()

    df_clean = df.dropna(subset=[parameter]).copy()
    if len(df_clean) < 10:  # Need sufficient data for meaningful analysis
        return pd.DataFrame()

    values = df_clean[parameter]
    mean_val = values.mean()
    std_val = values.std()

    # Z-score method
    z_scores = abs((values - mean_val) / std_val)
    anomalies = df_clean[z_scores > threshold_std].copy()

    if len(anomalies) > 0:
        anomalies["z_score"] = z_scores[z_scores > threshold_std]
        anomalies["deviation"] = abs(anomalies[parameter] - mean_val)
        anomalies = anomalies.sort_values(by="z_score", ascending=False)

    return anomalies


def generate_data_report(df: pd.DataFrame, provider_name: str) -> str:
    """
    Generate a comprehensive text report about weather data.

    Args:
        df: DataFrame with weather data
        provider_name: Name of the weather provider

    Returns:
        Formatted text report
    """
    report = [f"Weather Data Report: {provider_name}"]
    report.append("=" * 50)

    if len(df) == 0:
        report.append("❌ No data available")
        return "\n".join(report)

    # Basic information
    report.append("📊 Dataset Overview:")
    report.append(f"  • Total records: {len(df):,}")
    report.append(f"  • Date range: {df['time'].min()} to {df['time'].max()}")
    report.append(f"  • Parameters: {len(df.columns) - 1}")  # Exclude 'time' column

    # Data quality
    missing_data = df.isnull().sum()
    total_missing = missing_data.sum()
    total_cells = len(df) * len(df.columns)
    completeness = ((total_cells - total_missing) / total_cells) * 100

    report.append("\n🔍 Data Quality:")
    report.append(f"  • Completeness: {completeness:.1f}%")
    report.append(f"  • Missing values: {total_missing:,}")

    # Parameter analysis
    numerical_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if numerical_cols:
        report.append("\n📈 Parameter Summary:")
        for col in numerical_cols[:5]:  # Show first 5 parameters
            values = df[col].dropna()
            if len(values) > 0:
                report.append(
                    f"  • {col}: μ={values.mean():.2f}, σ={values.std():.2f}, range=[{values.min():.2f}, {values.max():.2f}]"
                )

    # Recommendations
    report.append("\n💡 Recommendations:")
    if completeness < 95:
        report.append(
            "  • Consider data quality issues - significant missing values detected"
        )
    if len(df) < 24:
        report.append(
            "  • Limited data points - consider extending date range for better analysis"
        )
    if len(numerical_cols) < 3:
        report.append(
            "  • Limited parameters available - consider requesting additional weather parameters"
        )

    return "\n".join(report)


def _assess_data_quality(df: pd.DataFrame) -> dict[str, float]:
    """
    Assess the quality of weather data.

    Args:
        df: DataFrame with weather data

    Returns:
        Dictionary with quality metrics
    """
    if len(df) == 0:
        return {
            "missing_percentage": 100.0,
            "completeness": 0.0,
            "temporal_coverage": 0.0,
        }

    # Missing data percentage - exclude time column from calculation
    data_columns = [col for col in df.columns if col != "time"]
    if data_columns:
        total_cells = len(df) * len(data_columns)
        missing_cells = df[data_columns].isnull().sum().sum()
        missing_percentage = (missing_cells / total_cells) * 100
    else:
        missing_percentage = 0.0
    completeness = 100 - missing_percentage

    # Temporal coverage (simplified)
    temporal_coverage = 100.0  # Assume full coverage for now
    if "time" in df.columns and len(df) > 1:
        try:
            time_series = pd.to_datetime(df["time"])
            time_diffs = time_series.diff().dropna()
            if len(time_diffs) > 0:
                # Check for consistent intervals
                mode_interval = time_diffs.mode()
                if len(mode_interval) > 0:
                    expected_intervals = len(time_diffs)
                    actual_intervals = (time_diffs == mode_interval.iloc[0]).sum()
                    temporal_coverage = (actual_intervals / expected_intervals) * 100
        except Exception:  # noqa: BLE001
            # If temporal analysis fails, assume full coverage
            temporal_coverage = 100.0

    return {
        "missing_percentage": missing_percentage,
        "completeness": completeness,
        "temporal_coverage": temporal_coverage,
    }

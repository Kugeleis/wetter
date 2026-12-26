from datetime import datetime
from unittest.mock import patch

import pandas as pd
import pytest

from utilities.analysis import (
    _assess_data_quality,
    analyze_temporal_patterns,
    compare_providers,
    detect_anomalies,
    display_data_info,
    generate_data_report,
)


@pytest.fixture
def sample_dataframe():
    data = {
        "time": pd.to_datetime(
            [
                "2023-01-01T00:00",
                "2023-01-01T01:00",
                "2023-01-01T02:00",
                "2023-01-02T00:00",
                "2023-01-02T01:00",
                "2023-01-02T02:00",
                "2023-01-03T00:00",
                "2023-01-03T01:00",
                "2023-01-03T02:00",
                "2023-01-04T00:00",
                "2023-01-04T01:00",
                "2023-01-04T02:00",
                "2023-01-05T00:00",
                "2023-01-05T01:00",
                "2023-01-05T02:00",
                "2023-01-06T00:00",
                "2023-01-06T01:00",
                "2023-01-06T02:00",
                "2023-01-07T00:00",
                "2023-01-07T01:00",
                "2023-01-07T02:00",
                "2023-01-08T00:00",
                "2023-01-08T01:00",
                "2023-01-08T02:00",
            ]
        ),
        "temperature_2m": [
            10.0,
            11.0,
            10.5,
            12.0,
            13.0,
            12.5,
            11.0,
            10.0,
            9.5,
            8.0,
            7.0,
            6.5,
            5.0,
            4.0,
            3.5,
            2.0,
            1.0,
            0.5,
            -1.0,
            -2.0,
            -2.5,
            -3.0,
            -4.0,
            -4.5,
        ],
        "relative_humidity_2m": [
            80.0,
            79.0,
            81.0,
            75.0,
            74.0,
            76.0,
            85.0,
            86.0,
            84.0,
            90.0,
            91.0,
            89.0,
            95.0,
            96.0,
            94.0,
            98.0,
            99.0,
            97.0,
            99.0,
            98.0,
            97.0,
            96.0,
            95.0,
            94.0,
        ],
        "wind_speed_10m": [
            5.0,
            6.0,
            5.5,
            7.0,
            8.0,
            7.5,
            6.0,
            5.0,
            5.5,
            4.0,
            3.0,
            3.5,
            2.0,
            1.0,
            1.5,
            0.5,
            0.1,
            0.2,
            0.3,
            0.4,
            0.5,
            0.6,
            0.7,
            0.8,
        ],
        "precipitation": [
            0.0,
            0.1,
            0.0,
            0.2,
            0.3,
            0.1,
            0.0,
            0.0,
            0.0,
            0.5,
            0.6,
            0.4,
            1.0,
            1.2,
            1.1,
            0.8,
            0.7,
            0.9,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
        ],
    }
    return pd.DataFrame(data)


@pytest.fixture
def sample_dataframe_with_nan():
    data = {
        "time": pd.to_datetime(
            ["2023-01-01T00:00", "2023-01-01T01:00", "2023-01-01T02:00"]
        ),
        "temperature_2m": [10.0, None, 10.5],
        "relative_humidity_2m": [80.0, 79.0, None],
    }
    return pd.DataFrame(data)


@patch("builtins.print")
def test_display_data_info(mock_print, sample_dataframe):
    display_data_info(sample_dataframe, "Test Provider")
    assert mock_print.called
    assert any("Records: 24" in call.args[0] for call in mock_print.call_args_list)
    assert any(
        "Date range: 2023-01-01 00:00:00 to 2023-01-08 02:00:00" in call.args[0]
        for call in mock_print.call_args_list
    )


@patch("builtins.print")
def test_display_data_info_empty_df(mock_print):
    display_data_info(pd.DataFrame(), "Empty Provider")
    assert any(
        "⚠️  No data available" in call.args[0] for call in mock_print.call_args_list
    )


@patch("builtins.print")
def test_compare_providers(mock_print, sample_dataframe):
    providers_data = {
        "ProviderA": sample_dataframe,
        "ProviderB": sample_dataframe.copy(),
    }
    results = compare_providers(providers_data)
    assert "provider_count" in results
    assert results["provider_count"] == 2
    assert "temperature_2m" in results["common_parameters"]
    assert mock_print.called


@patch("builtins.print")
def test_compare_providers_less_than_two(mock_print, sample_dataframe):
    providers_data = {"ProviderA": sample_dataframe}
    results = compare_providers(providers_data)
    assert results == {}
    assert any(
        "⚠️  Need at least 2 providers to compare" in call.args[0]
        for call in mock_print.call_args_list
    )


def test_analyze_temporal_patterns(sample_dataframe):
    analysis = analyze_temporal_patterns(sample_dataframe, "temperature_2m")
    assert "overall_stats" in analysis
    assert "hourly_patterns" in analysis
    assert "daily_patterns" in analysis
    assert "trends" in analysis
    assert analysis["overall_stats"]["mean"] == pytest.approx(5.0, rel=1e-2)


def test_analyze_temporal_patterns_no_parameter(sample_dataframe):
    analysis = analyze_temporal_patterns(sample_dataframe, "non_existent_param")
    assert analysis == {}


def test_detect_anomalies(sample_dataframe):
    # Introduce an anomaly
    sample_dataframe.loc[0, "temperature_2m"] = 100.0
    anomalies = detect_anomalies(sample_dataframe, "temperature_2m")
    assert not anomalies.empty
    assert len(anomalies) == 1
    assert anomalies["temperature_2m"].iloc[0] == 100.0


def test_detect_anomalies_no_anomalies(sample_dataframe):
    anomalies = detect_anomalies(sample_dataframe, "temperature_2m")
    assert anomalies.empty


def test_detect_anomalies_insufficient_data():
    df = pd.DataFrame({"time": [datetime.now()], "temperature_2m": [10.0]})
    anomalies = detect_anomalies(df, "temperature_2m")
    assert anomalies.empty


def test_generate_data_report(sample_dataframe):
    report = generate_data_report(sample_dataframe, "Test Provider")
    assert "Weather Data Report: Test Provider" in report
    assert "Total records: 24" in report
    assert "Completeness: 100.0%" in report


def test_generate_data_report_empty_df():
    report = generate_data_report(pd.DataFrame(), "Empty Provider")
    assert "❌ No data available" in report


def test_assess_data_quality(sample_dataframe):
    quality = _assess_data_quality(sample_dataframe)
    assert quality["missing_percentage"] == 0.0
    assert quality["completeness"] == 100.0
    assert quality["temporal_coverage"] == pytest.approx(69.56521739130434)


def test_assess_data_quality_with_nan(sample_dataframe_with_nan):
    quality = _assess_data_quality(sample_dataframe_with_nan)
    # 2 missing values out of 6 total cells (3 rows * 2 data columns)
    assert quality["missing_percentage"] == pytest.approx((2 / 6) * 100)
    assert quality["completeness"] == pytest.approx((4 / 6) * 100)


def test_assess_data_quality_empty_df():
    quality = _assess_data_quality(pd.DataFrame())
    assert quality["missing_percentage"] == 100.0
    assert quality["completeness"] == 0.0
    assert quality["temporal_coverage"] == 0.0

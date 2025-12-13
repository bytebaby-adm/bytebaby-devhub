import pandas as pd
import pytest
from pathlib import Path
from backend.core.pm_parser import parse_pm_csv

def test_parse_pm_csv_valid_file():
    """Test parsing a valid PM CSV file."""
    # Create a sample CSV for testing
    sample_data = {
        'timestamp': ['2023-01-01 00:00:00', '2023-01-01 00:15:00'],
        'ne_id': ['NODE_A', 'NODE_A'],
        'port': ['PORT_1', 'PORT_1'],
        'osnr': [25.5, 25.2],
        'pre_fec_ber': [1e-3, 1.1e-3],
        'post_fec_ber': [1e-9, 1.2e-9],
        'rx_power': [-15.5, -15.7],
        'tx_power': [2.1, 2.0]
    }
    df = pd.DataFrame(sample_data)
    
    # Save to temporary file
    test_file = Path("test_pm.csv")
    df.to_csv(test_file, index=False)
    
    try:
        # Parse the file
        result_df = parse_pm_csv(test_file)
        
        # Assertions
        assert len(result_df) == 2
        assert 'timestamp' in result_df.columns
        assert 'osnr' in result_df.columns
        assert result_df['osnr'].iloc[0] == 25.5
        assert pd.api.types.is_datetime64_any_dtype(result_df['timestamp'])
        
    finally:
        # Clean up
        test_file.unlink(missing_ok=True)

def test_parse_pm_csv_missing_file():
    """Test handling of missing PM file."""
    with pytest.raises(FileNotFoundError):
        parse_pm_csv(Path("nonexistent.csv"))

def test_parse_pm_csv_missing_columns():
    """Test handling of CSV with missing required columns."""
    sample_data = {
        'timestamp': ['2023-01-01 00:00:00'],
        'osnr': [25.5]  # Missing ne_id and port
    }
    df = pd.DataFrame(sample_data)
    
    test_file = Path("test_invalid.csv")
    df.to_csv(test_file, index=False)
    
    try:
        with pytest.raises(ValueError):
            parse_pm_csv(test_file)
    finally:
        test_file.unlink(missing_ok=True)
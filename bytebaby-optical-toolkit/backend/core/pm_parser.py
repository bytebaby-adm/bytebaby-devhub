import pandas as pd
from typing import Optional, Dict, List
from pathlib import Path
import re
from utils.logger import get_logger

logger = get_logger(__name__)

class DynamicPMParser:
    """Dynamic PM parser that adapts to vendor-specific CSV formats."""
    
    def __init__(self):
        # Define patterns for different PM metrics
        self.patterns = {
            'timestamp': [
                r'^timestamp$', r'^time$', r'^datetime$', r'^date$',
                r'^t_stamp$', r'^time_stamp$', r'^event_time$'
            ],
            'ne_id': [
                r'^ne_id$', r'^node_id$', r'^element_id$', r'^ne$',
                r'^node$', r'^element$', r'^network_element$'
            ],
            'port': [
                r'^port$', r'^interface$', r'^port_id$', r'^if_name$',
                r'^interface_name$', r'^port_name$', r'^tp$', r'^termination_point$'
            ],
            'osnr': [
                r'^osnr$', r'^snr$', r'^optical_snr$', r'^signal_noise$',
                r'^osnr_db$', r'^snr_db$', r'^optical_signal_to_noise$'
            ],
            'pre_fec_ber': [
                r'^pre_fec_ber$', r'^pre_ber$', r'^ber_pre_fec$',
                r'^pre_fec$', r'^ber_pre$', r'^pre_fec_error_rate$'
            ],
            'post_fec_ber': [
                r'^post_fec_ber$', r'^post_ber$', r'^ber_post_fec$',
                r'^post_fec$', r'^ber_post$', r'^post_fec_error_rate$'
            ],
            'rx_power': [
                r'^rx_power$', r'^receive_power$', r'^rx_dbm$',
                r'^input_power$', r'^received_power$', r'^rx_power_dbm$'
            ],
            'tx_power': [
                r'^tx_power$', r'^transmit_power$', r'^tx_dbm$',
                r'^output_power$', r'^transmitted_power$', r'^tx_power_dbm$'
            ]
        }
        
        # Additional patterns for extended metrics
        self.extended_patterns = {
            'wavelength': [r'^wavelength$', r'^lambda$', r'^freq$', r'^frequency$'],
            'modulation': [r'^modulation$', r'^mod$', r'^mod_format$'],
            'span_length': [r'^span_length$', r'^length$', r'^distance$'],
            'fiber_type': [r'^fiber_type$', r'^fiber$', r'^cable_type$'],
            'cd_compensation': [r'^cd$', r'^cd_comp$', r'^chromatic_dispersion$'],
            'pmd': [r'^pmd$', r'^polarization_mode_dispersion$'],
            'q_factor': [r'^q_factor$', r'^q$', r'^quality_factor$']
        }
    
    def analyze_headers(self, headers: List[str]) -> Dict[str, str]:
        """Analyze CSV headers and create dynamic mapping to standard names.
        
        Args:
            headers: List of column headers from CSV
            
        Returns:
            Dictionary mapping detected columns to standard names
        """
        logger.info(f"Analyzing {len(headers)} CSV headers for dynamic mapping")
        mapping = {}
        
        # Convert headers to lowercase for case-insensitive matching
        headers_lower = [h.lower().strip() for h in headers]
        
        # Check each standard field
        for standard_field, patterns in self.patterns.items():
            for header in headers:
                header_lower = header.lower().strip()
                for pattern in patterns:
                    if re.match(pattern, header_lower, re.IGNORECASE):
                        if standard_field not in mapping:
                            mapping[standard_field] = header
                            logger.debug(f"Mapped '{header}' to standard field '{standard_field}'")
                            break
                if standard_field in mapping:
                    break
        
        # Check for extended metrics
        for extended_field, patterns in self.extended_patterns.items():
            for header in headers:
                header_lower = header.lower().strip()
                for pattern in patterns:
                    if re.match(pattern, header_lower, re.IGNORECASE):
                        mapping[extended_field] = header
                        logger.debug(f"Mapped extended field '{header}' to '{extended_field}'")
                        break
        
        # Log unmapped headers
        mapped_headers = set(mapping.values())
        unmapped = [h for h in headers if h not in mapped_headers]
        if unmapped:
            logger.info(f"Unmapped headers (may be vendor-specific): {unmapped}")
        
        logger.info(f"Dynamic mapping complete: {len(mapping)} fields mapped")
        return mapping
    
    def normalize_data_types(self, df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
        """Normalize data types based on detected column mappings.
        
        Args:
            df: Raw DataFrame
            mapping: Column mapping dictionary
            
        Returns:
            DataFrame with normalized data types
        """
        logger.debug("Normalizing data types")
        
        # Convert timestamp
        if 'timestamp' in mapping:
            col = mapping['timestamp']
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
                logger.debug(f"Converted '{col}' to datetime")
            except Exception as e:
                logger.warning(f"Failed to convert '{col}' to datetime: {e}")
        
        # Convert numeric fields
        numeric_fields = ['osnr', 'pre_fec_ber', 'post_fec_ber', 'rx_power', 'tx_power', 
                         'wavelength', 'span_length', 'cd_compensation', 'pmd', 'q_factor']
        
        for field in numeric_fields:
            if field in mapping:
                col = mapping[field]
                try:
                    # Handle scientific notation and various formats
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                    logger.debug(f"Converted '{col}' to numeric")
                except Exception as e:
                    logger.warning(f"Failed to convert '{col}' to numeric: {e}")
        
        # Convert categorical fields
        categorical_fields = ['ne_id', 'port', 'fiber_type', 'modulation']
        for field in categorical_fields:
            if field in mapping:
                col = mapping[field]
                df[col] = df[col].astype('category')
                logger.debug(f"Converted '{col}' to categorical")
        
        return df
    
    def validate_required_fields(self, mapping: Dict[str, str]) -> None:
        """Validate that required fields are present.
        
        Args:
            mapping: Column mapping dictionary
            
        Raises:
            ValueError: If required fields are missing
        """
        required_fields = ['timestamp', 'ne_id', 'port']
        missing = [field for field in required_fields if field not in mapping]
        
        if missing:
            raise ValueError(f"Missing required fields: {missing}. Available mappings: {list(mapping.keys())}")
        
        logger.debug("Required field validation passed")

def parse_pm_csv(file_path: Path) -> pd.DataFrame:
    """Parse optical Performance Monitoring CSV file with dynamic header analysis.
    
    Automatically detects and maps vendor-specific column names to standard optical PM fields.
    Adapts to different CSV formats for true vendor-agnostic operation.
    
    Args:
        file_path: Path to the CSV file containing PM data
        
    Returns:
        Normalized pandas DataFrame with standard column names
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If required columns are missing or parsing fails
    """
    logger.info(f"Starting dynamic PM CSV parsing: {file_path}")
    
    if not file_path.exists():
        logger.error(f"PM file not found: {file_path}")
        raise FileNotFoundError(f"PM file not found: {file_path}")
    
    try:
        # Read CSV headers first
        logger.debug("Reading CSV headers for analysis")
        headers_df = pd.read_csv(file_path, nrows=0)
        headers = list(headers_df.columns)
        logger.info(f"Detected {len(headers)} columns: {headers}")
        
        # Initialize dynamic parser
        parser = DynamicPMParser()
        
        # Analyze headers and create mapping
        mapping = parser.analyze_headers(headers)
        
        # Validate required fields
        parser.validate_required_fields(mapping)
        
        # Read full CSV
        logger.debug("Reading full CSV data")
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {len(df)} PM records")
        
        # Apply dynamic mapping (rename columns)
        reverse_mapping = {v: k for k, v in mapping.items()}
        df = df.rename(columns=reverse_mapping)
        logger.debug(f"Applied column renaming: {reverse_mapping}")
        
        # Normalize data types
        df = parser.normalize_data_types(df, mapping)
        
        # Keep only mapped columns plus any unmapped vendor-specific ones
        mapped_cols = list(mapping.keys())
        unmapped_cols = [col for col in df.columns if col not in mapped_cols]
        final_cols = mapped_cols + unmapped_cols
        
        df = df[final_cols]
        logger.info(f"Final DataFrame shape: {df.shape} with columns: {list(df.columns)}")
        
        # Log summary statistics
        logger.info(f"Data summary - Time range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        logger.info(f"Network elements: {df['ne_id'].nunique()}, Ports: {df['port'].nunique()}")
        
        return df
        
    except Exception as e:
        logger.error(f"Failed to parse PM CSV {file_path}: {e}", exc_info=True)
        raise
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from utils.logger import get_logger
from models.schemas import SpanKPI, LightpathKPI

logger = get_logger(__name__)

def compute_span_kpis(pm_df: pd.DataFrame, span_id: str) -> SpanKPI:
    """Compute Key Performance Indicators for an optical span.
    
    Calculates OSNR margin, BER trend, and power imbalance from PM data.
    
    Args:
        pm_df: PM DataFrame for the span
        span_id: Span identifier
        
    Returns:
        SpanKPI object with computed metrics
    """
    kpi = SpanKPI(span_id=span_id)
    
    if pm_df.empty:
        logger.warning(f"No PM data available for span {span_id}")
        return kpi
    
    try:
        # OSNR Margin: difference from threshold (assume 20dB threshold)
        if 'osnr' in pm_df.columns:
            osnr_values = pm_df['osnr'].dropna()
            if not osnr_values.empty:
                min_osnr = osnr_values.min()
                kpi.osnr_margin = min_osnr - 20.0  # dB
        
        # BER Trend Slope: linear regression on post-FEC BER over time
        if 'post_fec_ber' in pm_df.columns and 'timestamp' in pm_df.columns:
            ber_data = pm_df[['timestamp', 'post_fec_ber']].dropna()
            if len(ber_data) > 1:
                # Convert timestamps to hours since start
                start_time = ber_data['timestamp'].min()
                ber_data['hours'] = (ber_data['timestamp'] - start_time).dt.total_seconds() / 3600
                
                # Linear regression
                x = ber_data['hours'].values
                y = np.log10(ber_data['post_fec_ber'].values)  # Log scale for BER
                slope = np.polyfit(x, y, 1)[0]
                kpi.ber_trend_slope = slope
        
        # Power Imbalance: difference between TX and RX power
        if 'tx_power' in pm_df.columns and 'rx_power' in pm_df.columns:
            power_data = pm_df[['tx_power', 'rx_power']].dropna()
            if not power_data.empty:
                avg_tx = power_data['tx_power'].mean()
                avg_rx = power_data['rx_power'].mean()
                kpi.power_imbalance = avg_tx - avg_rx  # dB
        
        logger.debug(f"Computed KPIs for span {span_id}: OSNR_margin={kpi.osnr_margin}, BER_slope={kpi.ber_trend_slope}, Power_imbalance={kpi.power_imbalance}")
        
    except Exception as e:
        logger.error(f"Failed to compute KPIs for span {span_id}: {e}")
    
    return kpi

def compute_lightpath_kpis(lightpath_data: Dict[str, Any]) -> LightpathKPI:
    """Compute end-to-end KPIs for a lightpath.
    
    Aggregates span KPIs into lightpath-level metrics.
    
    Args:
        lightpath_data: Dictionary containing lightpath information
        
    Returns:
        LightpathKPI object
    """
    lightpath_id = lightpath_data['lightpath_id']
    spans = lightpath_data.get('spans', [])
    
    kpi = LightpathKPI(
        lightpath_id=lightpath_id,
        spans=[]
    )
    
    if not spans:
        return kpi
    
    # Aggregate span KPIs
    total_osnr_margin = 0
    span_count = 0
    
    for span in spans:
        span_pm = pd.DataFrame([span['pm_record']])
        span_kpi = compute_span_kpis(span_pm, span['span_id'])
        kpi.spans.append(span_kpi)
        
        if span_kpi.osnr_margin is not None:
            total_osnr_margin += span_kpi.osnr_margin
            span_count += 1
    
    if span_count > 0:
        kpi.total_osnr_margin = total_osnr_margin / span_count
    
    # Placeholder for end-to-end BER calculation
    # In production, this would account for FEC concatenation
    kpi.end_to_end_ber = None  # Requires more complex calculation
    
    logger.info(f"Computed KPIs for lightpath {lightpath_id}: total_OSNR_margin={kpi.total_osnr_margin}")
    return kpi
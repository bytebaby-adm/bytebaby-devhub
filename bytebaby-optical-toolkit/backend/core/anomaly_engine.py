import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from utils.logger import get_logger
from models.schemas import AnomalyAlert

logger = get_logger(__name__)

def detect_anomalies(pm_df: pd.DataFrame, span_id: str) -> List[AnomalyAlert]:
    """Detect optical network anomalies using rule-based analysis.
    
    Implements detection for:
    - Sudden OSNR drops
    - Gradual degradation trends
    - Neighbor span correlations
    
    Args:
        pm_df: PM DataFrame for the span
        span_id: Span identifier
        
    Returns:
        List of detected anomalies
    """
    anomalies = []
    
    if pm_df.empty or len(pm_df) < 2:
        return anomalies
    
    try:
        # Sort by timestamp
        pm_df = pm_df.sort_values('timestamp')
        
        # Sudden OSNR Drop Detection
        if 'osnr' in pm_df.columns:
            osnr_values = pm_df['osnr'].dropna()
            if len(osnr_values) >= 3:
                # Check for sudden drops > 2dB in consecutive measurements
                diffs = osnr_values.diff()
                sudden_drops = diffs < -2.0
                if sudden_drops.any():
                    drop_idx = sudden_drops.idxmax()
                    timestamp = pm_df.loc[drop_idx, 'timestamp']
                    anomalies.append(AnomalyAlert(
                        timestamp=timestamp,
                        span_id=span_id,
                        anomaly_type='sudden_osnr_drop',
                        severity='high',
                        description=f"Sudden OSNR drop of {abs(diffs.loc[drop_idx]):.1f}dB detected",
                        root_cause_hint="Check for fiber cut, amplifier failure, or sudden traffic change"
                    ))
        
        # Gradual Degradation Detection
        if 'osnr' in pm_df.columns and len(pm_df) >= 10:
            osnr_trend = pm_df['osnr'].dropna()
            if len(osnr_trend) >= 10:
                # Linear trend over last 10 points
                x = np.arange(len(osnr_trend))
                slope = np.polyfit(x, osnr_trend.values, 1)[0]
                if slope < -0.1:  # Degrading by >0.1dB per measurement
                    anomalies.append(AnomalyAlert(
                        timestamp=pm_df['timestamp'].max(),
                        span_id=span_id,
                        anomaly_type='gradual_degradation',
                        severity='medium',
                        description=f"Gradual OSNR degradation at {slope:.3f}dB per measurement",
                        root_cause_hint="Monitor for aging fiber, dirty connectors, or component drift"
                    ))
        
        # BER Correlation Check (placeholder for neighbor analysis)
        # In production, this would correlate with adjacent spans
        if 'post_fec_ber' in pm_df.columns:
            ber_values = pm_df['post_fec_ber'].dropna()
            if len(ber_values) > 0 and ber_values.max() > 1e-6:  # BER > 1e-6
                anomalies.append(AnomalyAlert(
                    timestamp=pm_df['timestamp'].max(),
                    span_id=span_id,
                    anomaly_type='correlation',
                    severity='low',
                    description=f"Elevated BER detected: {ber_values.max():.2e}",
                    root_cause_hint="Correlate with neighboring span performance"
                ))
        
        logger.info(f"Detected {len(anomalies)} anomalies for span {span_id}")
        
    except Exception as e:
        logger.error(f"Failed to detect anomalies for span {span_id}: {e}")
    
    return anomalies

def analyze_neighbor_correlation(span_anomalies: Dict[str, List[AnomalyAlert]]) -> List[AnomalyAlert]:
    """Analyze correlations between neighboring spans.
    
    Args:
        span_anomalies: Dictionary mapping span_id to list of anomalies
        
    Returns:
        Additional correlation-based anomalies
    """
    # Placeholder implementation
    # Real implementation would use topology to find neighbors
    correlation_anomalies = []
    
    # Simple example: if multiple spans have anomalies at similar times
    all_timestamps = []
    for anomalies in span_anomalies.values():
        all_timestamps.extend([a.timestamp for a in anomalies])
    
    if len(all_timestamps) > 1:
        # Check for clustered anomalies
        timestamps_sorted = sorted(all_timestamps)
        for i in range(len(timestamps_sorted) - 1):
            if (timestamps_sorted[i+1] - timestamps_sorted[i]) < timedelta(hours=1):
                correlation_anomalies.append(AnomalyAlert(
                    timestamp=timestamps_sorted[i],
                    span_id='multiple_spans',
                    anomaly_type='correlation',
                    severity='medium',
                    description="Multiple spans showing anomalies within 1 hour",
                    root_cause_hint="Check for network-wide issues like power supply problems"
                ))
                break
    
    return correlation_anomalies
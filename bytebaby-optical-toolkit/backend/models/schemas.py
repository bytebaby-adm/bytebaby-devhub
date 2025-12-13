from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class PMRecord(BaseModel):
    """Performance Monitoring record for optical spans."""
    timestamp: datetime
    ne_id: str  # Network Element ID
    port: str
    osnr: Optional[float] = None  # Optical Signal-to-Noise Ratio (dB)
    pre_fec_ber: Optional[float] = None  # Pre-FEC Bit Error Rate
    post_fec_ber: Optional[float] = None  # Post-FEC Bit Error Rate
    rx_power: Optional[float] = None  # Received Power (dBm)
    tx_power: Optional[float] = None  # Transmitted Power (dBm)

class TopologyNode(BaseModel):
    """Node in optical topology (amplifier, ROADM, etc.)."""
    id: str
    type: str  # 'amplifier', 'roadm', 'terminal'
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class TopologyLink(BaseModel):
    """Link between nodes in optical topology."""
    source: str
    target: str
    span_length: Optional[float] = None  # km
    fiber_type: Optional[str] = None  # 'SMF', 'NZDSF', etc.

class Topology(BaseModel):
    """Complete optical network topology."""
    nodes: List[TopologyNode]
    links: List[TopologyLink]

class SpanKPI(BaseModel):
    """Key Performance Indicators for an optical span."""
    span_id: str
    osnr_margin: Optional[float] = None  # dB
    ber_trend_slope: Optional[float] = None  # per hour
    power_imbalance: Optional[float] = None  # dB

class LightpathKPI(BaseModel):
    """KPIs for end-to-end lightpath."""
    lightpath_id: str
    total_osnr_margin: Optional[float] = None
    end_to_end_ber: Optional[float] = None
    spans: List[SpanKPI]

class AnomalyAlert(BaseModel):
    """Anomaly detection result."""
    timestamp: datetime
    span_id: str
    anomaly_type: str  # 'sudden_osnr_drop', 'gradual_degradation', 'correlation'
    severity: str  # 'low', 'medium', 'high'
    description: str
    root_cause_hint: str

class AnalyticsResult(BaseModel):
    """Complete analytics output."""
    lightpaths: List[LightpathKPI]
    anomalies: List[AnomalyAlert]

class ReportSummary(BaseModel):
    """Structured report output."""
    generated_at: datetime
    total_spans: int
    total_lightpaths: int
    critical_anomalies: int
    summary: Dict[str, Any]
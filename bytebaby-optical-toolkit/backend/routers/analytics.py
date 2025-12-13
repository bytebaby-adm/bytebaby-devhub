from fastapi import APIRouter, HTTPException
from typing import List
from pathlib import Path
import pandas as pd
from core.pm_parser import parse_pm_csv
from core.topology_loader import load_topology_from_json
from core.span_stitcher import stitch_pm_to_lightpaths
from core.kpi_engine import compute_lightpath_kpis
from core.anomaly_engine import detect_anomalies, analyze_neighbor_correlation
from models.schemas import AnalyticsResult
from utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

DATA_DIR = Path(__file__).parent.parent.parent / "data"

@router.post("/analyze", response_model=AnalyticsResult)
async def run_analytics(pm_filename: str, topology_filename: str = None):
    """Run complete optical analytics pipeline.
    
    Processes PM data through stitching, KPI computation, and anomaly detection.
    
    Args:
        pm_filename: Name of uploaded PM CSV file
        topology_filename: Optional topology JSON file name
        
    Returns:
        Complete analytics results
    """
    logger.info(f"Starting analytics pipeline for PM file: {pm_filename}, topology: {topology_filename}")
    try:
        # Load PM data
        pm_path = DATA_DIR / "raw_pm" / pm_filename
        if not pm_path.exists():
            logger.error(f"PM file not found: {pm_path}")
            raise HTTPException(status_code=404, detail=f"PM file not found: {pm_filename}")
        
        logger.debug(f"Loading PM data from: {pm_path}")
        pm_df = parse_pm_csv(pm_path)
        logger.info(f"Loaded PM data with {len(pm_df)} records")
        
        # Load topology if provided
        topology = None
        if topology_filename:
            topo_path = DATA_DIR / "topology" / topology_filename
            if topo_path.exists():
                logger.debug(f"Loading topology from: {topo_path}")
                topology = load_topology_from_json(topo_path)
                logger.info("Loaded topology data")
            else:
                logger.warning(f"Topology file not found: {topo_path}")
        
        # Stitch PM data to lightpaths
        logger.debug("Starting PM data stitching to lightpaths")
        lightpaths = stitch_pm_to_lightpaths(pm_df, topology)
        logger.info(f"Stitched {len(lightpaths)} lightpaths from PM data")
        
        # Compute KPIs for each lightpath
        lightpath_kpis = []
        all_anomalies = []
        logger.debug("Starting KPI computation and anomaly detection")
        
        for lightpath in lightpaths:
            logger.debug(f"Processing lightpath: {lightpath['lightpath_id']}")
            kpi = compute_lightpath_kpis(lightpath)
            lightpath_kpis.append(kpi)
            
            # Detect anomalies per span
            for span in lightpath['spans']:
                span_pm = pd.DataFrame([span['pm_record']])
                span_anomalies = detect_anomalies(span_pm, span['span_id'])
                all_anomalies.extend(span_anomalies)
        
        # Analyze neighbor correlations
        logger.debug("Analyzing neighbor span correlations")
        span_anomaly_dict = {}
        for anomaly in all_anomalies:
            if anomaly.span_id not in span_anomaly_dict:
                span_anomaly_dict[anomaly.span_id] = []
            span_anomaly_dict[anomaly.span_id].append(anomaly)
        
        correlation_anomalies = analyze_neighbor_correlation(span_anomaly_dict)
        all_anomalies.extend(correlation_anomalies)
        
        result = AnalyticsResult(
            lightpaths=lightpath_kpis,
            anomalies=all_anomalies
        )
        
        logger.info(f"Analytics complete: {len(lightpath_kpis)} lightpaths analyzed, {len(all_anomalies)} anomalies detected")
        return result
        
    except Exception as e:
        logger.error(f"Analytics failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analytics failed: {str(e)}")

@router.get("/status")
async def get_analytics_status():
    """Get current analytics pipeline status.
    
    Returns:
        Status information
    """
    return {
        "status": "ready",
        "available_pm_files": len(list((DATA_DIR / "raw_pm").glob("*.csv"))) if (DATA_DIR / "raw_pm").exists() else 0,
        "available_topology_files": len(list((DATA_DIR / "topology").glob("*.json"))) if (DATA_DIR / "topology").exists() else 0
    }
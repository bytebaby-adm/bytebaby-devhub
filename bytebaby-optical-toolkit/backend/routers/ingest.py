from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import List
import pandas as pd
from pathlib import Path
import shutil
from core.pm_parser import parse_pm_csv
from utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

DATA_DIR = Path(__file__).parent.parent.parent / "data"

@router.post("/upload")
async def upload_pm_file(file: UploadFile = File(...)):
    """Upload and ingest optical PM data file.
    
    Accepts CSV files containing performance monitoring data.
    Files are stored in the raw_pm directory for processing.
    
    Args:
        file: Uploaded CSV file
        
    Returns:
        JSON response with upload status and file info
    """
    logger.info(f"Starting PM file upload: {file.filename}")
    if not file.filename.endswith('.csv'):
        logger.warning(f"Rejected non-CSV file upload: {file.filename}")
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        # Ensure data directory exists
        raw_pm_dir = DATA_DIR / "raw_pm"
        raw_pm_dir.mkdir(exist_ok=True)
        logger.debug(f"Ensured raw_pm directory exists: {raw_pm_dir}")
        
        file_path = raw_pm_dir / file.filename
        logger.debug(f"Saving file to: {file_path}")
        
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"File saved successfully: {file.filename} ({file_path.stat().st_size} bytes)")
        
        # Validate by parsing
        logger.debug("Starting PM data validation and parsing")
        pm_df = parse_pm_csv(file_path)
        
        logger.info(f"Successfully uploaded and validated PM file: {file.filename} with {len(pm_df)} records")
        logger.debug(f"PM data columns: {list(pm_df.columns)}")
        
        # Get column mapping info from the parser
        from ..core.pm_parser import DynamicPMParser
        parser = DynamicPMParser()
        headers_df = pd.read_csv(file_path, nrows=0)
        headers = list(headers_df.columns)
        mapping = parser.analyze_headers(headers)
        
        return {
            "status": "success",
            "filename": file.filename,
            "records": len(pm_df),
            "columns": list(pm_df.columns),
            "detected_mapping": mapping,
            "vendor_adaptation": {
                "total_headers": len(headers),
                "mapped_fields": len(mapping),
                "unmapped_headers": [h for h in headers if h not in mapping.values()]
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to upload PM file {file.filename}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/files")
async def list_uploaded_files():
    """List all uploaded PM files.
    
    Returns:
        List of uploaded file names
    """
    raw_pm_dir = DATA_DIR / "raw_pm"
    if not raw_pm_dir.exists():
        return {"files": []}
    
    files = [f.name for f in raw_pm_dir.glob("*.csv")]
    return {"files": files}
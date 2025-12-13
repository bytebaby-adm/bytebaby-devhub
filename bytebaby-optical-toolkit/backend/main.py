from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import uvicorn
from routers.ingest import router as ingest_router
from routers.analytics import router as analytics_router
from routers.reports import router as reports_router
from utils.logger import get_logger

logger = get_logger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="Bytebaby Optical Toolkit",
    description="Vendor-agnostic optical analytics platform for DWDM/OTN engineers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Include API routers
app.include_router(ingest_router, prefix="/api", tags=["ingest"])
app.include_router(analytics_router, prefix="/api", tags=["analytics"])
app.include_router(reports_router, prefix="/api", tags=["reports"])

# Mount static files and templates
static_path = Path(__file__).parent.parent / "frontend" / "static"
templates_path = Path(__file__).parent.parent / "frontend" / "templates"

templates = None
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

if templates_path.exists():
    templates = Jinja2Templates(directory=str(templates_path))

@app.get("/")
async def root(request: Request):
    """Root endpoint - serves the main web interface."""
    if templates:
        return templates.TemplateResponse("index.html", {"request": request})
    else:
        return {"message": "Bytebaby Optical Toolkit API", "docs": "/docs"}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}

if __name__ == "__main__":
    logger.info("Starting Bytebaby Optical Toolkit server")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="debug"
    )
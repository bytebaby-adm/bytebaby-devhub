import logging
from typing import Optional

# Configure logging for optical analytics platform
logging.basicConfig(
    level=logging.DEBUG,  # Changed to DEBUG for detailed logs
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Get a logger instance for the specified module.
    
    Args:
        name: Module name, defaults to current module if None
        
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name or __name__)
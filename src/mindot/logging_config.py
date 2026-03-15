"""Logging configuration for MindOT."""
import logging
import sys
from pathlib import Path


def setup_logging(level=logging.INFO, log_file=None):
    """Setup logging configuration.
    
    Args:
        level: Logging level (default: INFO)
        log_file: Optional file path for logging
    """
    handlers = [logging.StreamHandler(sys.stdout)]
    
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )
    
    return logging.getLogger(__name__)


# Default logger
logger = setup_logging()

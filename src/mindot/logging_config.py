"""MindOT logging configuration."""
import logging
import logging.config


def setup_logging(level=logging.INFO):
    """Setup logging for MindOT."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("mindot.log")
        ]
    )


def get_logger(name: str) -> logging.Logger:
    """Get a logger for the given name."""
    return logging.getLogger(name)

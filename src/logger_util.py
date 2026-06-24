"""
Logging Utility Module.

Responsibility:
- Configure system-wide logging.
"""

import logging
from logging.handlers import RotatingFileHandler
import os


def setup_logger(
    name: str = "bearing_inspection",
    log_file: str = "logs/bearing_inspection.log",
    level: int = logging.INFO
) -> logging.Logger:
    """
    Sets up a logger with rotating file and console output.
    
    Args:
        name (str): Name of the logger.
        log_file (str): Path to the log file.
        level (int): Logging level.
        
    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid duplicate handlers if already setup
    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # Console Handler
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        logger.addHandler(ch)
        
        # File Handler (Create directories if missing)
        try:
            log_dir = os.path.dirname(log_file)
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)
            fh = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=3, encoding="utf-8")
            fh.setFormatter(formatter)
            logger.addHandler(fh)
        except Exception as e:
            print(f"Warning: Failed to setup rotating log file handler: {e}")
            
    return logger

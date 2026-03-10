"""
config.py
---------
Configuration and setup utilities for the pipeline.
Includes logging configuration and directory management.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


def ensure_directories() -> dict:
    """
    Create required project directories if they don't exist.

    Returns:
        Dictionary with paths to all directories
    """
    directories = {
        "logs": Path("logs"),
        "data": Path("data"),
        "reports": Path("reports"),
        "visuals": Path("reports/visuals"),
    }

    for name, path in directories.items():
        path.mkdir(parents=True, exist_ok=True)

    return directories


def setup_logging(
    log_file_name: str,
    level: int = logging.INFO,
    console_output: bool = True,
) -> logging.Logger:
    """
    Configure logging for a module with consistent formatting.

    Args:
        log_file_name: Name of the log file (e.g., 'main.log')
        level: Logging level (default: INFO)
        console_output: Whether to also output to console (default: True)

    Returns:
        Configured logger instance
    """
    ensure_directories()

    logger = logging.getLogger(__name__)
    logger.setLevel(level)

    # Clear existing handlers to avoid duplicates
    logger.handlers.clear()

    # Format string for all handlers
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    file_handler = logging.FileHandler(
        Path("logs") / log_file_name,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console handler (optional)
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger


def get_logger(name: str, log_file: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance for a module.

    Args:
        name: Logger name (typically __name__)
        log_file: Optional log file name (e.g., 'processor.log')

    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)

    # Only add handlers if this is the root setup
    if not logger.handlers and log_file:
        setup_logging(log_file)

    return logger

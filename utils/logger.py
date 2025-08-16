"""
Logging utilities for Subgraph Analyst Bot
Provides structured logging configuration
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
from typing import Optional

def setup_logger(
    name: str = "subgraph_analyst",
    log_level: Optional[str] = None,
    log_file: Optional[str] = None,
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    Setup structured logging for the application
    
    Args:
        name: Logger name
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Log file path (if None, uses environment variable)
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup files to keep
    
    Returns:
        Configured logger instance
    """
    
    # Get configuration from environment variables
    if log_level is None:
        log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    
    if log_file is None:
        log_file = os.getenv("LOG_FILE", "subgraph_analyst.log")
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level, logging.INFO))
    
    # Remove existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        fmt='%(asctime)s | %(name)s | %(levelname)s | %(funcName)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation
    try:
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)
    except (OSError, IOError) as e:
        logger.warning(f"Could not create file handler: {e}")
    
    # Error file handler for critical errors
    try:
        error_file = log_file.replace('.log', '_errors.log')
        error_handler = logging.handlers.RotatingFileHandler(
            error_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        logger.addHandler(error_handler)
    except (OSError, IOError) as e:
        logger.warning(f"Could not create error file handler: {e}")
    
    # Log startup information
    logger.info(f"Logger initialized - Level: {log_level}, File: {log_file}")
    logger.info(f"Application started at {datetime.utcnow().isoformat()} UTC")
    
    return logger

def get_logger(name: str = "subgraph_analyst") -> logging.Logger:
    """Get existing logger or create new one"""
    return logging.getLogger(name)

class AnalyticsLogger:
    """Specialized logger for analytics and metrics"""
    
    def __init__(self, logger_name: str = "subgraph_analyst.analytics"):
        self.logger = logging.getLogger(logger_name)
        self._setup_analytics_handler()
    
    def _setup_analytics_handler(self):
        """Setup specialized handler for analytics"""
        analytics_file = os.getenv("ANALYTICS_LOG_FILE", "analytics.log")
        
        try:
            handler = logging.handlers.RotatingFileHandler(
                analytics_file,
                maxBytes=50 * 1024 * 1024,  # 50MB
                backupCount=10,
                encoding='utf-8'
            )
            
            formatter = logging.Formatter(
                fmt='%(asctime)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
            
        except (OSError, IOError) as e:
            main_logger = get_logger()
            main_logger.warning(f"Could not create analytics handler: {e}")
    
    def log_user_interaction(self, user_id: int, command: str, success: bool = True):
        """Log user interaction for analytics"""
        self.logger.info(f"USER_INTERACTION | {user_id} | {command} | {'SUCCESS' if success else 'FAILURE'}")
    
    def log_analysis_request(self, user_id: int, analysis_type: str, duration: float):
        """Log analysis request metrics"""
        self.logger.info(f"ANALYSIS_REQUEST | {user_id} | {analysis_type} | {duration:.2f}s")
    
    def log_mcp_operation(self, operation: str, duration: float, success: bool = True):
        """Log MCP operation metrics"""
        self.logger.info(f"MCP_OPERATION | {operation} | {duration:.2f}s | {'SUCCESS' if success else 'FAILURE'}")
    
    def log_error(self, error_type: str, error_message: str, user_id: Optional[int] = None):
        """Log error for analytics"""
        user_info = f" | {user_id}" if user_id else ""
        self.logger.error(f"ERROR | {error_type} | {error_message}{user_info}")

# Global analytics logger instance
analytics_logger = AnalyticsLogger()

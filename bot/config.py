"""
Configuration management for Subgraph Analyst Bot
Handles environment variables and bot settings
"""

import os
import json
import logging
from typing import Dict, Any, Optional

class BotConfig:
    """Configuration class for bot settings and environment variables"""
    
    def __init__(self):
        """Initialize configuration from environment variables"""
        self.logger = logging.getLogger(__name__)
        
        # Telegram Bot Configuration
        self.telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.webhook_url = os.getenv("WEBHOOK_URL")
        
        # MCP Configuration
        self.mcp_server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8080")
        self.mcp_api_key = os.getenv("MCP_API_KEY", "default_mcp_key")
        self.mcp_timeout = int(os.getenv("MCP_TIMEOUT", "30"))
        
        # Subgraph Configuration
        self.default_subgraph_url = os.getenv("DEFAULT_SUBGRAPH_URL", "https://api.thegraph.com/subgraphs/name/")
        self.max_query_results = int(os.getenv("MAX_QUERY_RESULTS", "100"))
        self.query_timeout = int(os.getenv("QUERY_TIMEOUT", "60"))
        
        # Bot Behavior Configuration
        self.max_message_length = int(os.getenv("MAX_MESSAGE_LENGTH", "4096"))
        self.rate_limit_per_user = int(os.getenv("RATE_LIMIT_PER_USER", "10"))
        self.rate_limit_window = int(os.getenv("RATE_LIMIT_WINDOW", "60"))
        
        # Logging Configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.log_file = os.getenv("LOG_FILE", "subgraph_analyst.log")
        
        # Advanced Settings
        self.enable_analytics = os.getenv("ENABLE_ANALYTICS", "true").lower() == "true"
        self.admin_user_ids = self._parse_admin_ids()
        
        # Validate critical configuration
        self._validate_config()
    
    def _parse_admin_ids(self) -> list:
        """Parse admin user IDs from environment variable"""
        admin_ids_str = os.getenv("ADMIN_USER_IDS", "")
        if not admin_ids_str:
            return []
        
        try:
            return [int(uid.strip()) for uid in admin_ids_str.split(",") if uid.strip()]
        except ValueError as e:
            self.logger.warning(f"Invalid admin user IDs format: {e}")
            return []
    
    def _validate_config(self):
        """Validate critical configuration parameters"""
        if not self.telegram_token:
            raise ValueError("TELEGRAM_BOT_TOKEN is required")
        
        if self.mcp_timeout <= 0:
            raise ValueError("MCP_TIMEOUT must be positive")
        
        if self.max_query_results <= 0:
            raise ValueError("MAX_QUERY_RESULTS must be positive")
        
        if self.query_timeout <= 0:
            raise ValueError("QUERY_TIMEOUT must be positive")
    
    def get_mcp_config(self) -> Dict[str, Any]:
        """Get MCP client configuration"""
        return {
            "server_url": self.mcp_server_url,
            "api_key": self.mcp_api_key,
            "timeout": self.mcp_timeout
        }
    
    def get_subgraph_config(self) -> Dict[str, Any]:
        """Get subgraph analysis configuration"""
        return {
            "default_url": self.default_subgraph_url,
            "max_results": self.max_query_results,
            "timeout": self.query_timeout
        }
    
    def is_admin(self, user_id: int) -> bool:
        """Check if user is an admin"""
        return user_id in self.admin_user_ids
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary (excluding sensitive data)"""
        return {
            "mcp_server_url": self.mcp_server_url,
            "max_query_results": self.max_query_results,
            "query_timeout": self.query_timeout,
            "max_message_length": self.max_message_length,
            "rate_limit_per_user": self.rate_limit_per_user,
            "rate_limit_window": self.rate_limit_window,
            "log_level": self.log_level,
            "enable_analytics": self.enable_analytics
        }

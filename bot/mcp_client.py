"""
MCP (Model Context Protocol) Client for Subgraph Analysis
Handles communication with MCP servers for enhanced subgraph analysis
"""

import asyncio
import aiohttp
import json
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta

class MCPClient:
    """MCP Client for subgraph analysis protocol communication"""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize MCP client with configuration"""
        self.logger = logging.getLogger(__name__)
        self.server_url = config.get("server_url", "http://localhost:8080")
        self.api_key = config.get("api_key", "default_mcp_key")
        self.timeout = config.get("timeout", 30)
        self.session = None
        self.connected = False
        
        # Analysis cache
        self.cache = {}
        self.cache_ttl = timedelta(minutes=5)
        
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.disconnect()
    
    async def connect(self):
        """Establish connection to MCP server"""
        try:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "SubgraphAnalyst-Bot/1.0"
                }
            )
            
            # Test connection
            await self._health_check()
            self.connected = True
            self.logger.info("MCP client connected successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to connect to MCP server: {e}")
            self.connected = False
            raise
    
    async def disconnect(self):
        """Disconnect from MCP server"""
        if self.session:
            await self.session.close()
            self.connected = False
            self.logger.info("MCP client disconnected")
    
    async def _health_check(self) -> bool:
        """Check MCP server health"""
        try:
            if self.session is None:
                raise Exception("Session not initialized")
            async with self.session.get(f"{self.server_url}/health") as response:
                if response.status == 200:
                    return True
                else:
                    raise Exception(f"Health check failed with status {response.status}")
        except Exception as e:
            self.logger.error(f"MCP server health check failed: {e}")
            raise
    
    async def analyze_subgraph(self, subgraph_url: str, query: str, analysis_type: str = "general") -> Dict[str, Any]:
        """Analyze subgraph data using MCP protocol"""
        if not self.connected:
            await self.connect()
        
        # Check cache first
        cache_key = f"{subgraph_url}:{hash(query)}:{analysis_type}"
        cached_result = self._get_cached_result(cache_key)
        if cached_result:
            self.logger.info("Returning cached analysis result")
            return cached_result
        
        try:
            payload = {
                "subgraph_url": subgraph_url,
                "query": query,
                "analysis_type": analysis_type,
                "timestamp": datetime.utcnow().isoformat(),
                "options": {
                    "include_metrics": True,
                    "include_trends": True,
                    "include_recommendations": True
                }
            }
            
            if self.session is None:
                raise Exception("Session not initialized")
            async with self.session.post(
                f"{self.server_url}/analyze/subgraph",
                json=payload
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    
                    # Cache the result
                    self._cache_result(cache_key, result)
                    
                    self.logger.info(f"Subgraph analysis completed successfully")
                    return result
                
                elif response.status == 400:
                    error_data = await response.json()
                    raise ValueError(f"Invalid request: {error_data.get('error', 'Unknown error')}")
                
                elif response.status == 429:
                    raise Exception("Rate limit exceeded. Please try again later.")
                
                else:
                    error_text = await response.text()
                    raise Exception(f"MCP server error ({response.status}): {error_text}")
                    
        except asyncio.TimeoutError:
            raise Exception("Analysis request timed out")
        except Exception as e:
            self.logger.error(f"Subgraph analysis failed: {e}")
            raise
    
    async def get_subgraph_metrics(self, subgraph_url: str) -> Dict[str, Any]:
        """Get basic metrics for a subgraph"""
        if not self.connected:
            await self.connect()
        
        try:
            payload = {
                "subgraph_url": subgraph_url,
                "metrics": ["entity_count", "query_count", "indexing_status", "sync_status"]
            }
            
            if self.session is None:
                raise Exception("Session not initialized")
            async with self.session.post(
                f"{self.server_url}/metrics/subgraph",
                json=payload
            ) as response:
                
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    raise Exception(f"Failed to get metrics ({response.status}): {error_text}")
                    
        except Exception as e:
            self.logger.error(f"Failed to get subgraph metrics: {e}")
            raise
    
    async def validate_subgraph_query(self, query: str) -> Dict[str, Any]:
        """Validate a GraphQL query for subgraph"""
        if not self.connected:
            await self.connect()
        
        try:
            payload = {
                "query": query,
                "validation_level": "strict"
            }
            
            if self.session is None:
                raise Exception("Session not initialized")
            async with self.session.post(
                f"{self.server_url}/validate/query",
                json=payload
            ) as response:
                
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    raise Exception(f"Query validation failed ({response.status}): {error_text}")
                    
        except Exception as e:
            self.logger.error(f"Query validation failed: {e}")
            raise
    
    async def get_analysis_suggestions(self, context: str) -> List[str]:
        """Get analysis suggestions based on context"""
        if not self.connected:
            await self.connect()
        
        try:
            payload = {
                "context": context,
                "suggestion_count": 5
            }
            
            if self.session is None:
                raise Exception("Session not initialized")
            async with self.session.post(
                f"{self.server_url}/suggestions/analysis",
                json=payload
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    return result.get("suggestions", [])
                else:
                    self.logger.warning(f"Failed to get suggestions: {response.status}")
                    return []
                    
        except Exception as e:
            self.logger.error(f"Failed to get analysis suggestions: {e}")
            return []
    
    def _get_cached_result(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get cached analysis result if still valid"""
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if datetime.utcnow() - timestamp < self.cache_ttl:
                return cached_data
            else:
                # Remove expired cache entry
                del self.cache[cache_key]
        return None
    
    def _cache_result(self, cache_key: str, result: Dict[str, Any]):
        """Cache analysis result with timestamp"""
        self.cache[cache_key] = (result, datetime.utcnow())
        
        # Clean up old cache entries (simple cleanup)
        if len(self.cache) > 100:
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k][1])
            del self.cache[oldest_key]
    
    async def get_server_status(self) -> Dict[str, Any]:
        """Get MCP server status and capabilities"""
        if not self.connected:
            try:
                await self.connect()
            except:
                return {"status": "disconnected", "error": "Cannot connect to MCP server"}
        
        try:
            if self.session is None:
                raise Exception("Session not initialized")
            async with self.session.get(f"{self.server_url}/status") as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"status": "error", "code": response.status}
        except Exception as e:
            return {"status": "error", "error": str(e)}

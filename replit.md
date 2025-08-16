# Subgraph Analyst Telegram Bot

## Overview

The Subgraph Analyst Telegram Bot is a Python-based application that provides intelligent analysis of blockchain subgraphs through Telegram. The bot integrates with The Graph protocol to query and analyze subgraph data, utilizing MCP (Model Context Protocol) for enhanced analysis capabilities. Users can interact with the bot through Telegram commands to perform subgraph queries, get analysis insights, and receive structured responses about blockchain data.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Architecture
The system follows a modular architecture with clear separation of concerns:
- **Main Application**: Entry point (`main.py`) that initializes the bot and registers handlers
- **Handler Layer**: Command and message processing (`bot/handlers.py`) that manages user interactions
- **Configuration Management**: Centralized config handling (`bot/config.py`) with environment variable support
- **MCP Integration**: Client for Model Context Protocol communication (`bot/mcp_client.py`)

### Communication Patterns
- **Asynchronous Processing**: Uses Python's asyncio for non-blocking operations
- **Rate Limiting**: Per-user request throttling to prevent abuse
- **Error Handling**: Structured error management with logging
- **Message Formatting**: Telegram-specific formatting with inline keyboards

### Data Flow
1. User sends message/command to Telegram
2. Bot handlers process the request
3. MCP client communicates with analysis servers
4. Subgraph queries are executed against The Graph protocol
5. Results are formatted and returned to user

### Configuration Strategy
Environment-based configuration with sensible defaults:
- Telegram bot credentials and webhook settings
- MCP server connection parameters
- Subgraph query limits and timeouts
- Rate limiting and behavior controls
- Logging configuration

### Caching and Performance
- Analysis result caching with TTL expiration
- Connection pooling for HTTP requests
- Async context managers for resource management
- Rotating log files to manage disk usage

## External Dependencies

### Core Dependencies
- **python-telegram-bot**: Telegram Bot API integration
- **aiohttp**: Asynchronous HTTP client for MCP communication
- **python-dotenv**: Environment variable management

### Blockchain Integration
- **The Graph Protocol**: Subgraph data querying via GraphQL endpoints
- **Default subgraph endpoint**: `https://api.thegraph.com/subgraphs/name/`

### Protocol Integration
- **MCP (Model Context Protocol)**: Analysis enhancement service
- **Default MCP server**: `http://localhost:8080`
- **Authentication**: Bearer token-based API access

### Infrastructure Services
- **Telegram Bot API**: Message handling and user interaction
- **Webhook support**: For production deployment scalability
- **File-based logging**: Structured logging with rotation

### Optional Services
- **Analytics tracking**: User interaction monitoring (configurable)
- **Admin management**: Special user privileges via user ID configuration
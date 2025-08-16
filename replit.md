# Subgraph Analyst Telegram Bot

## Overview

The Subgraph Analyst Telegram Bot is a Python-based application focused on showing the most analyzed subgraphs each day/week as its main feature. The bot provides trending blockchain data insights through Telegram, integrating with The Graph protocol to track and display popular subgraph analytics. Users can discover trending protocols, view top-performing subgraphs by TVL and volume, and access detailed analysis through interactive Telegram commands and inline keyboards.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Architecture
The system follows a modular architecture with clear separation of concerns:
- **Main Application**: Entry point (`main.py`) that initializes the bot and registers handlers
- **Handler Layer**: Command and message processing (`bot/handlers.py`) that manages user interactions and trending data display
- **Configuration Management**: Centralized config handling (`bot/config.py`) with environment variable support
- **MCP Integration**: Client for Model Context Protocol communication (`bot/mcp_client.py`)
- **Trending System**: Built-in trending data management with daily/weekly/top-performing subgraph tracking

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

## Main Features and Commands

### Core Commands
- **/trending** - Main feature: Shows trending subgraphs with daily/weekly analytics
- **/top** - Displays top-performing subgraphs by TVL and volume
- **/analyze** - Analyze specific subgraphs with detailed metrics
- **/start** - Welcome message with trending data navigation
- **/help** - Comprehensive command documentation
- **/status** - Bot and MCP server connectivity status

### Interactive Features
- **Inline Keyboards**: Quick navigation between daily, weekly, and top-performing data
- **One-Click Analysis**: Direct analysis buttons for trending subgraphs
- **Real-time Metrics**: Live query counts, TVL, and volume data display
- **Smart Navigation**: Seamless switching between different trending timeframes

### Trending Data Categories
- **Daily Trending**: Most analyzed subgraphs in the last 24 hours
- **Weekly Trending**: Top performers over the last 7 days  
- **Top Performing**: Subgraphs with highest TVL and trading volume
- **Direct Analysis**: One-click detailed analysis of any trending subgraph
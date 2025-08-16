# Subgraph Analyst Telegram Bot

A Python-powered Telegram bot focused on discovering trending subgraphs and blockchain data insights. The bot integrates with The Graph protocol to track and display the most analyzed subgraphs daily and weekly.

## Features

### Main Features
- 📈 **Trending Subgraphs** - View most analyzed subgraphs daily/weekly
- 🔥 **Top Performing** - Discover subgraphs with highest TVL and volume
- 📊 **Detailed Analysis** - Get insights and metrics for any subgraph
- ⚡ **Real-time Data** - Live query counts, TVL, and volume metrics
- 🎯 **One-Click Analysis** - Direct analysis from trending lists

### Commands
- `/start` - Welcome message with trending navigation
- `/trending` - Show trending subgraphs with timeframe options
- `/top` - View top-performing subgraphs by TVL and volume
- `/analyze` - Analyze specific subgraphs
- `/help` - Comprehensive command documentation
- `/status` - Bot and MCP server connectivity status

## Technology Stack

- **Python 3.11+** - Core runtime
- **python-telegram-bot** - Telegram Bot API integration
- **aiohttp** - Asynchronous HTTP client for MCP communication
- **python-dotenv** - Environment variable management
- **asyncio** - Asynchronous programming support

## Architecture

```
├── bot/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── handlers.py        # Command and callback handlers
│   └── mcp_client.py      # Model Context Protocol client
├── utils/
│   ├── __init__.py
│   └── logger.py          # Logging utilities
├── main.py                # Application entry point
├── pyproject.toml         # Project dependencies
└── .env.example           # Environment variables template
```

## Setup

### 1. Prerequisites
- Python 3.11 or higher
- Telegram Bot Token from [@BotFather](https://t.me/BotFather)

### 2. Environment Variables
Create a `.env` file based on `.env.example`:

```bash
TELEGRAM_BOT_TOKEN=your_bot_token_here
MCP_SERVER_URL=http://localhost:8080
MCP_API_KEY=your_mcp_api_key
```

### 3. Installation
```bash
pip install python-telegram-bot python-dotenv aiohttp
```

### 4. Running the Bot
```bash
python main.py
```

## Usage

1. Start a chat with your bot on Telegram
2. Use `/start` to see the welcome message with trending options
3. Click "📈 Trending Today" to see most analyzed subgraphs
4. Click any "📊 Analyze" button for detailed subgraph insights
5. Use navigation buttons to switch between daily, weekly, and top-performing views

## Configuration

The bot supports the following configuration options in `.env`:

- `TELEGRAM_BOT_TOKEN` - Required: Your Telegram bot token
- `MCP_SERVER_URL` - Optional: MCP server endpoint (default: http://localhost:8080)
- `MCP_API_KEY` - Optional: MCP server authentication key
- `LOG_LEVEL` - Optional: Logging level (default: INFO)
- `RATE_LIMIT_REQUESTS` - Optional: Requests per minute per user (default: 10)

## Development

### Project Structure
The bot follows a modular architecture:
- **Handler Layer**: Processes commands and user interactions
- **Configuration Layer**: Manages environment variables and settings
- **MCP Integration**: Communicates with Model Context Protocol servers
- **Trending System**: Tracks and displays popular subgraph analytics

### Adding New Features
1. Add command handlers in `bot/handlers.py`
2. Register commands in `main.py`
3. Update trending data in `_initialize_trending_data()` method
4. Add new callback handlers for interactive buttons

### Logging
The bot uses structured logging with automatic log rotation:
- Application logs: `subgraph_analyst.log`
- Error logs: `subgraph_analyst_errors.log`
- Analytics logs: `analytics.log`

## Trending Data

The bot tracks trending subgraphs across three categories:

### Daily Trending
Most queried subgraphs in the last 24 hours with real-time query counts and percentage changes.

### Weekly Trending
Top-performing subgraphs over 7 days showing sustained popularity and growth trends.

### Top Performing
Subgraphs with highest Total Value Locked (TVL) and 24-hour trading volume for DeFi protocols.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please create an issue in the GitHub repository or contact the development team.
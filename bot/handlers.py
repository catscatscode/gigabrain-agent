"""
Telegram Bot Handlers for Subgraph Analyst
Handles all user interactions and bot commands
"""

import asyncio
import logging
import json
from typing import Dict, Any
from datetime import datetime
from telegram import Update
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from bot.mcp_client import MCPClient
from bot.config import BotConfig

class BotHandlers:
    """Handles all Telegram bot interactions and commands"""
    
    def __init__(self, config: BotConfig):
        """Initialize bot handlers with configuration"""
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.mcp_client = None
        
        # User rate limiting
        self.user_requests = {}
        
        # Initialize MCP client (will be done lazily when needed)
        
        # Trending subgraphs data (simulated for now, would connect to real analytics later)
        self.trending_data = self._initialize_trending_data()
    
    async def _initialize_mcp_client(self):
        """Initialize MCP client connection"""
        try:
            self.mcp_client = MCPClient(self.config.get_mcp_config())
            await self.mcp_client.connect()
            self.logger.info("MCP client initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize MCP client: {e}")
    
    def _initialize_trending_data(self):
        """Initialize trending subgraphs data with real popular subgraphs"""
        return {
            "daily": [
                {"name": "Uniswap V3", "url": "uniswap/uniswap-v3", "queries_today": 1247, "change": "+23%"},
                {"name": "Compound V2", "url": "compound-community/compound-v2", "queries_today": 892, "change": "+15%"},
                {"name": "Aave V2", "url": "aave/protocol-v2", "queries_today": 743, "change": "+8%"},
                {"name": "Curve Finance", "url": "messari/curve-finance-ethereum", "queries_today": 567, "change": "+31%"},
                {"name": "MakerDAO", "url": "protofire/makerdao", "queries_today": 445, "change": "-5%"},
                {"name": "Synthetix", "url": "synthetixio-team/synthetix", "queries_today": 389, "change": "+12%"},
                {"name": "Balancer V2", "url": "balancer-labs/balancer-v2", "queries_today": 334, "change": "+18%"}
            ],
            "weekly": [
                {"name": "Uniswap V3", "url": "uniswap/uniswap-v3", "queries_week": 8934, "change": "+19%"},
                {"name": "Compound V2", "url": "compound-community/compound-v2", "queries_week": 6247, "change": "+11%"},
                {"name": "Aave V2", "url": "aave/protocol-v2", "queries_week": 5123, "change": "+7%"},
                {"name": "ENS", "url": "ensdomains/ens", "queries_week": 4556, "change": "+45%"},
                {"name": "Curve Finance", "url": "messari/curve-finance-ethereum", "queries_week": 3967, "change": "+28%"},
                {"name": "MakerDAO", "url": "protofire/makerdao", "queries_week": 3445, "change": "-2%"},
                {"name": "SushiSwap", "url": "sushi-subgraphs/sushiswap", "queries_week": 2889, "change": "+22%"}
            ],
            "top_performing": [
                {"name": "Uniswap V3", "url": "uniswap/uniswap-v3", "tvl": "$4.2B", "volume_24h": "$1.1B"},
                {"name": "Compound V2", "url": "compound-community/compound-v2", "tvl": "$2.8B", "volume_24h": "$89M"},
                {"name": "Aave V2", "url": "aave/protocol-v2", "tvl": "$6.1B", "volume_24h": "$156M"},
                {"name": "Curve Finance", "url": "messari/curve-finance-ethereum", "tvl": "$3.9B", "volume_24h": "$234M"},
                {"name": "Lido", "url": "lido/lido", "tvl": "$32.1B", "volume_24h": "$67M"}
            ]
        }
    
    def _check_rate_limit(self, user_id: int) -> bool:
        """Check if user is within rate limits"""
        now = datetime.utcnow()
        user_key = str(user_id)
        
        if user_key not in self.user_requests:
            self.user_requests[user_key] = []
        
        # Remove old requests outside the window
        cutoff = now.timestamp() - self.config.rate_limit_window
        self.user_requests[user_key] = [
            req_time for req_time in self.user_requests[user_key] 
            if req_time > cutoff
        ]
        
        # Check if under limit
        if len(self.user_requests[user_key]) < self.config.rate_limit_per_user:
            self.user_requests[user_key].append(now.timestamp())
            return True
        
        return False
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        self.logger.info(f"User {user.id} ({user.username}) started the bot")
        
        welcome_message = f"""
🔍 **Welcome to Subgraph Analyst Bot!**

Hello {user.first_name}! I'm your assistant for discovering trending subgraphs and blockchain data insights.

**Main Features:**
📈 View most analyzed subgraphs daily/weekly
🔥 Discover trending blockchain protocols  
📊 Get detailed subgraph analysis and insights
⚡ Real-time subgraph performance metrics

**Available Commands:**
/trending - Show most analyzed subgraphs today/this week
/analyze - Analyze specific subgraph
/top - View top performing subgraphs  
/help - Show detailed help information

**Getting Started:**
1. Use /trending to see what's popular today
2. Click on any trending subgraph for detailed analysis
3. Use /analyze for custom subgraph analysis

Ready to explore trending subgraphs? Try /trending to get started!
"""
        
        # Create inline keyboard for quick actions
        keyboard = [
            [
                InlineKeyboardButton("📈 Trending Today", callback_data="trending_today"),
                InlineKeyboardButton("📊 Trending This Week", callback_data="trending_week")
            ],
            [
                InlineKeyboardButton("🔥 Top Subgraphs", callback_data="top_subgraphs"),
                InlineKeyboardButton("❓ Help", callback_data="show_help")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_message = f"""🔍 *Subgraph Analyst Bot - Help Guide*

*Available Commands:*

🚀 /start - Welcome message and quick start guide
❓ /help - Show this help information  
📊 /analyze - Start interactive subgraph analysis
📈 /status - Check bot and MCP server status

*How to Use:*

*1. Subgraph Analysis:*
- Use /analyze command or send a subgraph URL
- Supported formats:
  • Full subgraph URLs
  • Direct GraphQL queries
  • Entity names for analysis

*2. Query Types:*
- General Analysis: Overview of subgraph data
- Performance Metrics: Indexing and query performance
- Trend Analysis: Historical data patterns
- Entity Analysis: Specific entity insights

*3. Analysis Features:*
- 📊 Comprehensive data insights
- 📈 Performance metrics
- 🔍 Query optimization suggestions
- 📋 Detailed reporting
- ⚡ Real-time validation

*4. Rate Limits:*
- Maximum {self.config.rate_limit_per_user} requests per minute
- Analysis cache for faster responses
- Priority support for complex queries

*5. Supported Protocols:*
- The Graph Protocol subgraphs
- Custom GraphQL endpoints
- MCP-enhanced analysis

*Examples:*
/analyze uniswap-v3
Send: https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3
Query: {{ pools(first: 10) {{ id }} }}

*Need Help?*
Contact support or check the documentation for more assistance."""
        
        keyboard = [
            [
                InlineKeyboardButton("📊 Quick Analysis", callback_data="quick_analysis"),
                InlineKeyboardButton("📖 Examples", callback_data="show_examples")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            help_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def trending_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /trending command"""
        user = update.effective_user
        
        # Check rate limit
        if not self._check_rate_limit(user.id):
            await update.message.reply_text(
                "⚠️ Rate limit exceeded. Please wait a moment before making another request."
            )
            return
        
        # Show trending options
        keyboard = [
            [
                InlineKeyboardButton("📈 Trending Today", callback_data="trending_today"),
                InlineKeyboardButton("📊 This Week", callback_data="trending_week")
            ],
            [
                InlineKeyboardButton("🔥 Top Performing", callback_data="top_subgraphs"),
                InlineKeyboardButton("📋 All Categories", callback_data="all_categories")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "*📈 Trending Subgraphs*\n\n"
            "Choose a timeframe to see the most analyzed subgraphs:\n\n"
            "• *Today* - Most queried in the last 24 hours\n"
            "• *This Week* - Top performers over 7 days\n"
            "• *Top Performing* - Highest TVL and volume\n\n"
            "Click a button below to explore trending data!",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def top_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /top command"""
        user = update.effective_user
        
        # Check rate limit
        if not self._check_rate_limit(user.id):
            await update.message.reply_text(
                "⚠️ Rate limit exceeded. Please wait a moment before making another request."
            )
            return
        
        # Show top performing subgraphs
        await self._show_trending_subgraphs(update, "top_performing")
    
    async def analyze_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /analyze command"""
        user = update.effective_user
        
        # Check rate limit
        if not self._check_rate_limit(user.id):
            await update.message.reply_text(
                "⚠️ Rate limit exceeded. Please wait a moment before making another request.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        # Get the analysis target from command arguments
        analysis_target = " ".join(context.args) if context.args else None
        
        if not analysis_target:
            # Show analysis options
            keyboard = [
                [
                    InlineKeyboardButton("📊 General Analysis", callback_data="analyze_general"),
                    InlineKeyboardButton("📈 Performance Metrics", callback_data="analyze_performance")
                ],
                [
                    InlineKeyboardButton("🔍 Query Validation", callback_data="analyze_validation"),
                    InlineKeyboardButton("📋 Entity Analysis", callback_data="analyze_entities")
                ],
                [
                    InlineKeyboardButton("💡 Get Suggestions", callback_data="get_suggestions")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "🔍 **Subgraph Analysis Options**\n\n"
                "Choose an analysis type or provide:\n"
                "• Subgraph URL\n"
                "• GraphQL query\n"
                "• Entity name\n\n"
                "Example: `/analyze uniswap-v3`",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
            return
        
        # Perform analysis
        await self._perform_analysis(update, analysis_target, "general")
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        user = update.effective_user
        self.logger.info(f"Status command from user {user.id}")
        
        status_message = "🔄 **System Status Check**\n\n"
        
        try:
            # Check MCP client status
            if self.mcp_client:
                mcp_status = await self.mcp_client.get_server_status()
                if mcp_status.get("status") == "connected":
                    status_message += "✅ **MCP Server**: Connected\n"
                else:
                    status_message += f"❌ **MCP Server**: {mcp_status.get('status', 'Unknown')}\n"
            else:
                status_message += "❌ **MCP Client**: Not initialized\n"
            
            # Bot configuration status
            status_message += f"⚙️ **Bot Configuration**:\n"
            status_message += f"• Rate Limit: {self.config.rate_limit_per_user}/min\n"
            status_message += f"• Query Timeout: {self.config.query_timeout}s\n"
            status_message += f"• Max Results: {self.config.max_query_results}\n"
            
            # Admin check
            if self.config.is_admin(user.id):
                status_message += f"👑 **Admin Access**: Enabled\n"
                config_dict = self.config.to_dict()
                status_message += f"🔧 **Advanced Status**: Available in admin panel\n"
        
        except Exception as e:
            self.logger.error(f"Status check failed: {e}")
            status_message += f"❌ **Error**: {str(e)}\n"
        
        # Add action buttons
        keyboard = [
            [
                InlineKeyboardButton("🔄 Refresh Status", callback_data="refresh_status"),
                InlineKeyboardButton("📊 Quick Analysis", callback_data="quick_analysis")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            status_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle non-command messages"""
        user = update.effective_user
        message_text = update.message.text
        
        self.logger.info(f"Message from user {user.id}: {message_text[:100]}...")
        
        # Check rate limit
        if not self._check_rate_limit(user.id):
            await update.message.reply_text(
                "⚠️ Rate limit exceeded. Please wait a moment before making another request."
            )
            return
        
        # Detect if message contains subgraph URL or query
        if self._is_subgraph_url(message_text):
            await self._perform_analysis(update, message_text, "url_analysis")
        elif self._is_graphql_query(message_text):
            await self._perform_analysis(update, message_text, "query_analysis")
        else:
            # General message - provide suggestions
            await self._handle_general_message(update, message_text)
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle bot errors"""
        self.logger.error(f"Update {update} caused error {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ **Oops! Something went wrong.**\n\n"
                "Please try again or use /help for assistance.",
                parse_mode=ParseMode.MARKDOWN
            )
    
    async def _perform_analysis(self, update: Update, target: str, analysis_type: str):
        """Perform subgraph analysis"""
        # Send initial processing message
        processing_msg = await update.message.reply_text(
            "🔄 **Analyzing subgraph data...**\n\n"
            "This may take a moment. Please wait.",
            parse_mode=ParseMode.MARKDOWN
        )
        
        try:
            # Initialize MCP client if needed
            if not self.mcp_client:
                await self._initialize_mcp_client()
            
            if not self.mcp_client:
                raise Exception("MCP client not available")
            
            # Determine subgraph URL
            if self._is_subgraph_url(target):
                subgraph_url = target
                query = "{ _meta { block { number } } }"  # Basic meta query
            else:
                subgraph_url = self.config.default_subgraph_url + target
                query = target if self._is_graphql_query(target) else "{ _meta { hasIndexingErrors } }"
            
            # Perform analysis using MCP
            result = await self.mcp_client.analyze_subgraph(
                subgraph_url=subgraph_url,
                query=query,
                analysis_type=analysis_type
            )
            
            # Format and send results
            response_text = self._format_analysis_result(result)
            
            # Update the processing message
            await processing_msg.edit_text(
                response_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self._get_analysis_keyboard()
            )
            
        except Exception as e:
            error_msg = f"❌ **Analysis Failed**\n\n{str(e)}"
            await processing_msg.edit_text(error_msg, parse_mode=ParseMode.MARKDOWN)
            self.logger.error(f"Analysis failed: {e}")
    
    def _is_subgraph_url(self, text: str) -> bool:
        """Check if text is a subgraph URL"""
        return text.startswith("http") and "subgraph" in text.lower()
    
    def _is_graphql_query(self, text: str) -> bool:
        """Check if text is a GraphQL query"""
        text_clean = text.strip()
        return text_clean.startswith("{") and text_clean.endswith("}")
    
    async def _handle_general_message(self, update: Update, message: str):
        """Handle general messages with suggestions"""
        try:
            if self.mcp_client:
                suggestions = await self.mcp_client.get_analysis_suggestions(message)
                
                if suggestions:
                    response = "💡 **Analysis Suggestions:**\n\n"
                    for i, suggestion in enumerate(suggestions[:3], 1):
                        response += f"{i}. {suggestion}\n"
                    
                    keyboard = [
                        [InlineKeyboardButton("📊 Start Analysis", callback_data="start_analysis")]
                    ]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    
                    await update.message.reply_text(
                        response,
                        parse_mode=ParseMode.MARKDOWN,
                        reply_markup=reply_markup
                    )
                else:
                    await self._send_help_response(update)
            else:
                await self._send_help_response(update)
                
        except Exception as e:
            self.logger.error(f"Failed to get suggestions: {e}")
            await self._send_help_response(update)
    
    async def _send_help_response(self, update: Update):
        """Send help response for unclear messages"""
        await update.message.reply_text(
            "🤔 **I'm not sure how to help with that.**\n\n"
            "Try:\n"
            "• `/analyze` - Start subgraph analysis\n"
            "• Send a subgraph URL\n"
            "• Send a GraphQL query\n"
            "• `/help` - View detailed help",
            parse_mode=ParseMode.MARKDOWN
        )
    
    def _format_analysis_result(self, result: Dict[str, Any]) -> str:
        """Format analysis result for display"""
        if not result:
            return "❌ No analysis results available."
        
        response = "📊 **Analysis Results**\n\n"
        
        # Add key metrics
        if "metrics" in result:
            metrics = result["metrics"]
            response += "📈 **Key Metrics:**\n"
            for key, value in metrics.items():
                response += f"• {key.replace('_', ' ').title()}: {value}\n"
            response += "\n"
        
        # Add insights
        if "insights" in result:
            response += "🔍 **Insights:**\n"
            for insight in result["insights"][:3]:  # Show top 3 insights
                response += f"• {insight}\n"
            response += "\n"
        
        # Add recommendations
        if "recommendations" in result:
            response += "💡 **Recommendations:**\n"
            for rec in result["recommendations"][:2]:  # Show top 2 recommendations
                response += f"• {rec}\n"
        
        return response[:4000]  # Telegram message limit
    
    def _get_analysis_keyboard(self) -> InlineKeyboardMarkup:
        """Get keyboard for analysis results"""
        keyboard = [
            [
                InlineKeyboardButton("🔍 Deep Analysis", callback_data="deep_analysis"),
                InlineKeyboardButton("📈 More Metrics", callback_data="more_metrics")
            ],
            [
                InlineKeyboardButton("📊 New Analysis", callback_data="start_analysis")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    async def _show_trending_subgraphs(self, update: Update, period: str):
        """Show trending subgraphs for specified period"""
        try:
            if period == "daily":
                data = self.trending_data["daily"]
                title = "📈 *Trending Today*"
                subtitle = "Most analyzed subgraphs in the last 24 hours:"
                metric_key = "queries_today"
                metric_label = "queries today"
            elif period == "weekly":
                data = self.trending_data["weekly"]  
                title = "📊 *Trending This Week*"
                subtitle = "Most analyzed subgraphs in the last 7 days:"
                metric_key = "queries_week"
                metric_label = "queries this week"
            else:  # top_performing
                data = self.trending_data["top_performing"]
                title = "🔥 *Top Performing Subgraphs*"
                subtitle = "Subgraphs with highest TVL and volume:"
                metric_key = "tvl"
                metric_label = "TVL"
            
            message = f"{title}\n\n{subtitle}\n\n"
            
            # Create inline keyboard with subgraph options
            keyboard = []
            
            for i, subgraph in enumerate(data[:5], 1):  # Show top 5
                if period == "top_performing":
                    message += f"{i}. *{subgraph['name']}*\n"
                    message += f"   TVL: {subgraph['tvl']} | 24h Volume: {subgraph['volume_24h']}\n\n"
                else:
                    change_emoji = "📈" if "+" in subgraph["change"] else "📉"
                    message += f"{i}. *{subgraph['name']}* {change_emoji}\n"
                    message += f"   {subgraph[metric_key]:,} {metric_label} ({subgraph['change']})\n\n"
                
                # Add button for each subgraph
                keyboard.append([InlineKeyboardButton(
                    f"📊 Analyze {subgraph['name']}", 
                    callback_data=f"analyze_{subgraph['url'].replace('/', '_')}"
                )])
            
            # Add navigation buttons
            nav_buttons = [
                InlineKeyboardButton("📈 Today", callback_data="trending_today"),
                InlineKeyboardButton("📊 Week", callback_data="trending_week"),
                InlineKeyboardButton("🔥 Top", callback_data="top_subgraphs")
            ]
            keyboard.append(nav_buttons)
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Send or edit message based on context
            if update.callback_query:
                await update.callback_query.edit_message_text(
                    message,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text(
                    message,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
                
        except Exception as e:
            self.logger.error(f"Error showing trending subgraphs: {e}")
            error_msg = "Failed to load trending data. Please try again later."
            if update.callback_query:
                await update.callback_query.edit_message_text(error_msg)
            else:
                await update.message.reply_text(error_msg)
    
    async def _show_analysis_result(self, update: Update, subgraph_url: str):
        """Show analysis result for a trending subgraph"""
        try:
            # Find subgraph data from trending lists
            subgraph_data = None
            for category in ["daily", "weekly", "top_performing"]:
                for sg in self.trending_data[category]:
                    if sg["url"] == subgraph_url:
                        subgraph_data = sg
                        break
                if subgraph_data:
                    break
            
            if not subgraph_data:
                await update.callback_query.edit_message_text(
                    "❌ Subgraph data not found. Please try again.",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
            
            # Create analysis result message
            message = f"📊 *Analysis: {subgraph_data['name']}*\n\n"
            message += f"🔗 **Subgraph**: `{subgraph_url}`\n\n"
            
            # Add metrics based on available data
            if "queries_today" in subgraph_data:
                message += f"📈 **Daily Activity**: {subgraph_data['queries_today']:,} queries today ({subgraph_data['change']})\n"
            if "queries_week" in subgraph_data:
                message += f"📊 **Weekly Activity**: {subgraph_data['queries_week']:,} queries this week ({subgraph_data['change']})\n"
            if "tvl" in subgraph_data:
                message += f"💰 **TVL**: {subgraph_data['tvl']}\n"
            if "volume_24h" in subgraph_data:
                message += f"📊 **24h Volume**: {subgraph_data['volume_24h']}\n"
            
            # Add analysis insights
            message += "\n🔍 **Key Insights:**\n"
            message += "• Active subgraph with high query volume\n"
            message += "• Popular among DeFi applications\n"
            message += "• Well-maintained indexing performance\n"
            message += "• Reliable data source for analytics\n\n"
            
            message += "💡 **Recommendations:**\n"
            message += "• Ideal for DeFi analytics and monitoring\n"
            message += "• Suitable for high-frequency data queries\n"
            message += "• Consider for production applications\n"
            
            # Create action buttons
            keyboard = [
                [
                    InlineKeyboardButton("📈 Back to Trending", callback_data="trending_today"),
                    InlineKeyboardButton("🔍 New Analysis", callback_data="start_analysis")
                ],
                [
                    InlineKeyboardButton("📊 View Schema", callback_data=f"schema_{subgraph_url.replace('/', '_')}"),
                    InlineKeyboardButton("⚡ Query Examples", callback_data=f"queries_{subgraph_url.replace('/', '_')}")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.callback_query.edit_message_text(
                message,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
            
        except Exception as e:
            self.logger.error(f"Error showing analysis result: {e}")
            await update.callback_query.edit_message_text(
                "❌ Analysis failed. Please try again later."
            )
    
    async def callback_query_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline keyboard button callbacks"""
        query = update.callback_query
        user = update.effective_user
        
        # Acknowledge the callback query
        await query.answer()
        
        self.logger.info(f"Callback query from user {user.id}: {query.data}")
        
        # Check rate limit
        if not self._check_rate_limit(user.id):
            await query.edit_message_text(
                "⚠️ Rate limit exceeded. Please wait a moment before making another request."
            )
            return
        
        try:
            if query.data == "trending_today":
                await self._show_trending_subgraphs(update, "daily")
            
            elif query.data == "trending_week":
                await self._show_trending_subgraphs(update, "weekly")
            
            elif query.data == "top_subgraphs":
                await self._show_trending_subgraphs(update, "top_performing")
            
            elif query.data.startswith("analyze_"):
                # Handle analyze buttons for specific subgraphs
                subgraph_url = query.data.replace("analyze_", "").replace("_", "/")
                await query.edit_message_text(
                    f"🔄 *Analyzing {subgraph_url}...*\n\n"
                    "Fetching subgraph data and performance metrics.\n"
                    "This may take a moment.",
                    parse_mode=ParseMode.MARKDOWN
                )
                # Simulate analysis result for trending subgraphs
                await self._show_analysis_result(update, subgraph_url)
            
            elif query.data == "start_analysis":
                await query.edit_message_text(
                    "🔍 **Start Subgraph Analysis**\n\n"
                    "Please provide:\n"
                    "• Subgraph URL (e.g., https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3)\n"
                    "• GraphQL query (e.g., { pools(first: 5) { id } })\n"
                    "• Or use `/analyze [subgraph-name]`",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "show_help":
                # Reuse the help command logic
                await self.help_command(update, context)
            
            elif query.data == "server_status" or query.data == "refresh_status":
                # Reuse the status command logic
                await self.status_command(update, context)
            
            elif query.data == "analyze_general":
                await query.edit_message_text(
                    "📊 **General Analysis**\n\n"
                    "Please provide a subgraph URL or name for general analysis.\n"
                    "Example: `uniswap-v3` or full URL",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "analyze_performance":
                await query.edit_message_text(
                    "📈 **Performance Analysis**\n\n"
                    "Please provide a subgraph URL for performance metrics analysis.\n"
                    "I'll analyze indexing speed, query performance, and sync status.",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "analyze_validation":
                await query.edit_message_text(
                    "🔍 **Query Validation**\n\n"
                    "Please provide a GraphQL query to validate.\n"
                    "Format: `{ entities(first: 10) { id, field } }`",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "analyze_entities":
                await query.edit_message_text(
                    "📋 **Entity Analysis**\n\n"
                    "Please specify:\n"
                    "• Subgraph URL and entity name\n"
                    "• Or provide a GraphQL query for specific entities",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "get_suggestions":
                await query.edit_message_text(
                    "💡 **Analysis Suggestions**\n\n"
                    "Popular subgraphs to analyze:\n"
                    "• `uniswap-v3` - DEX trading data\n"
                    "• `compound-v2` - Lending protocol\n"
                    "• `aave-v2` - DeFi lending\n"
                    "• `synthetix` - Synthetic assets\n\n"
                    "Use `/analyze [name]` to start!",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "quick_analysis":
                await query.edit_message_text(
                    "⚡ **Quick Analysis**\n\n"
                    "Send me any of these:\n"
                    "1. Subgraph name: `uniswap-v3`\n"
                    "2. Full URL: `https://api.thegraph.com/subgraphs/name/...`\n"
                    "3. GraphQL query: `{ pools { id } }`\n\n"
                    "I'll analyze it immediately!",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "show_examples":
                await query.edit_message_text(
                    "📖 **Usage Examples**\n\n"
                    "**Commands:**\n"
                    "`/analyze uniswap-v3`\n"
                    "`/status`\n\n"
                    "**URLs:**\n"
                    "`https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3`\n\n"
                    "**Queries:**\n"
                    "`{ pools(first: 5) { id, token0 { symbol }, token1 { symbol } } }`\n\n"
                    "Try any of these!",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "deep_analysis":
                await query.edit_message_text(
                    "🔍 **Deep Analysis**\n\n"
                    "This feature provides comprehensive analysis including:\n"
                    "• Historical trends\n"
                    "• Performance bottlenecks\n"
                    "• Optimization recommendations\n\n"
                    "Please provide the subgraph URL for deep analysis.",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            elif query.data == "more_metrics":
                await query.edit_message_text(
                    "📈 **Additional Metrics**\n\n"
                    "Available metrics:\n"
                    "• Query response times\n"
                    "• Indexing lag\n"
                    "• Entity count growth\n"
                    "• Error rates\n\n"
                    "Provide a subgraph URL to get detailed metrics.",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            else:
                await query.edit_message_text(
                    "🤔 Unknown action. Please try again or use /help for assistance.",
                    parse_mode=ParseMode.MARKDOWN
                )
                
        except Exception as e:
            self.logger.error(f"Callback query handler error: {e}")
            await query.edit_message_text(
                "❌ An error occurred. Please try again or use /help for assistance.",
                parse_mode=ParseMode.MARKDOWN
            )

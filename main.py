#!/usr/bin/env python3
"""
Subgraph Analyst Telegram Bot
Main entry point for the bot application with MCP integration
"""

import asyncio
import logging
import os
from dotenv import load_dotenv
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from bot.handlers import BotHandlers
from bot.config import BotConfig
from utils.logger import setup_logger

# Load environment variables
load_dotenv()

def main():
    """Main function to start the Subgraph Analyst bot"""
    
    # Setup logging
    logger = setup_logger()
    logger.info("Starting Subgraph Analyst Telegram Bot...")
    
    try:
        # Initialize configuration
        config = BotConfig()
        
        # Validate required environment variables
        if not config.telegram_token:
            raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")
        
        # Create bot application
        application = Application.builder().token(config.telegram_token).build()
        
        # Initialize bot handlers
        handlers = BotHandlers(config)
        
        # Register command handlers
        application.add_handler(CommandHandler("start", handlers.start_command))
        application.add_handler(CommandHandler("help", handlers.help_command))
        application.add_handler(CommandHandler("trending", handlers.trending_command))
        application.add_handler(CommandHandler("top", handlers.top_command))
        application.add_handler(CommandHandler("analyze", handlers.analyze_command))
        application.add_handler(CommandHandler("status", handlers.status_command))
        
        # Register message handler for subgraph queries
        application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            handlers.handle_message
        ))
        
        # Register callback query handler for inline keyboard buttons
        application.add_handler(CallbackQueryHandler(handlers.callback_query_handler))
        
        # Error handler
        application.add_error_handler(handlers.error_handler)
        
        logger.info("Bot handlers registered successfully")
        
        # Start the bot
        logger.info("Starting bot polling...")
        application.run_polling(
            drop_pending_updates=True
        )
        
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        raise

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"Fatal error: {e}")

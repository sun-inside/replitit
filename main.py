#!/usr/bin/env python3
"""
Telegram Checklist Bot
A bot for creating, managing, and sharing interactive checklists
"""

import os
import logging
import asyncio
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters

from bot.handlers import (
    start_command,
    help_command,
    create_checklist_command,
    list_checklists_command,
    add_item_command,
    share_checklist_command,
    button_callback,
    handle_text_message
)

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Start the bot."""
    # Get bot token from environment variable
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set!")
        return

    # Create the Application
    application = Application.builder().token(bot_token).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("create", create_checklist_command))
    application.add_handler(CommandHandler("list", list_checklists_command))
    application.add_handler(CommandHandler("add", add_item_command))
    application.add_handler(CommandHandler("share", share_checklist_command))

    # Add callback query handler for inline keyboards
    application.add_handler(CallbackQueryHandler(button_callback))

    # Add message handler for text messages (for handling multi-step operations)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))

    # Start the bot
    logger.info("Starting bot...")
    application.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == '__main__':
    main()

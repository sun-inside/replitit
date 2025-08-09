# Overview

This is a Telegram Checklist Bot built in Python that allows users to create, manage, and share interactive checklists through Telegram's messaging interface. The bot provides a conversational way to manage todo lists with features like item toggling, sharing between users, and real-time updates through inline keyboards.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
The application is built using the python-telegram-bot library, following an event-driven architecture with command handlers and callback query handlers. The main application sets up handlers for various bot commands (/start, /create, /list, etc.) and processes user interactions through callback queries from inline keyboards.

## Data Storage
Uses an in-memory storage system with no persistent database. Data is stored in Python dictionaries and dataclasses, making it suitable for development and testing but not production environments. The storage includes:
- Checklists with unique IDs, names, owners, and items
- Checklist items with completion status and timestamps
- User session states for multi-step operations

## User Interface
Implements Telegram's inline keyboards for interactive checklist management. Users can:
- Toggle checklist items by clicking buttons
- Navigate between different checklists
- Add new items through conversational flows
- Share checklists with other users

## State Management
Maintains user session states to handle multi-step operations like creating checklists or adding items. This allows the bot to remember context between messages and provide a smooth conversational experience.

## Modular Design
The codebase is organized into separate modules:
- `handlers.py` - Command and callback processing logic
- `keyboards.py` - UI component builders for inline keyboards
- `storage.py` - Data models and storage operations
- `main.py` - Application entry point and handler registration

# External Dependencies

## Telegram Bot API
- **python-telegram-bot** library for bot framework and API interactions
- Requires TELEGRAM_BOT_TOKEN environment variable for authentication
- Uses webhook or polling for receiving updates from Telegram servers

## Runtime Dependencies
- Python 3.x runtime environment
- Standard library modules: os, logging, asyncio, typing, dataclasses, datetime, json
- No external database or cloud services required

## Development Tools
- Built for deployment on platforms supporting Python applications
- Logging configured for monitoring and debugging
- Environment variable configuration for bot token management
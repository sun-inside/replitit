"""
Command and callback handlers for the Telegram Checklist Bot
"""

import logging
from typing import Dict, Any
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from bot.storage import storage, Checklist
from bot.keyboards import (
    build_checklist_keyboard,
    build_checklists_list_keyboard,
    build_confirmation_keyboard,
    build_share_keyboard,
    build_cancel_keyboard
)

logger = logging.getLogger(__name__)

# User states for multi-step operations
USER_STATE_CREATING_CHECKLIST = "creating_checklist"
USER_STATE_ADDING_ITEM = "adding_item"
USER_STATE_SHARING = "sharing"

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /start command"""
    user = update.effective_user
    welcome_message = (
        f"👋 Hello {user.first_name}!\n\n"
        "Welcome to the **Checklist Bot**! 📋\n\n"
        "I can help you create, manage, and share interactive checklists.\n\n"
        "**Available commands:**\n"
        "• /create - Create a new checklist\n"
        "• /list - View your checklists\n"
        "• /add - Add item to a checklist\n"
        "• /share - Share a checklist with others\n"
        "• /help - Show help information\n\n"
        "Get started by creating your first checklist with /create!"
    )
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /help command"""
    help_message = (
        "🤖 **Checklist Bot Help**\n\n"
        "**Commands:**\n"
        "• `/start` - Welcome message and overview\n"
        "• `/create` - Create a new checklist\n"
        "• `/list` - View all your checklists\n"
        "• `/add` - Add an item to a checklist\n"
        "• `/share` - Share a checklist with other users\n"
        "• `/help` - Show this help message\n\n"
        "**How to use:**\n"
        "1. Create a checklist with a custom name\n"
        "2. Add items to your checklist\n"
        "3. Tap items to mark them as complete/incomplete\n"
        "4. Share checklists with friends or colleagues\n"
        "5. Everyone can interact with shared checklists\n\n"
        "**Tips:**\n"
        "• Use inline buttons for quick interactions\n"
        "• Shared checklists update in real-time\n"
        "• You can view progress at a glance\n\n"
        "Need help? Just type a command to get started!"
    )
    
    await update.message.reply_text(help_message, parse_mode='Markdown')

async def create_checklist_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /create command"""
    user_id = update.effective_user.id
    
    # Check if user provided a name in the command
    if context.args:
        checklist_name = " ".join(context.args)
        checklist_id = storage.create_checklist(checklist_name, user_id)
        
        message = (
            f"✅ **Checklist Created!**\n\n"
            f"📋 **Name:** {checklist_name}\n"
            f"🆔 **ID:** {checklist_id}\n\n"
            f"Your checklist is ready! Use /add to add items or /list to view all your checklists."
        )
        await update.message.reply_text(message, parse_mode='Markdown')
    else:
        # Ask for checklist name
        storage.set_user_state(user_id, "current_state", USER_STATE_CREATING_CHECKLIST)
        keyboard = build_cancel_keyboard()
        
        message = (
            "📋 **Create New Checklist**\n\n"
            "Please send me the name for your new checklist:"
        )
        await update.message.reply_text(message, parse_mode='Markdown', reply_markup=keyboard)

async def list_checklists_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /list command"""
    user_id = update.effective_user.id
    checklists = storage.get_user_checklists(user_id)
    
    if not checklists:
        message = (
            "📭 **No Checklists Found**\n\n"
            "You don't have any checklists yet.\n"
            "Use /create to create your first checklist!"
        )
        await update.message.reply_text(message, parse_mode='Markdown')
        return
    
    keyboard = build_checklists_list_keyboard(checklists)
    
    message = (
        f"📋 **Your Checklists** ({len(checklists)})\n\n"
        "Select a checklist to view and interact with it:"
    )
    
    await update.message.reply_text(message, parse_mode='Markdown', reply_markup=keyboard)

async def add_item_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /add command"""
    user_id = update.effective_user.id
    checklists = storage.get_user_checklists(user_id)
    
    if not checklists:
        message = (
            "📭 **No Checklists Available**\n\n"
            "You need to create a checklist first before adding items.\n"
            "Use /create to create a new checklist!"
        )
        await update.message.reply_text(message, parse_mode='Markdown')
        return
    
    if len(checklists) == 1:
        # If user has only one checklist, proceed directly
        checklist = checklists[0]
        storage.set_user_state(user_id, "current_state", USER_STATE_ADDING_ITEM)
        storage.set_user_state(user_id, "target_checklist", checklist.id)
        
        keyboard = build_cancel_keyboard()
        message = (
            f"➕ **Add Item to '{checklist.name}'**\n\n"
            "Please send me the text for the new item:"
        )
        await update.message.reply_text(message, parse_mode='Markdown', reply_markup=keyboard)
    else:
        # Let user choose which checklist to add to
        keyboard = []
        for checklist in checklists:
            button_text = f"📋 {checklist.name}"
            callback_data = f"add_item_{checklist.id}"
            keyboard.append([InlineKeyboardButton(button_text, callback_data=callback_data)])
        
        keyboard_markup = InlineKeyboardMarkup(keyboard)
        
        message = (
            "➕ **Add Item**\n\n"
            "Select which checklist you want to add an item to:"
        )
        await update.message.reply_text(message, parse_mode='Markdown', reply_markup=keyboard_markup)

async def share_checklist_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /share command"""
    user_id = update.effective_user.id
    checklists = [cl for cl in storage.get_user_checklists(user_id) if cl.owner_id == user_id]
    
    if not checklists:
        message = (
            "📭 **No Checklists to Share**\n\n"
            "You don't own any checklists to share.\n"
            "Use /create to create a new checklist first!"
        )
        await update.message.reply_text(message, parse_mode='Markdown')
        return
    
    keyboard = []
    for checklist in checklists:
        button_text = f"📋 {checklist.name}"
        callback_data = f"share_{checklist.id}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=callback_data)])
    
    keyboard_markup = InlineKeyboardMarkup(keyboard)
    
    message = (
        "🔗 **Share Checklist**\n\n"
        "Select which checklist you want to share:"
    )
    await update.message.reply_text(message, parse_mode='Markdown', reply_markup=keyboard_markup)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    data = query.data
    
    try:
        if data.startswith("view_"):
            await handle_view_checklist(query, data, user_id)
        elif data.startswith("toggle_"):
            await handle_toggle_item(query, data, user_id)
        elif data.startswith("add_item_"):
            await handle_add_item_callback(query, data, user_id)
        elif data.startswith("share_"):
            await handle_share_callback(query, data, user_id)
        elif data == "create_new":
            await handle_create_new_callback(query, user_id)
        elif data == "cancel_operation":
            await handle_cancel_operation(query, user_id)
        else:
            await query.edit_message_text("❌ Unknown action. Please try again.")
    
    except Exception as e:
        logger.error(f"Error handling callback {data}: {e}")
        await query.edit_message_text("❌ An error occurred. Please try again.")

async def handle_view_checklist(query, data: str, user_id: int):
    """Handle viewing a checklist"""
    checklist_id = data.split("_", 1)[1]
    
    if not storage.can_user_access_checklist(user_id, checklist_id):
        await query.edit_message_text("❌ You don't have access to this checklist.")
        return
    
    checklist = storage.get_checklist(checklist_id)
    if not checklist:
        await query.edit_message_text("❌ Checklist not found.")
        return
    
    # Build checklist display
    completed_count = sum(1 for item in checklist.items if item.completed)
    total_count = len(checklist.items)
    progress_bar = "▓" * completed_count + "░" * (total_count - completed_count) if total_count > 0 else "░"
    
    owner_info = "👤 Owner: You" if checklist.owner_id == user_id else "👤 Shared with you"
    shared_info = f"👥 Shared with {len(checklist.shared_with)} users" if checklist.shared_with else ""
    
    message = (
        f"📋 **{checklist.name}**\n\n"
        f"📊 Progress: {completed_count}/{total_count} completed\n"
        f"{'📈 ' + progress_bar if total_count > 0 else '📝 No items yet'}\n\n"
        f"{owner_info}\n"
        f"{shared_info}\n"
    )
    
    if not checklist.items:
        message += "\n💡 This checklist is empty. Add some items to get started!"
    
    keyboard = build_checklist_keyboard(checklist, user_id)
    await query.edit_message_text(message, parse_mode='Markdown', reply_markup=keyboard)

async def handle_toggle_item(query, data: str, user_id: int):
    """Handle toggling checklist item completion"""
    parts = data.split("_")
    checklist_id = parts[1]
    item_id = parts[2]
    
    if not storage.can_user_access_checklist(user_id, checklist_id):
        await query.edit_message_text("❌ You don't have access to this checklist.")
        return
    
    if storage.toggle_item_completion(checklist_id, item_id):
        # Refresh the checklist view
        await handle_view_checklist(query, f"view_{checklist_id}", user_id)
    else:
        await query.edit_message_text("❌ Failed to update item.")

async def handle_add_item_callback(query, data: str, user_id: int):
    """Handle add item button callback"""
    checklist_id = data.split("_", 2)[2]
    
    if not storage.can_user_access_checklist(user_id, checklist_id):
        await query.edit_message_text("❌ You don't have access to this checklist.")
        return
    
    storage.set_user_state(user_id, "current_state", USER_STATE_ADDING_ITEM)
    storage.set_user_state(user_id, "target_checklist", checklist_id)
    
    checklist = storage.get_checklist(checklist_id)
    keyboard = build_cancel_keyboard()
    
    message = (
        f"➕ **Add Item to '{checklist.name}'**\n\n"
        "Please send me the text for the new item:"
    )
    await query.edit_message_text(message, parse_mode='Markdown', reply_markup=keyboard)

async def handle_share_callback(query, data: str, user_id: int):
    """Handle share checklist callback"""
    checklist_id = data.split("_", 1)[1]
    checklist = storage.get_checklist(checklist_id)
    
    if not checklist or checklist.owner_id != user_id:
        await query.edit_message_text("❌ You can only share checklists you own.")
        return
    
    keyboard = build_share_keyboard(checklist_id)
    
    message = (
        f"🔗 **Share '{checklist.name}'**\n\n"
        "Choose how you want to share this checklist:"
    )
    await query.edit_message_text(message, parse_mode='Markdown', reply_markup=keyboard)

async def handle_create_new_callback(query, user_id: int):
    """Handle create new checklist callback"""
    storage.set_user_state(user_id, "current_state", USER_STATE_CREATING_CHECKLIST)
    keyboard = build_cancel_keyboard()
    
    message = (
        "📋 **Create New Checklist**\n\n"
        "Please send me the name for your new checklist:"
    )
    await query.edit_message_text(message, parse_mode='Markdown', reply_markup=keyboard)

async def handle_cancel_operation(query, user_id: int):
    """Handle cancel operation"""
    storage.clear_user_state(user_id)
    
    message = (
        "❌ **Operation Cancelled**\n\n"
        "You can start over anytime with:\n"
        "• /create - Create a new checklist\n"
        "• /list - View your checklists\n"
        "• /add - Add items to checklists"
    )
    await query.edit_message_text(message, parse_mode='Markdown')

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages based on user state"""
    user_id = update.effective_user.id
    text = update.message.text.strip()
    current_state = storage.get_user_state(user_id, "current_state")
    
    if current_state == USER_STATE_CREATING_CHECKLIST:
        await handle_creating_checklist(update, text, user_id)
    elif current_state == USER_STATE_ADDING_ITEM:
        await handle_adding_item(update, text, user_id)
    elif current_state == USER_STATE_SHARING:
        await handle_sharing_input(update, text, user_id)
    else:
        # No active state, provide help
        message = (
            "🤔 I'm not sure what you want to do.\n\n"
            "Try one of these commands:\n"
            "• /create - Create a checklist\n"
            "• /list - View your checklists\n"
            "• /add - Add items\n"
            "• /help - Get help"
        )
        await update.message.reply_text(message)

async def handle_creating_checklist(update: Update, name: str, user_id: int):
    """Handle checklist creation with provided name"""
    if len(name) > 100:
        await update.message.reply_text("❌ Checklist name is too long. Please keep it under 100 characters.")
        return
    
    if len(name) < 1:
        await update.message.reply_text("❌ Checklist name cannot be empty. Please provide a valid name.")
        return
    
    checklist_id = storage.create_checklist(name, user_id)
    storage.clear_user_state(user_id)
    
    message = (
        f"✅ **Checklist Created!**\n\n"
        f"📋 **Name:** {name}\n"
        f"🆔 **ID:** {checklist_id}\n\n"
        f"Your checklist is ready! Use /add to add items or /list to view all your checklists."
    )
    await update.message.reply_text(message, parse_mode='Markdown')

async def handle_adding_item(update: Update, item_text: str, user_id: int):
    """Handle adding item to checklist"""
    checklist_id = storage.get_user_state(user_id, "target_checklist")
    
    if not checklist_id:
        storage.clear_user_state(user_id)
        await update.message.reply_text("❌ Session expired. Please try again with /add.")
        return
    
    if len(item_text) > 200:
        await update.message.reply_text("❌ Item text is too long. Please keep it under 200 characters.")
        return
    
    if len(item_text) < 1:
        await update.message.reply_text("❌ Item text cannot be empty. Please provide valid text.")
        return
    
    if storage.add_item_to_checklist(checklist_id, item_text):
        checklist = storage.get_checklist(checklist_id)
        storage.clear_user_state(user_id)
        
        message = (
            f"✅ **Item Added!**\n\n"
            f"📋 **Checklist:** {checklist.name}\n"
            f"📝 **Item:** {item_text}\n\n"
            f"Use /list to view your updated checklist!"
        )
        await update.message.reply_text(message, parse_mode='Markdown')
    else:
        storage.clear_user_state(user_id)
        await update.message.reply_text("❌ Failed to add item. Checklist may not exist.")

async def handle_sharing_input(update: Update, input_text: str, user_id: int):
    """Handle sharing input (user ID or username)"""
    checklist_id = storage.get_user_state(user_id, "target_checklist")
    
    if not checklist_id:
        storage.clear_user_state(user_id)
        await update.message.reply_text("❌ Session expired. Please try again.")
        return
    
    try:
        # Try to parse as user ID
        target_user_id = int(input_text)
        
        if target_user_id == user_id:
            await update.message.reply_text("❌ You cannot share a checklist with yourself.")
            return
        
        if storage.share_checklist(checklist_id, target_user_id):
            checklist = storage.get_checklist(checklist_id)
            storage.clear_user_state(user_id)
            
            message = (
                f"✅ **Checklist Shared!**\n\n"
                f"📋 **Checklist:** {checklist.name}\n"
                f"👤 **Shared with User ID:** {target_user_id}\n\n"
                f"They can now view and interact with this checklist!"
            )
            await update.message.reply_text(message, parse_mode='Markdown')
        else:
            storage.clear_user_state(user_id)
            await update.message.reply_text("❌ Failed to share checklist.")
    
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid input. Please provide a valid user ID (number).\n\n"
            "💡 Tip: Ask the person to send you their user ID, or ask them to start a chat with this bot first."
        )

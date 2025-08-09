"""
Inline keyboard builders for the Telegram Checklist Bot
"""

from typing import List, Optional
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from bot.storage import Checklist, ChecklistItem

def build_checklist_keyboard(checklist: Checklist, user_id: int) -> InlineKeyboardMarkup:
    """Build an inline keyboard for a checklist"""
    keyboard = []
    
    # Add buttons for each checklist item
    for item in checklist.items:
        status_icon = "✅" if item.completed else "⬜"
        button_text = f"{status_icon} {item.text}"
        callback_data = f"toggle_{checklist.id}_{item.id}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=callback_data)])
    
    # Add action buttons
    action_buttons = []
    
    # Add item button
    action_buttons.append(InlineKeyboardButton("➕ Add Item", callback_data=f"add_item_{checklist.id}"))
    
    # Share button (only for owner)
    if checklist.owner_id == user_id:
        action_buttons.append(InlineKeyboardButton("🔗 Share", callback_data=f"share_{checklist.id}"))
    
    if action_buttons:
        keyboard.append(action_buttons)
    
    # Refresh button
    keyboard.append([InlineKeyboardButton("🔄 Refresh", callback_data=f"view_{checklist.id}")])
    
    return InlineKeyboardMarkup(keyboard)

def build_checklists_list_keyboard(checklists: List[Checklist]) -> InlineKeyboardMarkup:
    """Build an inline keyboard for listing checklists"""
    keyboard = []
    
    for checklist in checklists:
        completed_count = sum(1 for item in checklist.items if item.completed)
        total_count = len(checklist.items)
        progress = f"({completed_count}/{total_count})"
        
        button_text = f"📋 {checklist.name} {progress}"
        callback_data = f"view_{checklist.id}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=callback_data)])
    
    # Add create new checklist button
    keyboard.append([InlineKeyboardButton("➕ Create New Checklist", callback_data="create_new")])
    
    return InlineKeyboardMarkup(keyboard)

def build_confirmation_keyboard(action: str, checklist_id: str) -> InlineKeyboardMarkup:
    """Build a confirmation keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("✅ Yes", callback_data=f"confirm_{action}_{checklist_id}"),
            InlineKeyboardButton("❌ No", callback_data=f"cancel_{action}_{checklist_id}")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def build_share_keyboard(checklist_id: str) -> InlineKeyboardMarkup:
    """Build a keyboard for sharing options"""
    keyboard = [
        [InlineKeyboardButton("👤 Share with User", callback_data=f"share_user_{checklist_id}")],
        [InlineKeyboardButton("🔗 Get Share Link", callback_data=f"share_link_{checklist_id}")],
        [InlineKeyboardButton("⬅️ Back", callback_data=f"view_{checklist_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)

def build_back_keyboard(checklist_id: str) -> InlineKeyboardMarkup:
    """Build a simple back button keyboard"""
    keyboard = [
        [InlineKeyboardButton("⬅️ Back to Checklist", callback_data=f"view_{checklist_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)

def build_cancel_keyboard() -> InlineKeyboardMarkup:
    """Build a cancel operation keyboard"""
    keyboard = [
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_operation")]
    ]
    return InlineKeyboardMarkup(keyboard)

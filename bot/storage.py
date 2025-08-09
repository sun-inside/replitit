"""
Data storage manager for the Telegram Checklist Bot
Handles in-memory storage of checklists and user data
"""

import json
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class ChecklistItem:
    """Represents a single item in a checklist"""
    id: str
    text: str
    completed: bool = False
    created_at: str = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class Checklist:
    """Represents a checklist with multiple items"""
    id: str
    name: str
    owner_id: int
    items: List[ChecklistItem]
    shared_with: List[int]
    created_at: str = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

class DataStorage:
    """Manages all data storage operations for the bot"""
    
    def __init__(self):
        # In-memory storage
        self.checklists: Dict[str, Checklist] = {}
        self.user_states: Dict[int, Dict[str, Any]] = {}
        self.checklist_counter = 0
        self.item_counter = 0

    def generate_checklist_id(self) -> str:
        """Generate a unique checklist ID"""
        self.checklist_counter += 1
        return f"checklist_{self.checklist_counter}"

    def generate_item_id(self) -> str:
        """Generate a unique item ID"""
        self.item_counter += 1
        return f"item_{self.item_counter}"

    def create_checklist(self, name: str, owner_id: int) -> str:
        """Create a new checklist"""
        checklist_id = self.generate_checklist_id()
        checklist = Checklist(
            id=checklist_id,
            name=name,
            owner_id=owner_id,
            items=[],
            shared_with=[]
        )
        self.checklists[checklist_id] = checklist
        logger.info(f"Created checklist {checklist_id} for user {owner_id}")
        return checklist_id

    def get_checklist(self, checklist_id: str) -> Optional[Checklist]:
        """Get a checklist by ID"""
        return self.checklists.get(checklist_id)

    def get_user_checklists(self, user_id: int) -> List[Checklist]:
        """Get all checklists owned by or shared with a user"""
        user_checklists = []
        for checklist in self.checklists.values():
            if checklist.owner_id == user_id or user_id in checklist.shared_with:
                user_checklists.append(checklist)
        return user_checklists

    def add_item_to_checklist(self, checklist_id: str, item_text: str) -> bool:
        """Add an item to a checklist"""
        checklist = self.get_checklist(checklist_id)
        if not checklist:
            return False

        item_id = self.generate_item_id()
        item = ChecklistItem(id=item_id, text=item_text)
        checklist.items.append(item)
        logger.info(f"Added item {item_id} to checklist {checklist_id}")
        return True

    def toggle_item_completion(self, checklist_id: str, item_id: str) -> bool:
        """Toggle the completion status of a checklist item"""
        checklist = self.get_checklist(checklist_id)
        if not checklist:
            return False

        for item in checklist.items:
            if item.id == item_id:
                item.completed = not item.completed
                logger.info(f"Toggled item {item_id} completion to {item.completed}")
                return True
        return False

    def share_checklist(self, checklist_id: str, target_user_id: int) -> bool:
        """Share a checklist with another user"""
        checklist = self.get_checklist(checklist_id)
        if not checklist:
            return False

        if target_user_id not in checklist.shared_with:
            checklist.shared_with.append(target_user_id)
            logger.info(f"Shared checklist {checklist_id} with user {target_user_id}")
        return True

    def can_user_access_checklist(self, user_id: int, checklist_id: str) -> bool:
        """Check if a user can access a checklist"""
        checklist = self.get_checklist(checklist_id)
        if not checklist:
            return False
        return checklist.owner_id == user_id or user_id in checklist.shared_with

    def set_user_state(self, user_id: int, state_key: str, state_value: Any):
        """Set a state value for a user"""
        if user_id not in self.user_states:
            self.user_states[user_id] = {}
        self.user_states[user_id][state_key] = state_value

    def get_user_state(self, user_id: int, state_key: str) -> Any:
        """Get a state value for a user"""
        return self.user_states.get(user_id, {}).get(state_key)

    def clear_user_state(self, user_id: int, state_key: str = None):
        """Clear user state (specific key or all)"""
        if user_id in self.user_states:
            if state_key:
                self.user_states[user_id].pop(state_key, None)
            else:
                self.user_states[user_id] = {}

    def delete_checklist(self, checklist_id: str) -> bool:
        """Delete a checklist"""
        if checklist_id in self.checklists:
            del self.checklists[checklist_id]
            logger.info(f"Deleted checklist {checklist_id}")
            return True
        return False

    def get_statistics(self) -> Dict[str, int]:
        """Get basic statistics about the stored data"""
        total_checklists = len(self.checklists)
        total_items = sum(len(checklist.items) for checklist in self.checklists.values())
        total_users = len(set(
            [checklist.owner_id for checklist in self.checklists.values()] +
            [user_id for checklist in self.checklists.values() for user_id in checklist.shared_with]
        ))
        
        return {
            "total_checklists": total_checklists,
            "total_items": total_items,
            "total_users": total_users
        }

# Global storage instance
storage = DataStorage()

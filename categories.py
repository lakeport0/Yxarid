"""
Kategoriyalar klaviaturalari
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict, Any


def get_categories_menu() -> ReplyKeyboardMarkup:
    """Kategoriyalar menyusi"""
    keyboard = [
        [
            KeyboardButton(text="➕ Kategoriya qo'shish"),
            KeyboardButton(text="📋 Kategoriyalar ro'yxati")
        ],
        [
            KeyboardButton(text="✏️ Kategoriyani tahrirlash"),
            KeyboardButton(text="🗑️ Kategoriyani o'chirish")
        ],
        [
            KeyboardButton(text="⬅️ Asosiy menyu")
        ]
    ]
    
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )


def get_categories_list_keyboard(categories: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Kategoriyalar ro'yxati klaviaturasi"""
    keyboard = []
    
    for category in categories:
        keyboard.append([
            InlineKeyboardButton(
                text=f"🗂 {category['name']}",
                callback_data=f"view_category:{category['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="main_menu")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

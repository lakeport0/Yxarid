"""
Firmalar klaviaturalari
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict, Any


def get_firms_menu() -> ReplyKeyboardMarkup:
    """Firmalar menyusi"""
    keyboard = [
        [
            KeyboardButton(text="➕ Firma qo'shish"),
            KeyboardButton(text="📋 Firmalar ro'yxati")
        ],
        [
            KeyboardButton(text="🔍 Firma qidirish"),
            KeyboardButton(text="✏️ Firmani tahrirlash")
        ],
        [
            KeyboardButton(text="🗑️ Firmani o'chirish"),
            KeyboardButton(text="⬅️ Asosiy menyu")
        ]
    ]
    
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )


def get_firm_actions_keyboard(firm_id: int) -> InlineKeyboardMarkup:
    """Firma amallar klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"edit_firm:{firm_id}"),
            InlineKeyboardButton(text="🗑️ O'chirish", callback_data=f"delete_firm:{firm_id}")
        ],
        [
            InlineKeyboardButton(text="📦 Mahsulotlar", callback_data=f"firm_products:{firm_id}")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="firms_list")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_firms_list_keyboard(firms: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Firmalar ro'yxati klaviaturasi"""
    keyboard = []
    
    for firm in firms:
        keyboard.append([
            InlineKeyboardButton(
                text=f"{firm['name']}",
                callback_data=f"view_firm:{firm['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="main_menu")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

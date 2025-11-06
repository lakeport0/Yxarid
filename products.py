"""
Mahsulotlar klaviaturalari
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict, Any


def get_products_menu() -> ReplyKeyboardMarkup:
    """Mahsulotlar menyusi"""
    keyboard = [
        [
            KeyboardButton(text="➕ Mahsulot qo'shish"),
            KeyboardButton(text="📋 Mahsulotlar ro'yxati")
        ],
        [
            KeyboardButton(text="🔍 Mahsulot qidirish"),
            KeyboardButton(text="✏️ Mahsulotni tahrirlash")
        ],
        [
            KeyboardButton(text="🗑️ Mahsulotni o'chirish"),
            KeyboardButton(text="⬅️ Asosiy menyu")
        ]
    ]
    
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )


def get_product_actions_keyboard(product_id: int) -> InlineKeyboardMarkup:
    """Mahsulot amallar klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"edit_product:{product_id}"),
            InlineKeyboardButton(text="🗑️ O'chirish", callback_data=f"delete_product:{product_id}")
        ],
        [
            InlineKeyboardButton(text="🛒 Harid qilish", callback_data=f"purchase_product:{product_id}")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="products_list")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_products_pagination_keyboard(products: List[Dict[str, Any]], 
                                     page: int = 0, 
                                     per_page: int = 10) -> InlineKeyboardMarkup:
    """Mahsulotlar sahifalash klaviaturasi"""
    keyboard = []
    
    # Mahsulotlar tugmalari
    start_idx = page * per_page
    end_idx = min(start_idx + per_page, len(products))
    
    for product in products[start_idx:end_idx]:
        keyboard.append([
            InlineKeyboardButton(
                text=f"{product['name']} - {product.get('price', 0):,.0f} so'm",
                callback_data=f"view_product:{product['id']}"
            )
        ])
    
    # Sahifalash tugmalari
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"products_page:{page-1}")
        )
    
    if end_idx < len(products):
        nav_buttons.append(
            InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"products_page:{page+1}")
        )
    
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    # Ortga tugmasi
    keyboard.append([
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="main_menu")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_product_edit_keyboard() -> ReplyKeyboardMarkup:
    """Mahsulot tahrirlash klaviaturasi"""
    keyboard = [
        [
            KeyboardButton(text="📝 Nomini o'zgartirish"),
            KeyboardButton(text="💰 Narxini o'zgartirish")
        ],
        [
            KeyboardButton(text="🗂 Kategoriyasini o'zgartirish"),
            KeyboardButton(text="🏢 Firmani o'zgartirish")
        ],
        [
            KeyboardButton(text="📸 Rasmini o'zgartirish"),
            KeyboardButton(text="📦 Miqdorini o'zgartirish")
        ],
        [
            KeyboardButton(text="✅ Saqlash"),
            KeyboardButton(text="❌ Bekor qilish")
        ]
    ]
    
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )

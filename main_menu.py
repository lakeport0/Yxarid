"""
Asosiy menyu klaviaturasi
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_menu(is_admin: bool = False) -> ReplyKeyboardMarkup:
    """
    Asosiy menyu klaviaturasi
    
    Args:
        is_admin: Foydalanuvchi admin yoki yo'q
    
    Returns:
        ReplyKeyboardMarkup: Klaviatura
    """
    keyboard = [
        [
            KeyboardButton(text="📦 Mahsulotlar"),
            KeyboardButton(text="🏢 Firmalar")
        ],
        [
            KeyboardButton(text="🗂 Kategoriyalar"),
            KeyboardButton(text="🛒 Harid")
        ],
        [
            KeyboardButton(text="🔍 Qidiruv"),
            KeyboardButton(text="📊 Hisobotlar")
        ],
    ]
    
    # Admin uchun qo'shimcha funksiyalar
    if is_admin:
        keyboard.append([
            KeyboardButton(text="📁 Import/Export"),
            KeyboardButton(text="📸 Rasmlar")
        ])
        keyboard.append([
            KeyboardButton(text="⚙️ Sozlamalar"),
            KeyboardButton(text="👥 Foydalanuvchilar")
        ])
    
    # Umumiy tugmalar
    keyboard.append([
        KeyboardButton(text="ℹ️ Yordam"),
        KeyboardButton(text="📊 Statistika")
    ])
    
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Menyudan tanlang..."
    )


def get_admin_menu() -> ReplyKeyboardMarkup:
    """
    Admin menyusi (to'liq)
    
    Returns:
        ReplyKeyboardMarkup: Admin klaviaturasi
    """
    return get_main_menu(is_admin=True)


def get_user_menu() -> ReplyKeyboardMarkup:
    """
    Oddiy foydalanuvchi menyusi
    
    Returns:
        ReplyKeyboardMarkup: Foydalanuvchi klaviaturasi
    """
    return get_main_menu(is_admin=False)
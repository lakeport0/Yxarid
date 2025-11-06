"""
Umumiy klaviaturalar
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_back_keyboard() -> ReplyKeyboardMarkup:
    """Ortga tugmasi"""
    keyboard = [[KeyboardButton(text="⬅️ Ortga")]]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    """Tasdiqlash klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="✅ Ha", callback_data="confirm_yes"),
            InlineKeyboardButton(text="❌ Yo'q", callback_data="confirm_no")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Bekor qilish klaviaturasi"""
    keyboard = [
        [KeyboardButton(text="❌ Bekor qilish")],
        [KeyboardButton(text="⬅️ Asosiy menyu")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_skip_keyboard() -> InlineKeyboardMarkup:
    """O'tkazib yuborish klaviaturasi"""
    keyboard = [
        [InlineKeyboardButton(text="⏭️ O'tkazib yuborish", callback_data="skip")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

"""
Harid klaviaturalari - TO'LIQ VERSIYA
Qidiruv, Excel, va boshqa funksiyalar bilan
"""
from aiogram.types import (
    ReplyKeyboardMarkup, 
    KeyboardButton, 
    InlineKeyboardMarkup, 
    InlineKeyboardButton
)
from typing import List, Dict, Any, Optional


def get_purchase_main_menu() -> InlineKeyboardMarkup:
    """Harid asosiy menyusi (inline versiya)"""
    keyboard = [
        [
            InlineKeyboardButton(text="🆕 Yangi harid", callback_data="purchase_new")
        ],
        [
            InlineKeyboardButton(text="📋 Faol harid", callback_data="purchase_continue")
        ],
        [
            InlineKeyboardButton(text="📊 Harid tarixi", callback_data="purchase_history")
        ],
        [
            InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="back_main")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_purchase_method_keyboard() -> InlineKeyboardMarkup:
    """Harid usulini tanlash klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="📋 Kategoriya orqali", callback_data="purchase_method:manual")
        ],
        [
            InlineKeyboardButton(text="🔍 Qidiruv orqali", callback_data="purchase_method:search")
        ],
        [
            InlineKeyboardButton(text="📄 Excel orqali", callback_data="purchase_method:excel")
        ],
        [
            InlineKeyboardButton(text="◀️ Ortga", callback_data="purchase_back"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data="purchase_cancel")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_firms_keyboard(firms: List[Dict[str, Any]], 
                       callback_prefix: str = "purchase_firm") -> InlineKeyboardMarkup:
    """Firmalar ro'yxati klaviaturasi"""
    keyboard = []
    
    for firm in firms:
        keyboard.append([
            InlineKeyboardButton(
                text=f"🏢 {firm['name']}",
                callback_data=f"{callback_prefix}:{firm['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="◀️ Ortga", callback_data="purchase_back"),
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data="purchase_cancel")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_categories_keyboard(categories: List[Dict[str, Any]], 
                            show_back: bool = True) -> InlineKeyboardMarkup:
    """Kategoriyalar klaviaturasi"""
    keyboard = []
    
    # Kategoriyalarni 2 tadan qilib qo'shish (chiroyli ko'rinish)
    for i in range(0, len(categories), 2):
        row = []
        for category in categories[i:i+2]:
            row.append(
                InlineKeyboardButton(
                    text=f"🗂 {category['name']}",
                    callback_data=f"purchase_category:{category['id']}"
                )
            )
        keyboard.append(row)
    
    # Qo'shimcha tugmalar
    if show_back:
        keyboard.append([
            InlineKeyboardButton(text="◀️ Ortga", callback_data="purchase_back")
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data="purchase_cancel")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_products_keyboard(products: List[Dict[str, Any]], 
                         page: int = 0, 
                         per_page: int = 8) -> InlineKeyboardMarkup:
    """Mahsulotlar klaviaturasi"""
    keyboard = []
    
    # Mahsulotlar
    start_idx = page * per_page
    end_idx = min(start_idx + per_page, len(products))
    
    for product in products[start_idx:end_idx]:
        price_text = f"{product['price']:,.0f}" if product.get('price') else "N/A"
        keyboard.append([
            InlineKeyboardButton(
                text=f"📦 {product['name']} ({price_text} so'm)",
                callback_data=f"purchase_product:{product['id']}"
            )
        ])
    
    # Sahifalash
    total_pages = (len(products) - 1) // per_page + 1
    if total_pages > 1:
        nav_buttons = []
        if page > 0:
            nav_buttons.append(
                InlineKeyboardButton(text="⬅️", callback_data=f"purchase_page:{page-1}")
            )
        nav_buttons.append(
            InlineKeyboardButton(text=f"📄 {page + 1}/{total_pages}", callback_data="purchase_page_info")
        )
        if end_idx < len(products):
            nav_buttons.append(
                InlineKeyboardButton(text="➡️", callback_data=f"purchase_page:{page+1}")
            )
        keyboard.append(nav_buttons)
    
    # Ortga tugmasi
    keyboard.append([
        InlineKeyboardButton(text="◀️ Ortga", callback_data="purchase_back")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_quantity_keyboard(product_id: int) -> InlineKeyboardMarkup:
    """Miqdor tanlash klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="1", callback_data=f"purchase_qty:{product_id}:1"),
            InlineKeyboardButton(text="2", callback_data=f"purchase_qty:{product_id}:2"),
            InlineKeyboardButton(text="3", callback_data=f"purchase_qty:{product_id}:3"),
            InlineKeyboardButton(text="5", callback_data=f"purchase_qty:{product_id}:5")
        ],
        [
            InlineKeyboardButton(text="10", callback_data=f"purchase_qty:{product_id}:10"),
            InlineKeyboardButton(text="15", callback_data=f"purchase_qty:{product_id}:15"),
            InlineKeyboardButton(text="20", callback_data=f"purchase_qty:{product_id}:20"),
            InlineKeyboardButton(text="50", callback_data=f"purchase_qty:{product_id}:50")
        ],
        [
            InlineKeyboardButton(text="✍️ Boshqa miqdor", callback_data=f"purchase_qty_manual:{product_id}")
        ],
        [
            InlineKeyboardButton(text="◀️ Ortga", callback_data="purchase_back")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_search_results_keyboard(products: List[Dict[str, Any]], 
                                page: int = 0, 
                                total_pages: int = 1) -> InlineKeyboardMarkup:
    """Qidiruv natijalari klaviaturasi"""
    keyboard = []
    
    # Mahsulotlar
    for product in products:
        price_text = f"{product['price']:,.0f}" if product.get('price') else "N/A"
        keyboard.append([
            InlineKeyboardButton(
                text=f"📦 {product['name']} ({price_text} so'm)",
                callback_data=f"purchase_search_select:{product['id']}"
            )
        ])
    
    # Sahifalash (agar kerak bo'lsa)
    if total_pages > 1:
        nav_buttons = []
        if page > 0:
            nav_buttons.append(
                InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"search_page:{page-1}")
            )
        nav_buttons.append(
            InlineKeyboardButton(text=f"📄 {page + 1}/{total_pages}", callback_data="search_page_info")
        )
        if page < total_pages - 1:
            nav_buttons.append(
                InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"search_page:{page+1}")
            )
        keyboard.append(nav_buttons)
    
    # Qo'shimcha tugmalar
    keyboard.append([
        InlineKeyboardButton(text="🔍 Yangi qidiruv", callback_data="purchase_new_search"),
        InlineKeyboardButton(text="◀️ Ortga", callback_data="purchase_back")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_purchase_list_keyboard(session_id: int, has_items: bool = False) -> InlineKeyboardMarkup:
    """Harid ro'yxati klaviaturasi"""
    keyboard = []
    
    if has_items:
        keyboard.append([
            InlineKeyboardButton(text="➕ Yana qo'shish", callback_data="purchase_add_more")
        ])
        keyboard.append([
            InlineKeyboardButton(text="✏️ Tahrirlash", callback_data="purchase_edit_list"),
            InlineKeyboardButton(text="🗑️ Tozalash", callback_data=f"purchase_clear:{session_id}")
        ])
        keyboard.append([
            InlineKeyboardButton(text="✅ Yakunlash", callback_data=f"purchase_finish:{session_id}")
        ])
    else:
        keyboard.append([
            InlineKeyboardButton(text="➕ Mahsulot qo'shish", callback_data="purchase_add_first")
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"purchase_cancel:{session_id}")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_purchase_item_actions(item_id: int, session_id: int) -> InlineKeyboardMarkup:
    """Harid elementi amallar klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="➕ Ko'paytirish", callback_data=f"purchase_item_increase:{item_id}"),
            InlineKeyboardButton(text="➖ Kamaytirish", callback_data=f"purchase_item_decrease:{item_id}")
        ],
        [
            InlineKeyboardButton(text="✏️ Miqdorni o'zgartirish", callback_data=f"purchase_edit_qty:{item_id}")
        ],
        [
            InlineKeyboardButton(text="🗑️ O'chirish", callback_data=f"purchase_delete_item:{item_id}")
        ],
        [
            InlineKeyboardButton(text="◀️ Ro'yxatga qaytish", callback_data="purchase_back_to_list")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_confirm_keyboard(session_id: int) -> InlineKeyboardMarkup:
    """Tasdiqlash klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="✅ Ha, yakunlash", callback_data=f"purchase_confirm:{session_id}")
        ],
        [
            InlineKeyboardButton(text="✏️ Tahrirlash", callback_data="purchase_back_to_list")
        ],
        [
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"purchase_cancel:{session_id}")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_purchase_history_keyboard(purchases: List[Dict[str, Any]], 
                                  page: int = 0,
                                  per_page: int = 10) -> InlineKeyboardMarkup:
    """Harid tarixi klaviaturasi"""
    keyboard = []
    
    # Sahifalash
    start_idx = page * per_page
    end_idx = min(start_idx + per_page, len(purchases))
    
    for purchase in purchases[start_idx:end_idx]:
        date = purchase.get('completed_at', 'Noma\'lum')[:10]  # Faqat sana
        total = purchase.get('total_amount', 0)
        
        keyboard.append([
            InlineKeyboardButton(
                text=f"📅 {date} - {total:,.0f} so'm",
                callback_data=f"purchase_history_detail:{purchase['id']}"
            )
        ])
    
    # Sahifalash tugmalari
    total_pages = (len(purchases) - 1) // per_page + 1
    if total_pages > 1:
        nav_buttons = []
        if page > 0:
            nav_buttons.append(
                InlineKeyboardButton(text="⬅️", callback_data=f"purchase_history_page:{page-1}")
            )
        nav_buttons.append(
            InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="purchase_history_info")
        )
        if end_idx < len(purchases):
            nav_buttons.append(
                InlineKeyboardButton(text="➡️", callback_data=f"purchase_history_page:{page+1}")
            )
        keyboard.append(nav_buttons)
    
    keyboard.append([
        InlineKeyboardButton(text="◀️ Ortga", callback_data="back_main")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_excel_template_keyboard() -> InlineKeyboardMarkup:
    """Excel namunasini yuklab olish klaviaturasi"""
    keyboard = [
        [
            InlineKeyboardButton(text="📥 Namuna yuklab olish", callback_data="download_purchase_template")
        ],
        [
            InlineKeyboardButton(text="◀️ Ortga", callback_data="purchase_back")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
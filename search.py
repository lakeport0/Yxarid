"""
Kengaytirilgan qidiruv handlerlari
Mahsulotlarni turli parametrlar bo'yicha qidirish
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from typing import List, Dict, Any

from database import db
from states import ProductStates
from config import logger

search_router = Router()


# ==================== QIDIRUV MENYUSI ====================

@search_router.message(F.text == "🔍 Qidiruv")
async def search_menu(message: Message):
    """Qidiruv asosiy menyusi"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔤 Nom bo'yicha", callback_data="search_by_name")
        ],
        [
            InlineKeyboardButton(text="🗂 Kategoriya bo'yicha", callback_data="search_by_category")
        ],
        [
            InlineKeyboardButton(text="🏢 Firma bo'yicha", callback_data="search_by_firm")
        ],
        [
            InlineKeyboardButton(text="💰 Narx oralig'i bo'yicha", callback_data="search_by_price")
        ],
        [
            InlineKeyboardButton(text="🔍 Kengaytirilgan qidiruv", callback_data="search_advanced")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_main")
        ]
    ])
    
    text = (
        "🔍 <b>Qidiruv bo'limi</b>\n\n"
        "Qidiruv turini tanlang:"
    )
    
    await message.answer(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


# ==================== NOM BO'YICHA QIDIRUV ====================

@search_router.callback_query(F.data == "search_by_name")
async def search_by_name_start(callback: CallbackQuery, state: FSMContext):
    """Nom bo'yicha qidiruv boshlash"""
    await state.set_state(ProductStates.searching)
    await state.update_data(search_type="name")
    
    text = (
        "🔤 <b>Nom bo'yicha qidiruv</b>\n\n"
        "Mahsulot nomini yozing:\n"
        "(Kam emas 3 ta harf)\n\n"
        "❌ Bekor qilish: /cancel"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@search_router.message(ProductStates.searching, F.text)
async def search_by_name_process(message: Message, state: FSMContext):
    """Nom bo'yicha qidirish"""
    query = message.text.strip()
    
    if len(query) < 3:
        await message.answer("❌ Kamida 3 ta harf kiriting!")
        return
    
    data = await state.get_data()
    search_type = data.get('search_type')
    
    if search_type == "name":
        # Nom bo'yicha qidirish
        products = await db.search_products(query, limit=50)
        
        if not products:
            await message.answer(
                f"❌ <b>'{query}'</b> bo'yicha hech narsa topilmadi.\n\n"
                f"Boshqa so'z bilan qidiring.",
                parse_mode="HTML"
            )
            return
        
        await show_search_results(message, products, query)
        await state.clear()


async def show_search_results(message: Message, products: List[Dict[str, Any]], query: str, page: int = 0):
    """Qidiruv natijalarini ko'rsatish"""
    per_page = 10
    total_pages = (len(products) + per_page - 1) // per_page
    
    start_idx = page * per_page
    end_idx = min(start_idx + per_page, len(products))
    
    text = (
        f"🔍 <b>Qidiruv: '{query}'</b>\n"
        f"📦 Topildi: <b>{len(products)}</b> ta\n\n"
    )
    
    for i, product in enumerate(products[start_idx:end_idx], start_idx + 1):
        price = product.get('price', 0)
        category = product.get('category_name', 'Yo\'q')
        firm = product.get('firm_name', 'Yo\'q')
        
        text += (
            f"{i}. <b>{product['name']}</b>\n"
            f"   ├ 💰 {price:,.0f} so'm\n"
            f"   ├ 🗂 {category}\n"
            f"   └ 🏢 {firm}\n\n"
        )
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = []
    
    # Sahifalash
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"search_page:{page-1}")
        )
    
    if total_pages > 1:
        nav_buttons.append(
            InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="search_current_page")
        )
    
    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"search_page:{page+1}")
        )
    
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    # Mahsulotlarni tanlash (birinchi 5 ta)
    for product in products[start_idx:min(start_idx + 5, end_idx)]:
        keyboard.append([
            InlineKeyboardButton(
                text=f"👁 {product['name'][:30]}",
                callback_data=f"view_product:{product['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="🔍 Yangi qidiruv", callback_data="search_by_name")
    ])
    
    kb = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


# ==================== KATEGORIYA BO'YICHA QIDIRUV ====================

@search_router.callback_query(F.data == "search_by_category")
async def search_by_category(callback: CallbackQuery):
    """Kategoriya bo'yicha qidiruv"""
    categories = await db.get_categories()
    
    if not categories:
        await callback.answer("❌ Kategoriyalar yo'q!", show_alert=True)
        return
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = []
    
    for category in categories:
        keyboard.append([
            InlineKeyboardButton(
                text=f"🗂 {category['name']}",
                callback_data=f"search_cat:{category['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_search")
    ])
    
    text = "🗂 <b>Kategoriya tanlang:</b>"
    
    kb = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@search_router.callback_query(F.data.startswith("search_cat:"))
async def search_by_category_results(callback: CallbackQuery):
    """Kategoriya mahsulotlarini ko'rsatish"""
    category_id = int(callback.data.split(":")[1])
    
    products = await db.get_products_by_category(category_id)
    
    if not products:
        await callback.answer("❌ Bu kategoriyada mahsulot yo'q!", show_alert=True)
        return
    
    # Kategoriya nomini olish
    categories = await db.get_categories()
    category = next((c for c in categories if c['id'] == category_id), None)
    category_name = category['name'] if category else "Noma'lum"
    
    text = (
        f"🗂 <b>Kategoriya: {category_name}</b>\n"
        f"📦 Mahsulotlar: <b>{len(products)}</b> ta\n\n"
    )
    
    for i, product in enumerate(products[:20], 1):
        price = product.get('price', 0)
        firm = product.get('firm_name', 'Yo\'q')
        
        text += (
            f"{i}. <b>{product['name']}</b>\n"
            f"   ├ 💰 {price:,.0f} so'm\n"
            f"   └ 🏢 {firm}\n\n"
        )
    
    if len(products) > 20:
        text += f"... va yana {len(products) - 20} ta mahsulot"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="search_by_category")
        ]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ==================== FIRMA BO'YICHA QIDIRUV ====================

@search_router.callback_query(F.data == "search_by_firm")
async def search_by_firm(callback: CallbackQuery):
    """Firma bo'yicha qidiruv"""
    firms = await db.get_firms()
    
    if not firms:
        await callback.answer("❌ Firmalar yo'q!", show_alert=True)
        return
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = []
    
    for firm in firms[:20]:
        keyboard.append([
            InlineKeyboardButton(
                text=f"🏢 {firm['name']}",
                callback_data=f"search_firm:{firm['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_search")
    ])
    
    text = "🏢 <b>Firma tanlang:</b>"
    
    kb = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@search_router.callback_query(F.data.startswith("search_firm:"))
async def search_by_firm_results(callback: CallbackQuery):
    """Firma mahsulotlarini ko'rsatish"""
    firm_id = int(callback.data.split(":")[1])
    
    # Barcha mahsulotlarni olish va firmaga tegishlilarini filtrlash
    products = await db.get_products(limit=10000)
    firm_products = [p for p in products if p.get('firm_id') == firm_id]
    
    if not firm_products:
        await callback.answer("❌ Bu firmada mahsulot yo'q!", show_alert=True)
        return
    
    # Firma nomini olish
    firm = await db.get_firm(firm_id)
    firm_name = firm['name'] if firm else "Noma'lum"
    
    text = (
        f"🏢 <b>Firma: {firm_name}</b>\n"
        f"📦 Mahsulotlar: <b>{len(firm_products)}</b> ta\n\n"
    )
    
    for i, product in enumerate(firm_products[:20], 1):
        price = product.get('price', 0)
        category = product.get('category_name', 'Yo\'q')
        
        text += (
            f"{i}. <b>{product['name']}</b>\n"
            f"   ├ 💰 {price:,.0f} so'm\n"
            f"   └ 🗂 {category}\n\n"
        )
    
    if len(firm_products) > 20:
        text += f"... va yana {len(firm_products) - 20} ta mahsulot"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="search_by_firm")
        ]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ==================== NARX ORALIG'I BO'YICHA ====================

@search_router.callback_query(F.data == "search_by_price")
async def search_by_price_menu(callback: CallbackQuery):
    """Narx oralig'i bo'yicha qidiruv"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💵 0 - 100,000", callback_data="price_range:0:100000")
        ],
        [
            InlineKeyboardButton(text="💰 100,000 - 500,000", callback_data="price_range:100000:500000")
        ],
        [
            InlineKeyboardButton(text="💎 500,000 - 1,000,000", callback_data="price_range:500000:1000000")
        ],
        [
            InlineKeyboardButton(text="👑 1,000,000+", callback_data="price_range:1000000:999999999")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_search")
        ]
    ])
    
    text = "💰 <b>Narx oralig'ini tanlang:</b>"
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@search_router.callback_query(F.data.startswith("price_range:"))
async def search_by_price_results(callback: CallbackQuery):
    """Narx oralig'idagi mahsulotlarni ko'rsatish"""
    parts = callback.data.split(":")
    min_price = int(parts[1])
    max_price = int(parts[2])
    
    # Barcha mahsulotlarni olish
    products = await db.get_products(limit=10000)
    
    # Narx oralig'idagilarni filtrlash
    filtered_products = [
        p for p in products 
        if min_price <= p.get('price', 0) <= max_price
    ]
    
    if not filtered_products:
        await callback.answer("❌ Bu narx oralig'ida mahsulot yo'q!", show_alert=True)
        return
    
    text = (
        f"💰 <b>Narx oralig'i: {min_price:,} - {max_price:,} so'm</b>\n"
        f"📦 Topildi: <b>{len(filtered_products)}</b> ta\n\n"
    )
    
    for i, product in enumerate(filtered_products[:20], 1):
        price = product.get('price', 0)
        category = product.get('category_name', 'Yo\'q')
        
        text += (
            f"{i}. <b>{product['name']}</b>\n"
            f"   ├ 💰 {price:,.0f} so'm\n"
            f"   └ 🗂 {category}\n\n"
        )
    
    if len(filtered_products) > 20:
        text += f"... va yana {len(filtered_products) - 20} ta mahsulot"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="search_by_price")
        ]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ==================== ORTGA QAYTISH ====================

@search_router.callback_query(F.data == "back_to_search")
async def back_to_search(callback: CallbackQuery):
    """Qidiruv menyusiga qaytish"""
    await search_menu(callback.message)
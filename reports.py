"""
Hisobotlar handlerlari
Kunlik, haftalik, oylik hisobotlar
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from datetime import datetime, timedelta
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
import os

from database import db
from config import logger

reports_router = Router()


# ==================== HISOBOTLAR MENYUSI ====================

@reports_router.message(F.text == "📊 Hisobotlar")
async def reports_menu(message: Message):
    """Hisobotlar asosiy menyusi"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📅 Bugungi hisobot", callback_data="report_today")
        ],
        [
            InlineKeyboardButton(text="📆 Haftalik hisobot", callback_data="report_week")
        ],
        [
            InlineKeyboardButton(text="📊 Oylik hisobot", callback_data="report_month")
        ],
        [
            InlineKeyboardButton(text="💰 Narx o'zgarishlari", callback_data="report_price_changes")
        ],
        [
            InlineKeyboardButton(text="🏢 Firmalar statistikasi", callback_data="report_firms")
        ],
        [
            InlineKeyboardButton(text="📦 Mahsulotlar statistikasi", callback_data="report_products")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_main")
        ]
    ])
    
    text = (
        "📊 <b>Hisobotlar bo'limi</b>\n\n"
        "Kerakli hisobotni tanlang:"
    )
    
    await message.answer(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


# ==================== BUGUNGI HISOBOT ====================

@reports_router.callback_query(F.data == "report_today")
async def report_today(callback: CallbackQuery):
    """Bugungi hisobot"""
    await callback.answer("⏳ Hisobot tayyorlanmoqda...", show_alert=False)
    
    today = datetime.now().date()
    
    # Bugungi haridlar
    purchases = await db.get_user_purchase_history(callback.from_user.id, limit=100)
    today_purchases = [p for p in purchases if p.get('completed_at', '')[:10] == str(today)]
    
    # Bugungi narx o'zgarishlari
    price_changes = await db.get_recent_price_changes(limit=100)
    today_changes = [c for c in price_changes if c.get('change_date', '')[:10] == str(today)]
    
    # Bugungi qo'shilgan mahsulotlar
    products = await db.get_products(limit=1000)
    today_products = [p for p in products if p.get('created_at', '')[:10] == str(today)]
    
    text = (
        f"📅 <b>Bugungi hisobot</b>\n"
        f"📆 {today.strftime('%d.%m.%Y')}\n\n"
    )
    
    # Haridlar
    if today_purchases:
        total_amount = sum(p.get('total_amount', 0) for p in today_purchases)
        total_items = sum(p.get('items_count', 0) for p in today_purchases)
        
        text += (
            f"<b>🛒 Haridlar:</b>\n"
            f"├ Sessiyalar: <b>{len(today_purchases)}</b> ta\n"
            f"├ Mahsulotlar: <b>{total_items}</b> ta\n"
            f"└ Summa: <b>{total_amount:,.0f} so'm</b>\n\n"
        )
    else:
        text += "<b>🛒 Haridlar:</b> Yo'q\n\n"
    
    # Narx o'zgarishlari
    if today_changes:
        text += (
            f"<b>💰 Narx o'zgarishlari:</b>\n"
            f"└ Jami: <b>{len(today_changes)}</b> ta\n\n"
        )
    else:
        text += "<b>💰 Narx o'zgarishlari:</b> Yo'q\n\n"
    
    # Yangi mahsulotlar
    if today_products:
        text += (
            f"<b>📦 Yangi mahsulotlar:</b>\n"
            f"└ Qo'shildi: <b>{len(today_products)}</b> ta\n"
        )
    else:
        text += "<b>📦 Yangi mahsulotlar:</b> Yo'q"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📥 Excel'ga yuklash", callback_data="export_today_report")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_reports")
        ]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


# ==================== HAFTALIK HISOBOT ====================

@reports_router.callback_query(F.data == "report_week")
async def report_week(callback: CallbackQuery):
    """Haftalik hisobot"""
    await callback.answer("⏳ Hisobot tayyorlanmoqda...", show_alert=False)
    
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    
    # Haftalik haridlar
    purchases = await db.get_user_purchase_history(callback.from_user.id, limit=500)
    week_purchases = [
        p for p in purchases 
        if week_ago <= datetime.fromisoformat(p.get('completed_at', '2000-01-01')).date() <= today
    ]
    
    # Haftalik narx o'zgarishlari
    price_changes = await db.get_recent_price_changes(limit=500)
    week_changes = [
        c for c in price_changes
        if week_ago <= datetime.fromisoformat(c.get('change_date', '2000-01-01')).date() <= today
    ]
    
    text = (
        f"📆 <b>Haftalik hisobot</b>\n"
        f"📅 {week_ago.strftime('%d.%m')} - {today.strftime('%d.%m.%Y')}\n\n"
    )
    
    if week_purchases:
        total_amount = sum(p.get('total_amount', 0) for p in week_purchases)
        total_items = sum(p.get('items_count', 0) for p in week_purchases)
        avg_per_day = len(week_purchases) / 7
        
        text += (
            f"<b>🛒 Haridlar:</b>\n"
            f"├ Sessiyalar: <b>{len(week_purchases)}</b> ta\n"
            f"├ Mahsulotlar: <b>{total_items}</b> ta\n"
            f"├ Summa: <b>{total_amount:,.0f} so'm</b>\n"
            f"└ O'rtacha (kunlik): <b>{avg_per_day:.1f}</b> ta\n\n"
        )
    else:
        text += "<b>🛒 Haridlar:</b> Yo'q\n\n"
    
    if week_changes:
        text += (
            f"<b>💰 Narx o'zgarishlari:</b>\n"
            f"└ Jami: <b>{len(week_changes)}</b> ta\n"
        )
    else:
        text += "<b>💰 Narx o'zgarishlari:</b> Yo'q"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📥 Excel'ga yuklash", callback_data="export_week_report")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_reports")
        ]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


# ==================== OYLIK HISOBOT ====================

@reports_router.callback_query(F.data == "report_month")
async def report_month(callback: CallbackQuery):
    """Oylik hisobot"""
    await callback.answer("⏳ Hisobot tayyorlanmoqda...", show_alert=False)
    
    today = datetime.now().date()
    month_ago = today - timedelta(days=30)
    
    purchases = await db.get_user_purchase_history(callback.from_user.id, limit=1000)
    month_purchases = [
        p for p in purchases 
        if month_ago <= datetime.fromisoformat(p.get('completed_at', '2000-01-01')).date() <= today
    ]
    
    price_changes = await db.get_recent_price_changes(limit=1000)
    month_changes = [
        c for c in price_changes
        if month_ago <= datetime.fromisoformat(c.get('change_date', '2000-01-01')).date() <= today
    ]
    
    text = (
        f"📊 <b>Oylik hisobot</b>\n"
        f"📅 {month_ago.strftime('%d.%m')} - {today.strftime('%d.%m.%Y')}\n\n"
    )
    
    if month_purchases:
        total_amount = sum(p.get('total_amount', 0) for p in month_purchases)
        total_items = sum(p.get('items_count', 0) for p in month_purchases)
        avg_per_day = len(month_purchases) / 30
        
        text += (
            f"<b>🛒 Haridlar:</b>\n"
            f"├ Sessiyalar: <b>{len(month_purchases)}</b> ta\n"
            f"├ Mahsulotlar: <b>{total_items}</b> ta\n"
            f"├ Summa: <b>{total_amount:,.0f} so'm</b>\n"
            f"└ O'rtacha (kunlik): <b>{avg_per_day:.1f}</b> ta\n\n"
        )
    else:
        text += "<b>🛒 Haridlar:</b> Yo'q\n\n"
    
    if month_changes:
        text += (
            f"<b>💰 Narx o'zgarishlari:</b>\n"
            f"└ Jami: <b>{len(month_changes)}</b> ta\n"
        )
    else:
        text += "<b>💰 Narx o'zgarishlari:</b> Yo'q"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📥 Excel'ga yuklash", callback_data="export_month_report")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_reports")
        ]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


# ==================== FIRMALAR STATISTIKASI ====================

@reports_router.callback_query(F.data == "report_firms")
async def report_firms(callback: CallbackQuery):
    """Firmalar statistikasi"""
    firms = await db.get_firms()
    
    if not firms:
        await callback.answer("❌ Firmalar yo'q!", show_alert=True)
        return
    
    text = "🏢 <b>Firmalar statistikasi</b>\n\n"
    
    for i, firm in enumerate(firms[:10], 1):
        # Firma mahsulotlari
        products = await db.get_products(limit=10000)
        firm_products = [p for p in products if p.get('firm_id') == firm['id']]
        
        text += (
            f"{i}. <b>{firm['name']}</b>\n"
            f"   ├ Mahsulotlar: {len(firm_products)} ta\n"
        )
        
        if firm.get('phone'):
            text += f"   ├ Tel: {firm['phone']}\n"
        
        if firm.get('address'):
            text += f"   └ Manzil: {firm['address']}\n"
        
        text += "\n"
    
    if len(firms) > 10:
        text += f"... va yana {len(firms) - 10} ta firma"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_reports")
        ]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== MAHSULOTLAR STATISTIKASI ====================

@reports_router.callback_query(F.data == "report_products")
async def report_products(callback: CallbackQuery):
    """Mahsulotlar statistikasi"""
    products = await db.get_products(limit=10000)
    
    if not products:
        await callback.answer("❌ Mahsulotlar yo'q!", show_alert=True)
        return
    
    # Statistika
    total_products = len(products)
    products_with_price = [p for p in products if p.get('price', 0) > 0]
    products_with_photo = [p for p in products if p.get('photo_path')]
    
    # Kategoriyalar bo'yicha
    categories = await db.get_categories()
    
    text = (
        f"📦 <b>Mahsulotlar statistikasi</b>\n\n"
        f"<b>Umumiy:</b>\n"
        f"├ Jami: <b>{total_products}</b> ta\n"
        f"├ Narxli: <b>{len(products_with_price)}</b> ta\n"
        f"└ Rasmli: <b>{len(products_with_photo)}</b> ta\n\n"
    )
    
    if products_with_price:
        avg_price = sum(p['price'] for p in products_with_price) / len(products_with_price)
        max_price = max(p['price'] for p in products_with_price)
        min_price = min(p['price'] for p in products_with_price)
        
        text += (
            f"<b>Narxlar:</b>\n"
            f"├ O'rtacha: <b>{avg_price:,.0f} so'm</b>\n"
            f"├ Eng qimmat: <b>{max_price:,.0f} so'm</b>\n"
            f"└ Eng arzon: <b>{min_price:,.0f} so'm</b>\n\n"
        )
    
    if categories:
        text += f"<b>Kategoriyalar:</b> {len(categories)} ta\n"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📥 To'liq hisobot", callback_data="export_products_full_report")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_reports")
        ]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== NARX O'ZGARISHLARI HISOBOTI ====================

@reports_router.callback_query(F.data == "report_price_changes")
async def report_price_changes(callback: CallbackQuery):
    """Narx o'zgarishlari hisoboti"""
    changes = await db.get_recent_price_changes(limit=50)
    
    if not changes:
        await callback.answer("❌ Narx o'zgarishlari yo'q!", show_alert=True)
        return
    
    text = "💰 <b>Narx o'zgarishlari (oxirgi 50 ta)</b>\n\n"
    
    # Statistika
    price_up = [c for c in changes if c.get('new_price', 0) > c.get('old_price', 0)]
    price_down = [c for c in changes if c.get('new_price', 0) < c.get('old_price', 0)]
    
    text += (
        f"<b>Umumiy:</b>\n"
        f"├ Jami o'zgarishlar: <b>{len(changes)}</b> ta\n"
        f"├ Oshgan: <b>{len(price_up)}</b> ta 📈\n"
        f"└ Tushgan: <b>{len(price_down)}</b> ta 📉\n\n"
        f"<b>Oxirgi 10 ta:</b>\n\n"
    )
    
    for i, change in enumerate(changes[:10], 1):
        product_name = change.get('product_name', 'Noma\'lum')
        old_price = change.get('old_price', 0)
        new_price = change.get('new_price', 0)
        date = change.get('change_date', '')[:16]
        
        diff = new_price - old_price
        icon = "📈" if diff > 0 else "📉" if diff < 0 else "➡️"
        
        text += (
            f"{i}. {icon} <b>{product_name}</b>\n"
            f"   └ {old_price:,.0f} → {new_price:,.0f} so'm\n\n"
        )
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📥 To'liq hisobot", callback_data="export_price_changes_report")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_reports")
        ]
    ])
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== ORTGA QAYTISH ====================

@reports_router.callback_query(F.data == "back_to_reports")
async def back_to_reports(callback: CallbackQuery):
    """Hisobotlar menyusiga qaytish"""
    await reports_menu(callback.message)
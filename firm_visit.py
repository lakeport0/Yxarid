"""
Firma ziyorati handlerlari
Firmaga kirish/chiqish vaqtini hisoblash
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from datetime import datetime

from database import db
from keyboards.firms import get_firms_list_keyboard
from config import logger

firm_visit_router = Router()


# ==================== FIRMAGA KIRISH ====================

@firm_visit_router.callback_query(F.data.startswith("enter_firm:"))
async def enter_firm(callback: CallbackQuery):
    """Firmaga kirish"""
    firm_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    # Oldingi firmadan chiqishni tekshirish
    user = await db.get_user(user_id)
    if user and user.get('current_firm_id'):
        # Oldingi firmadan avtomatik chiqish
        await exit_firm_auto(user_id, user['current_firm_id'], user.get('firm_entry_time'))
    
    # Yangi firmaga kirish
    entry_time = datetime.now().isoformat()
    
    # Foydalanuvchi ma'lumotlarini yangilash
    await db.update_user_firm(user_id, firm_id, entry_time)
    
    # Firma ziyoratini yozish
    visit_id = await db.add_firm_visit(user_id, firm_id, entry_time)
    
    firm = await db.get_firm(firm_id)
    
    text = (
        f"✅ <b>Firmaga kirdingiz</b>\n\n"
        f"🏢 Firma: <b>{firm['name']}</b>\n"
        f"⏰ Kirish vaqti: <b>{datetime.now().strftime('%H:%M:%S')}</b>\n\n"
        f"Chiqish uchun <b>'Firmadan chiqish'</b> tugmasini bosing."
    )
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📦 Mahsulotlarni ko'rish", callback_data=f"firm_products:{firm_id}")
        ],
        [
            InlineKeyboardButton(text="🛒 Harid boshlash", callback_data=f"purchase_in_firm:{firm_id}")
        ],
        [
            InlineKeyboardButton(text="🚪 Firmadan chiqish", callback_data="exit_firm")
        ]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ==================== FIRMADAN CHIQISH ====================

@firm_visit_router.callback_query(F.data == "exit_firm")
async def exit_firm(callback: CallbackQuery):
    """Firmadan chiqish"""
    user_id = callback.from_user.id
    
    user = await db.get_user(user_id)
    
    if not user or not user.get('current_firm_id'):
        await callback.answer("❌ Siz hech qaysi firmada emassiz!", show_alert=True)
        return
    
    firm_id = user['current_firm_id']
    entry_time = user.get('firm_entry_time')
    
    if not entry_time:
        await callback.answer("❌ Kirish vaqti topilmadi!", show_alert=True)
        return
    
    # Vaqtni hisoblash
    entry_dt = datetime.fromisoformat(entry_time)
    exit_dt = datetime.now()
    duration = int((exit_dt - entry_dt).total_seconds() / 60)  # Daqiqalarda
    
    # Chiqish vaqtini yozish
    visits = await db.get_user_firm_visits(user_id)
    if visits:
        last_visit = visits[0]
        await db.update_firm_visit_exit(last_visit['id'], exit_dt.isoformat(), duration)
    
    # Foydalanuvchi ma'lumotlarini tozalash
    await db.update_user_firm(user_id, None, None)
    
    firm = await db.get_firm(firm_id)
    
    hours = duration // 60
    minutes = duration % 60
    
    text = (
        f"✅ <b>Firmadan chiqdingiz</b>\n\n"
        f"🏢 Firma: <b>{firm['name']}</b>\n"
        f"⏰ Chiqish vaqti: <b>{exit_dt.strftime('%H:%M:%S')}</b>\n"
        f"⏱ Davomiyligi: <b>{hours}s {minutes}d</b>\n\n"
        f"Rahmat!"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


async def exit_firm_auto(user_id: int, firm_id: int, entry_time: str):
    """Avtomatik firmadan chiqish"""
    if not entry_time:
        return
    
    try:
        entry_dt = datetime.fromisoformat(entry_time)
        exit_dt = datetime.now()
        duration = int((exit_dt - entry_dt).total_seconds() / 60)
        
        visits = await db.get_user_firm_visits(user_id)
        if visits:
            last_visit = visits[0]
            await db.update_firm_visit_exit(last_visit['id'], exit_dt.isoformat(), duration)
    
    except Exception as e:
        logger.error(f"Avtomatik chiqish xatosi: {e}")


# ==================== FIRMA MAHSULOTLARI ====================

@firm_visit_router.callback_query(F.data.startswith("firm_products:"))
async def show_firm_products(callback: CallbackQuery):
    """Firma mahsulotlarini ko'rsatish"""
    firm_id = int(callback.data.split(":")[1])
    
    products = await db.get_products(limit=1000)
    firm_products = [p for p in products if p.get('firm_id') == firm_id]
    
    if not firm_products:
        await callback.answer("❌ Bu firmada mahsulot yo'q!", show_alert=True)
        return
    
    firm = await db.get_firm(firm_id)
    
    text = f"📦 <b>{firm['name']} mahsulotlari:</b>\n\n"
    
    for i, product in enumerate(firm_products[:20], 1):
        price = product.get('price', 0)
        text += f"{i}. <b>{product['name']}</b> - {price:,.0f} so'm\n"
    
    if len(firm_products) > 20:
        text += f"\n... va yana {len(firm_products) - 20} ta mahsulot"
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🛒 Harid qilish", callback_data=f"purchase_in_firm:{firm_id}")
        ],
        [
            InlineKeyboardButton(text="🚪 Firmadan chiqish", callback_data="exit_firm")
        ]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ==================== ZIYORATLAR TARIXI ====================

@firm_visit_router.message(F.text == "📊 Mening ziyoratlarim")
async def my_visits(message: Message):
    """Foydalanuvchi ziyoratlari"""
    visits = await db.get_user_firm_visits(message.from_user.id, limit=10)
    
    if not visits:
        await message.answer("📭 Hozircha firma ziyoratlari yo'q.")
        return
    
    text = "📊 <b>Firma ziyoratlari tarixi:</b>\n\n"
    
    for i, visit in enumerate(visits, 1):
        firm_name = visit.get('firm_name', 'Noma\'lum')
        entry = visit.get('entry_time', '')[:16] if visit.get('entry_time') else 'N/A'
        duration = visit.get('duration', 0)
        
        hours = duration // 60
        minutes = duration % 60
        
        text += (
            f"{i}. <b>{firm_name}</b>\n"
            f"   ├ Kirish: {entry}\n"
            f"   └ Davomiyligi: {hours}s {minutes}d\n\n"
        )
    
    await message.answer(text, parse_mode="HTML")
"""
Narx tarixi handlerlari
Mahsulot narxi o'zgarishlarini kuzatish
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from datetime import datetime

from database import db
from states import ProductStates
from config import logger

price_history_router = Router()


# ==================== NARXNI TAHRIRLASH ====================

@price_history_router.callback_query(F.data.startswith("edit_price:"))
async def edit_price_start(callback: CallbackQuery, state: FSMContext):
    """Narxni tahrirlashni boshlash"""
    product_id = int(callback.data.split(":")[1])
    
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Mahsulot topilmadi!", show_alert=True)
        return
    
    await state.set_state(ProductStates.editing_price)
    await state.update_data(product_id=product_id)
    
    text = (
        f"💰 <b>Narxni tahrirlash</b>\n\n"
        f"📦 Mahsulot: <b>{product['name']}</b>\n"
        f"💰 Joriy narx: <b>{product['price']:,.0f} so'm</b>\n\n"
        f"Yangi narxni kiriting:\n"
        f"❌ Bekor qilish: /cancel"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@price_history_router.message(ProductStates.editing_price, F.text)
async def edit_price_save(message: Message, state: FSMContext):
    """Yangi narxni saqlash"""
    try:
        new_price = float(message.text.replace(",", "").replace(" ", ""))
        
        if new_price <= 0:
            await message.answer("❌ Narx 0 dan katta bo'lishi kerak!")
            return
        
        data = await state.get_data()
        product_id = data.get('product_id')
        
        # Eski narxni olish
        product = await db.get_product(product_id)
        old_price = product['price']
        
        # Narxni yangilash va tarixga yozish
        success = await db.update_product_price(
            product_id=product_id,
            new_price=new_price,
            changed_by=message.from_user.id
        )
        
        if success:
            # Farqni hisoblash
            difference = new_price - old_price
            percent = (difference / old_price * 100) if old_price > 0 else 0
            
            if difference > 0:
                change_text = f"📈 +{difference:,.0f} so'm (+{percent:.1f}%)"
            elif difference < 0:
                change_text = f"📉 {difference:,.0f} so'm ({percent:.1f}%)"
            else:
                change_text = "➡️ O'zgarmadi"
            
            text = (
                f"✅ <b>Narx muvaffaqiyatli yangilandi!</b>\n\n"
                f"📦 Mahsulot: <b>{product['name']}</b>\n\n"
                f"💰 Eski narx: <s>{old_price:,.0f} so'm</s>\n"
                f"💰 Yangi narx: <b>{new_price:,.0f} so'm</b>\n\n"
                f"{change_text}"
            )
            
            await message.answer(text, parse_mode="HTML")
            await state.clear()
        else:
            await message.answer("❌ Narxni yangilashda xatolik!")
    
    except ValueError:
        await message.answer("❌ Noto'g'ri narx! Faqat raqam kiriting.")


# ==================== NARX TARIXINI KO'RISH ====================

@price_history_router.callback_query(F.data.startswith("price_history:"))
async def show_price_history(callback: CallbackQuery):
    """Mahsulot narx tarixini ko'rsatish"""
    product_id = int(callback.data.split(":")[1])
    
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Mahsulot topilmadi!", show_alert=True)
        return
    
    # Narx tarixini olish
    history = await db.get_price_history(product_id, limit=10)
    
    if not history:
        text = (
            f"📊 <b>Narx tarixi</b>\n\n"
            f"📦 Mahsulot: <b>{product['name']}</b>\n"
            f"💰 Joriy narx: <b>{product['price']:,.0f} so'm</b>\n\n"
            f"❌ Narx o'zgarishlari topilmadi."
        )
    else:
        text = (
            f"📊 <b>Narx tarixi</b>\n\n"
            f"📦 Mahsulot: <b>{product['name']}</b>\n"
            f"💰 Joriy narx: <b>{product['price']:,.0f} so'm</b>\n\n"
            f"<b>O'zgarishlar:</b>\n\n"
        )
        
        for i, record in enumerate(history, 1):
            old_price = record.get('old_price', 0)
            new_price = record.get('new_price', 0)
            date = record.get('change_date', '')[:16]
            
            difference = new_price - old_price
            
            if difference > 0:
                icon = "📈"
                change = f"+{difference:,.0f}"
            elif difference < 0:
                icon = "📉"
                change = f"{difference:,.0f}"
            else:
                icon = "➡️"
                change = "0"
            
            text += (
                f"{i}. {icon} <b>{new_price:,.0f} so'm</b> ({change})\n"
                f"   📅 {date}\n\n"
            )
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💰 Narxni o'zgartirish", callback_data=f"edit_price:{product_id}")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data=f"view_product:{product_id}")
        ]
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


# ==================== NARX STATISTIKASI ====================

@price_history_router.message(F.text == "📊 Narx statistikasi")
async def price_statistics(message: Message):
    """Umumiy narx statistikasi"""
    products = await db.get_products(limit=1000)
    
    if not products:
        await message.answer("📭 Mahsulotlar yo'q.")
        return
    
    total_products = len(products)
    products_with_price = [p for p in products if p.get('price', 0) > 0]
    
    if not products_with_price:
        await message.answer("❌ Narxi bo'lgan mahsulotlar yo'q.")
        return
    
    most_expensive = max(products_with_price, key=lambda x: x['price'])
    cheapest = min(products_with_price, key=lambda x: x['price'])
    avg_price = sum(p['price'] for p in products_with_price) / len(products_with_price)
    
    price_changes = await db.get_total_price_changes()
    
    text = (
        f"📊 <b>Narx statistikasi</b>\n\n"
        f"📦 Jami mahsulotlar: <b>{total_products}</b>\n"
        f"💰 O'rtacha narx: <b>{avg_price:,.0f} so'm</b>\n\n"
        f"<b>📈 Eng qimmat:</b>\n"
        f"├ {most_expensive['name']}\n"
        f"└ {most_expensive['price']:,.0f} so'm\n\n"
        f"<b>📉 Eng arzon:</b>\n"
        f"├ {cheapest['name']}\n"
        f"└ {cheapest['price']:,.0f} so'm\n\n"
        f"🔄 Narx o'zgarishlari: <b>{price_changes}</b> marta"
    )
    
    await message.answer(text, parse_mode="HTML")


# ==================== OXIRGI O'ZGARISHLAR ====================

@price_history_router.message(F.text == "📋 Oxirgi o'zgarishlar")
async def recent_price_changes(message: Message):
    """Oxirgi narx o'zgarishlari"""
    changes = await db.get_recent_price_changes(limit=20)
    
    if not changes:
        await message.answer("❌ Narx o'zgarishlari topilmadi.")
        return
    
    text = "📋 <b>Oxirgi narx o'zgarishlari:</b>\n\n"
    
    for i, change in enumerate(changes, 1):
        product_name = change.get('product_name', 'Noma\'lum')
        old_price = change.get('old_price', 0)
        new_price = change.get('new_price', 0)
        date = change.get('change_date', '')[:16]
        
        difference = new_price - old_price
        
        if difference > 0:
            icon = "📈"
            change_text = f"+{difference:,.0f}"
        elif difference < 0:
            icon = "📉"
            change_text = f"{difference:,.0f}"
        else:
            icon = "➡️"
            change_text = "0"
        
        text += (
            f"{i}. {icon} <b>{product_name}</b>\n"
            f"   ├ {old_price:,.0f} → {new_price:,.0f} so'm\n"
            f"   └ 📅 {date}\n\n"
        )
    
    await message.answer(text, parse_mode="HTML")
"""
Start va asosiy komandalar handlerlari
"""
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import db
from keyboards.main_menu import get_main_menu
from config import logger

start_router = Router()


@start_router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """
    /start komandasi - Botni ishga tushirish
    """
    # Holatni tozalash (faqat form state'larini)
    current_state = await state.get_state()
    if current_state and current_state.startswith("ProductStates:"):
        await state.set_state(None)
    
    # Foydalanuvchi ma'lumotlari
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name
    
    # Foydalanuvchini bazaga qo'shish/yangilash
    await db.add_user(user_id, username, first_name, last_name)
    
    # Admin ekanligini tekshirish
    is_admin = await db.is_admin(user_id)
    
    # Xush kelibsiz xabari
    welcome_text = f"👋 Assalomu alaykum, <b>{first_name}</b>!\n\n"
    welcome_text += "🤖 <b>Xarid yordamchi bot</b>ga xush kelibsiz!\n\n"
    
    if is_admin:
        welcome_text += "👑 Siz <b>ADMIN</b> sifatida kirgansiz.\n\n"
    
    welcome_text += (
        "<b>📋 Asosiy funksiyalar:</b>\n"
        "• <b>📦 Mahsulotlar</b> - Mahsulotlarni boshqarish\n"
        "• <b>🏢 Firmalar</b> - Hamkor firmalarni boshqarish\n"
        "• <b>🗂 Kategoriyalar</b> - Mahsulot kategoriyalari\n"
        "• <b>🛒 Harid</b> - Yangi mahsulot sotib olish\n"
        "• <b>🔍 Qidiruv</b> - Mahsulotlarni qidirish\n"
        "• <b>📊 Hisobotlar</b> - Tizim hisobotlari\n"
    )
    
    if is_admin:
        welcome_text += (
            "\n<b>👑 Admin funksiyalari:</b>\n"
            "• <b>📁 Import/Export</b> - Ma'lumotlarni yuklash\n"
            "• <b>📸 Rasmlar</b> - Rasm boshqaruvi\n"
            "• <b>⚙️ Sozlamalar</b> - Tizim sozlamalari\n"
            "• <b>👥 Foydalanuvchilar</b> - Foydalanuvchilar\n"
        )
    
    welcome_text += "\nKerakli bo'limni tanlang 👇"
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu(is_admin=is_admin),  # ← MUHIM: is_admin parametri
        parse_mode="HTML"
    )
    
    logger.info(f"User {user_id} ({username}) started the bot. Admin: {is_admin}")


@start_router.message(Command("help"))
@start_router.message(F.text == "ℹ️ Yordam")
async def cmd_help(message: Message):
    """
    /help komandasi - Yordam
    """
    help_text = """
<b>🆘 Yordam</b>

<b>Asosiy komandalar:</b>
/start - Botni ishga tushirish
/menu - Asosiy menyuga qaytish
/help - Yordam olish
/cancel - Joriy amalni bekor qilish

<b>📋 Bo'limlar:</b>

<b>📦 Mahsulotlar</b>
- Mahsulot qo'shish, ko'rish va tahrirlash
- Fuzzy qidiruv (xato bilan ham topadi)
- Sahifalash va filtrlash
- Narx tarixi va statistika

<b>🏢 Firmalar</b>
- Firma qo'shish va boshqarish
- Firma mahsulotlarini ko'rish
- Kontakt ma'lumotlari

<b>🗂 Kategoriyalar</b>
- Kategoriya yaratish
- Mahsulotlarni guruhlash
- Kategoriya bo'yicha qidirish

<b>🛒 Harid</b>
- Mahsulot sotib olish
- Harid tarixi
- Savat boshqaruvi

<b>🔍 Qidiruv</b>
- Fuzzy qidiruv (xato bilan ham topadi)
- Kategoriya bo'yicha
- Firma bo'yicha
- Narx oralig'i bo'yicha

<b>📊 Hisobotlar</b>
- Kunlik, haftalik, oylik
- Narx statistikasi
- Firmalar tahlili

<b>📁 Import/Export (Admin)</b>
- Excel formatida import
- Ma'lumotlarni eksport qilish
- Shablon yuklab olish

<b>📸 Rasmlar (Admin)</b>
- Mahsulot rasmlarini yuklash
- ZIP orqali ko'plab rasm
- Rasm statistikasi

Qo'shimcha savollar bo'lsa, /start bosing.
"""
    
    await message.answer(help_text, parse_mode="HTML")


@start_router.message(Command("menu"))
@start_router.message(F.text.in_(["⬅️ Asosiy menyu", "Asosiy menyu", "🏠 Menu"]))
async def cmd_menu(message: Message, state: FSMContext):
    """
    /menu komandasi - Asosiy menyuga qaytish
    """
    # State'ni tozalamaslik - sozlamalar saqlansin
    current_state = await state.get_state()
    if current_state and current_state.startswith("ProductStates:"):
        await state.set_state(None)
    
    # Admin tekshirish
    is_admin = await db.is_admin(message.from_user.id)
    
    await message.answer(
        "🏠 <b>Asosiy menyu</b>\n\nKerakli bo'limni tanlang:",
        reply_markup=get_main_menu(is_admin=is_admin),
        parse_mode="HTML"
    )


@start_router.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    """
    Asosiy menyuga qaytish (callback)
    """
    # State'ni tozalamaslik
    current_state = await state.get_state()
    if current_state and current_state.startswith("ProductStates:"):
        await state.set_state(None)
    
    # Admin tekshirish
    is_admin = await db.is_admin(callback.from_user.id)
    
    text = "🏠 <b>Asosiy menyu</b>\n\nKerakli bo'limni tanlang:"
    
    await callback.message.answer(
        text,
        reply_markup=get_main_menu(is_admin=is_admin),
        parse_mode="HTML"
    )
    
    # Eski xabarni o'chirish
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.answer()


@start_router.message(F.text == "⚙️ Sozlamalar")
async def settings_handler(message: Message):
    """
    Sozlamalar bo'limi
    """
    user = await db.get_user(message.from_user.id)
    is_admin = user.get('is_admin', False) if user else False
    
    # Statistika
    products = await db.get_products(limit=10000)
    firms = await db.get_firms()
    categories = await db.get_categories()
    
    settings_text = f"""
<b>⚙️ Sozlamalar</b>

<b>👤 Foydalanuvchi ma'lumotlari:</b>
- ID: <code>{message.from_user.id}</code>
- Ism: {message.from_user.first_name}
- Username: @{message.from_user.username or 'Yo\'q'}
- Status: {'👑 Admin' if is_admin else '👤 Foydalanuvchi'}

<b>📊 Tizim statistikasi:</b>
- Mahsulotlar: <b>{len(products)}</b> ta
- Firmalar: <b>{len(firms)}</b> ta
- Kategoriyalar: <b>{len(categories)}</b> ta

<b>ℹ️ Bot versiyasi:</b> 2.0 (Aiogram 3.x)
"""
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔄 Yangilash", callback_data="refresh_settings")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_main")
        ]
    ])
    
    await message.answer(settings_text, reply_markup=keyboard, parse_mode="HTML")


@start_router.callback_query(F.data == "refresh_settings")
async def refresh_settings(callback: CallbackQuery):
    """
    Sozlamalarni yangilash
    """
    await settings_handler(callback.message)
    await callback.answer("✅ Yangilandi!")


@start_router.message(F.text == "📊 Statistika")
async def statistics_handler(message: Message):
    """
    Umumiy statistika
    """
    # Ma'lumotlarni olish
    products = await db.get_products(limit=10000)
    firms = await db.get_firms()
    categories = await db.get_categories()
    
    # Mahsulotlar statistikasi
    total_products = len(products)
    products_with_price = [p for p in products if p.get('price', 0) > 0]
    products_with_photo = [p for p in products if p.get('photo_path')]
    
    # Narxlar statistikasi
    if products_with_price:
        avg_price = sum(p['price'] for p in products_with_price) / len(products_with_price)
        max_price = max(p['price'] for p in products_with_price)
        min_price = min(p['price'] for p in products_with_price)
    else:
        avg_price = max_price = min_price = 0
    
    stats_text = f"""
<b>📊 Umumiy statistika</b>

<b>📦 Mahsulotlar:</b>
- Jami: <b>{total_products}</b> ta
- Narxli: <b>{len(products_with_price)}</b> ta
- Rasmli: <b>{len(products_with_photo)}</b> ta

<b>💰 Narxlar:</b>
- O'rtacha: <b>{avg_price:,.0f}</b> so'm
- Eng qimmat: <b>{max_price:,.0f}</b> so'm
- Eng arzon: <b>{min_price:,.0f}</b> so'm

<b>🏢 Firmalar:</b> <b>{len(firms)}</b> ta

<b>🗂 Kategoriyalar:</b> <b>{len(categories)}</b> ta
"""
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Batafsil hisobotlar", callback_data="detailed_reports")
        ],
        [
            InlineKeyboardButton(text="🔄 Yangilash", callback_data="refresh_statistics")
        ]
    ])
    
    await message.answer(stats_text, reply_markup=keyboard, parse_mode="HTML")


@start_router.callback_query(F.data == "refresh_statistics")
async def refresh_statistics(callback: CallbackQuery):
    """
    Statistikani yangilash
    """
    await statistics_handler(callback.message)
    await callback.answer("✅ Yangilandi!")


@start_router.callback_query(F.data == "detailed_reports")
async def detailed_reports(callback: CallbackQuery):
    """
    Batafsil hisobotlarga o'tish
    """
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Hisobotlar", callback_data="show_reports")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="refresh_statistics")
        ]
    ])
    
    await callback.message.edit_text(
        "📊 <b>Batafsil hisobotlar</b>\n\nHisobotlar bo'limiga o'ting:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


@start_router.message(Command("cancel"))
@start_router.message(F.text == "/cancel")
async def cancel_handler(message: Message, state: FSMContext):
    """
    /cancel komandasi - Joriy amalni bekor qilish
    """
    current_state = await state.get_state()
    
    if current_state is None:
        await message.answer(
            "❌ Bekor qilinadigan amal yo'q.\n\n"
            "Asosiy menyuga qaytish: /menu"
        )
        return
    
    await state.clear()
    
    is_admin = await db.is_admin(message.from_user.id)
    
    await message.answer(
        "✅ Amal bekor qilindi.",
        reply_markup=get_main_menu(is_admin=is_admin)
    )
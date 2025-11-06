"""
Import/Export handlerlari - Excel bilan ishlash
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from datetime import datetime
import os

from database import db
from states import ImportExportStates
from keyboards.main_menu import get_main_menu
from config import logger, MAX_FILE_SIZE

import_export_router = Router()


# ==================== ASOSIY MENYU ====================

@import_export_router.message(F.text == "📁 Import/Export")
async def import_export_menu(message: Message, state: FSMContext):
    """Import/Export asosiy menyusi"""
    await state.clear()
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📥 Import qilish", callback_data="import_menu")
        ],
        [
            InlineKeyboardButton(text="📤 Export qilish", callback_data="export_menu")
        ],
        [
            InlineKeyboardButton(text="📋 Shablon yuklash", callback_data="download_template")
        ],
        [
            InlineKeyboardButton(text="⬅️ Asosiy menyu", callback_data="back_to_main")
        ]
    ])
    
    text = (
        "📁 <b>Import/Export bo'limi</b>\n\n"
        "<b>📥 Import:</b> Excel fayldan mahsulotlarni yuklash\n"
        "<b>📤 Export:</b> Ma'lumotlarni Excel'ga yuklash\n"
        "<b>📋 Shablon:</b> To'g'ri format uchun shablon\n\n"
        "Kerakli funksiyani tanlang:"
    )
    
    await message.answer(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


# ==================== IMPORT MENYUSI ====================

@import_export_router.callback_query(F.data == "import_menu")
async def import_menu(callback: CallbackQuery, state: FSMContext):
    """Import menyusi"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📦 Mahsulotlar import", callback_data="import_products")
        ],
        [
            InlineKeyboardButton(text="🏢 Firmalar import", callback_data="import_firms")
        ],
        [
            InlineKeyboardButton(text="🗂 Kategoriyalar import", callback_data="import_categories")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_import_export")
        ]
    ])
    
    text = (
        "📥 <b>Import qilish</b>\n\n"
        "Qaysi ma'lumotlarni import qilmoqchisiz?"
    )
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


@import_export_router.callback_query(F.data == "import_products")
async def import_products_start(callback: CallbackQuery, state: FSMContext):
    """Mahsulotlar importini boshlash"""
    await state.set_state(ImportExportStates.waiting_import_file)
    await state.update_data(import_type="products")
    
    text = (
        "📥 <b>Mahsulotlar import</b>\n\n"
        "Excel faylni yuboring (.xlsx yoki .xls)\n\n"
        "<b>Kerakli ustunlar:</b>\n"
        "├ <code>Nomi</code> (majburiy)\n"
        "├ <code>Narxi</code> (majburiy)\n"
        "├ <code>Kategoriya</code> (ixtiyoriy)\n"
        "├ <code>Firma</code> (ixtiyoriy)\n"
        "├ <code>Miqdor</code> (ixtiyoriy)\n"
        "└ <code>Tavsif</code> (ixtiyoriy)\n\n"
        "❌ Bekor qilish: /cancel"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@import_export_router.callback_query(F.data == "import_firms")
async def import_firms_start(callback: CallbackQuery, state: FSMContext):
    """Firmalar importini boshlash"""
    await state.set_state(ImportExportStates.waiting_import_file)
    await state.update_data(import_type="firms")
    
    text = (
        "📥 <b>Firmalar import</b>\n\n"
        "Excel faylni yuboring (.xlsx yoki .xls)\n\n"
        "<b>Kerakli ustunlar:</b>\n"
        "├ <code>Nomi</code> (majburiy)\n"
        "├ <code>Telefon</code> (ixtiyoriy)\n"
        "└ <code>Manzil</code> (ixtiyoriy)\n\n"
        "❌ Bekor qilish: /cancel"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@import_export_router.callback_query(F.data == "import_categories")
async def import_categories_start(callback: CallbackQuery, state: FSMContext):
    """Kategoriyalar importini boshlash"""
    await state.set_state(ImportExportStates.waiting_import_file)
    await state.update_data(import_type="categories")
    
    text = (
        "📥 <b>Kategoriyalar import</b>\n\n"
        "Excel faylni yuboring (.xlsx yoki .xls)\n\n"
        "<b>Kerakli ustunlar:</b>\n"
        "└ <code>Nomi</code> (majburiy)\n\n"
        "❌ Bekor qilish: /cancel"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


# ==================== IMPORT QAYTA ISHLASH ====================

@import_export_router.message(ImportExportStates.waiting_import_file, F.document)
async def process_import_file(message: Message, state: FSMContext):
    """Import faylini qayta ishlash"""
    data = await state.get_data()
    import_type = data.get('import_type', 'products')
    
    # Fayl hajmini tekshirish
    if message.document.file_size > MAX_FILE_SIZE:
        await message.answer(
            f"❌ Fayl hajmi juda katta!\n"
            f"Maksimal: {MAX_FILE_SIZE / 1024 / 1024:.0f}MB"
        )
        return
    
    # Faylni yuklab olish
    await message.answer("⏳ Fayl yuklab olinmoqda...")
    
    file = await message.bot.get_file(message.document.file_id)
    file_path = f"data/temp_{message.from_user.id}_{message.document.file_name}"
    
    await message.bot.download_file(file.file_path, file_path)
    
    try:
        # Excel faylni o'qish
        df = pd.read_excel(file_path)
        
        await message.answer("⏳ Ma'lumotlar qayta ishlanmoqda...")
        
        if import_type == "products":
            success, errors = await import_products_from_df(df)
            
            text = (
                f"✅ <b>Import yakunlandi!</b>\n\n"
                f"📦 Qo'shildi: <b>{success}</b> ta mahsulot\n"
            )
            if errors:
                text += f"❌ Xatolar: <b>{errors}</b> ta\n"
        
        elif import_type == "firms":
            success, errors = await import_firms_from_df(df)
            
            text = (
                f"✅ <b>Import yakunlandi!</b>\n\n"
                f"🏢 Qo'shildi: <b>{success}</b> ta firma\n"
            )
            if errors:
                text += f"❌ Xatolar: <b>{errors}</b> ta\n"
        
        elif import_type == "categories":
            success, errors = await import_categories_from_df(df)
            
            text = (
                f"✅ <b>Import yakunlandi!</b>\n\n"
                f"🗂 Qo'shildi: <b>{success}</b> ta kategoriya\n"
            )
            if errors:
                text += f"❌ Xatolar: <b>{errors}</b> ta\n"
        
        await message.answer(text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Import xatosi: {e}")
        await message.answer(
            "❌ Faylni qayta ishlashda xatolik!\n\n"
            "Fayl formatini tekshiring."
        )
    
    finally:
        # Vaqtinchalik faylni o'chirish
        if os.path.exists(file_path):
            os.remove(file_path)
        
        await state.clear()


async def import_products_from_df(df: pd.DataFrame) -> tuple:
    """DataFrame'dan mahsulotlarni import qilish"""
    success = 0
    errors = 0
    
    # Ustun nomlarini tekshirish
    required_columns = ['Nomi', 'Narxi']
    for col in required_columns:
        if col not in df.columns:
            return 0, len(df)
    
    for _, row in df.iterrows():
        try:
            # Nomi - majburiy
            name = str(row['Nomi']).strip()
            if name == 'nan' or not name:
                errors += 1
                continue
            
            # Narxi - majburiy
            price_val = row['Narxi']
            # Datetime yoki boshqa noto'g'ri tiplarni o'tkazib yuborish
            if pd.isna(price_val) or isinstance(price_val, (datetime, pd.Timestamp)):
                errors += 1
                continue
            
            try:
                price = float(price_val)
            except (ValueError, TypeError):
                errors += 1
                continue
            
            # Ixtiyoriy ustunlar - NaN'larni handle qilish
            category_name = None
            if 'Kategoriya' in row and pd.notna(row['Kategoriya']):
                category_name = str(row['Kategoriya']).strip()
                if category_name == 'nan':
                    category_name = None
            
            firm_name = None
            if 'Firma' in row and pd.notna(row['Firma']):
                firm_name = str(row['Firma']).strip()
                if firm_name == 'nan':
                    firm_name = None
            
            quantity = 0
            if 'Miqdor' in row and pd.notna(row['Miqdor']):
                try:
                    quantity = int(float(row['Miqdor']))
                except (ValueError, TypeError):
                    quantity = 0
            
            description = None
            if 'Tavsif' in row and pd.notna(row['Tavsif']):
                description = str(row['Tavsif']).strip()
                if description == 'nan':
                    description = None
            
            # Kategoriya ID topish
            category_id = None
            if category_name:
                categories = await db.get_categories()
                category = next((c for c in categories if c['name'].lower() == category_name.lower()), None)
                if category:
                    category_id = category['id']
                else:
                    # Yangi kategoriya yaratish
                    category_id = await db.add_category(category_name)
            
            # Firma ID topish
            firm_id = None
            if firm_name:
                firms = await db.get_firms()
                firm = next((f for f in firms if f['name'].lower() == firm_name.lower()), None)
                if firm:
                    firm_id = firm['id']
                else:
                    # Yangi firma yaratish
                    firm_id = await db.add_firm(firm_name)
            
            # Mahsulotni qo'shish
            product_id = await db.add_product(
                name=name,
                price=price,
                category_id=category_id,
                firm_id=firm_id,
                quantity=quantity,
                description=description
            )
            
            if product_id:
                success += 1
            else:
                errors += 1
        
        except Exception as e:
            logger.error(f"Qator import xatosi: {e}")
            errors += 1
    
    return success, errors


async def import_firms_from_df(df: pd.DataFrame) -> tuple:
    """DataFrame'dan firmalarni import qilish"""
    success = 0
    errors = 0
    
    if 'Nomi' not in df.columns:
        return 0, len(df)
    
    for _, row in df.iterrows():
        try:
            name = str(row['Nomi']).strip()
            phone = str(row.get('Telefon', '')).strip() if 'Telefon' in row else None
            address = str(row.get('Manzil', '')).strip() if 'Manzil' in row else None
            
            firm_id = await db.add_firm(name=name, phone=phone, address=address)
            
            if firm_id:
                success += 1
            else:
                errors += 1
        
        except Exception as e:
            logger.error(f"Firma import xatosi: {e}")
            errors += 1
    
    return success, errors


async def import_categories_from_df(df: pd.DataFrame) -> tuple:
    """DataFrame'dan kategoriyalarni import qilish"""
    success = 0
    errors = 0
    
    if 'Nomi' not in df.columns:
        return 0, len(df)
    
    for _, row in df.iterrows():
        try:
            name = str(row['Nomi']).strip()
            
            category_id = await db.add_category(name=name)
            
            if category_id:
                success += 1
            else:
                errors += 1
        
        except Exception as e:
            logger.error(f"Kategoriya import xatosi: {e}")
            errors += 1
    
    return success, errors


# ==================== EXPORT MENYUSI ====================

@import_export_router.callback_query(F.data == "export_menu")
async def export_menu(callback: CallbackQuery):
    """Export menyusi"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📦 Mahsulotlar export", callback_data="export_products")
        ],
        [
            InlineKeyboardButton(text="🏢 Firmalar export", callback_data="export_firms")
        ],
        [
            InlineKeyboardButton(text="🗂 Kategoriyalar export", callback_data="export_categories")
        ],
        [
            InlineKeyboardButton(text="📊 Harid tarixi export", callback_data="export_purchases")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_import_export")
        ]
    ])
    
    text = (
        "📤 <b>Export qilish</b>\n\n"
        "Qaysi ma'lumotlarni export qilmoqchisiz?"
    )
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


@import_export_router.callback_query(F.data == "export_products")
async def export_products(callback: CallbackQuery):
    """Mahsulotlarni export qilish"""
    await callback.answer("⏳ Export qilinmoqda...", show_alert=False)
    
    products = await db.get_products(limit=10000)
    
    if not products:
        await callback.answer("❌ Mahsulotlar yo'q!", show_alert=True)
        return
    
    # Excel fayl yaratish
    file_path = f"data/mahsulotlar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Mahsulotlar"
    
    # Header
    headers = ['Nomi', 'Narxi', 'Kategoriya', 'Firma', 'Miqdor', 'Tavsif']
    ws.append(headers)
    
    # Style header
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal='center')
    
    # Ma'lumotlar
    for product in products:
        ws.append([
            product['name'],
            product.get('price', 0),
            product.get('category_name', ''),
            product.get('firm_name', ''),
            product.get('quantity', 0),
            product.get('description', '')
        ])
    
    wb.save(file_path)
    
    # Faylni yuborish
    file = FSInputFile(file_path)
    await callback.message.answer_document(
        file,
        caption=f"📦 <b>Mahsulotlar export</b>\n\nJami: {len(products)} ta mahsulot",
        parse_mode="HTML"
    )
    
    # Faylni o'chirish
    if os.path.exists(file_path):
        os.remove(file_path)


@import_export_router.callback_query(F.data == "export_firms")
async def export_firms(callback: CallbackQuery):
    """Firmalarni export qilish"""
    await callback.answer("⏳ Export qilinmoqda...", show_alert=False)
    
    firms = await db.get_firms(limit=10000)
    
    if not firms:
        await callback.answer("❌ Firmalar yo'q!", show_alert=True)
        return
    
    file_path = f"data/firmalar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Firmalar"
    
    headers = ['Nomi', 'Telefon', 'Manzil']
    ws.append(headers)
    
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.font = Font(bold=True, color="FFFFFF")
    
    for firm in firms:
        ws.append([
            firm['name'],
            firm.get('phone', ''),
            firm.get('address', '')
        ])
    
    wb.save(file_path)
    
    file = FSInputFile(file_path)
    await callback.message.answer_document(
        file,
        caption=f"🏢 <b>Firmalar export</b>\n\nJami: {len(firms)} ta firma",
        parse_mode="HTML"
    )
    
    if os.path.exists(file_path):
        os.remove(file_path)


@import_export_router.callback_query(F.data == "export_categories")
async def export_categories(callback: CallbackQuery):
    """Kategoriyalarni export qilish"""
    await callback.answer("⏳ Export qilinmoqda...", show_alert=False)
    
    categories = await db.get_categories()
    
    if not categories:
        await callback.answer("❌ Kategoriyalar yo'q!", show_alert=True)
        return
    
    file_path = f"data/kategoriyalar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Kategoriyalar"
    
    headers = ['Nomi']
    ws.append(headers)
    
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.font = Font(bold=True, color="FFFFFF")
    
    for category in categories:
        ws.append([category['name']])
    
    wb.save(file_path)
    
    file = FSInputFile(file_path)
    await callback.message.answer_document(
        file,
        caption=f"🗂 <b>Kategoriyalar export</b>\n\nJami: {len(categories)} ta kategoriya",
        parse_mode="HTML"
    )
    
    if os.path.exists(file_path):
        os.remove(file_path)


# ==================== SHABLON YUKLASH ====================

@import_export_router.callback_query(F.data == "download_template")
async def download_template(callback: CallbackQuery):
    """Shablon faylni yuklash"""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📦 Mahsulotlar", callback_data="template_products")
        ],
        [
            InlineKeyboardButton(text="🏢 Firmalar", callback_data="template_firms")
        ],
        [
            InlineKeyboardButton(text="🗂 Kategoriyalar", callback_data="template_categories")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_import_export")
        ]
    ])
    
    text = "📋 <b>Shablon yuklash</b>\n\nQaysi shablon kerak?"
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


@import_export_router.callback_query(F.data.startswith("template_"))
async def create_template(callback: CallbackQuery):
    """Shablon yaratish"""
    template_type = callback.data.split("_")[1]
    
    await callback.answer("⏳ Shablon yaratilmoqda...", show_alert=False)
    
    file_path = f"data/shablon_{template_type}_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    wb = openpyxl.Workbook()
    ws = wb.active
    
    if template_type == "products":
        ws.title = "Mahsulotlar Shabloni"
        headers = ['Nomi', 'Narxi', 'Kategoriya', 'Firma', 'Miqdor', 'Tavsif']
        ws.append(headers)
        
        # Misol ma'lumotlar
        ws.append(['Samsung Galaxy S23', 8000000, 'Elektronika', 'TechStore', 10, 'Yangi model'])
        ws.append(['iPhone 14', 12000000, 'Elektronika', 'iShop', 5, 'Original'])
        ws.append(['Non', 5000, 'Oziq-ovqat', 'Dokon', 100, 'Yangi non'])
        
        # Izohlar qo'shish
        ws['A1'].comment = openpyxl.comments.Comment(
            'Mahsulot nomi (majburiy)', 
            'Tizim'
        )
        ws['B1'].comment = openpyxl.comments.Comment(
            'Narx so\'mda (majburiy)\nFaqat raqam kiriting', 
            'Tizim'
        )
        ws['C1'].comment = openpyxl.comments.Comment(
            'Kategoriya nomi (ixtiyoriy)\nYo\'q bo\'lsa avtomatik yaratiladi', 
            'Tizim'
        )
        ws['D1'].comment = openpyxl.comments.Comment(
            'Firma nomi (ixtiyoriy)\nYo\'q bo\'lsa avtomatik yaratiladi', 
            'Tizim'
        )
        ws['E1'].comment = openpyxl.comments.Comment(
            'Miqdor (ixtiyoriy)\nBo\'sh bo\'lsa 0', 
            'Tizim'
        )
        ws['F1'].comment = openpyxl.comments.Comment(
            'Tavsif (ixtiyoriy)', 
            'Tizim'
        )
    
    elif template_type == "firms":
        ws.title = "Firmalar Shabloni"
        headers = ['Nomi', 'Telefon', 'Manzil']
        ws.append(headers)
        ws.append(['TechStore', '+998901234567', 'Toshkent, Chilonzor'])
        ws.append(['FoodMarket', '+998907654321', 'Samarqand, Registon'])
    
    elif template_type == "categories":
        ws.title = "Kategoriyalar Shabloni"
        headers = ['Nomi']
        ws.append(headers)
        ws.append(['Elektronika'])
        ws.append(['Oziq-ovqat'])
        ws.append(['Kiyim'])
    
    # Style - Header
    for cell in ws[1]:
        cell.font = Font(bold=True, size=12)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.font = Font(bold=True, color="FFFFFF", size=12)
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Ustun kengligini sozlash
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 15
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 20
    ws.column_dimensions['E'].width = 10
    ws.column_dimensions['F'].width = 30
    
    wb.save(file_path)
    
    # Faylni yuborish
    file = FSInputFile(file_path)
    
    caption_text = {
        'products': (
            "📋 <b>Mahsulotlar shabloni</b>\n\n"
            "<b>Majburiy ustunlar:</b>\n"
            "├ Nomi\n"
            "└ Narxi\n\n"
            "<b>Ixtiyoriy ustunlar:</b>\n"
            "├ Kategoriya\n"
            "├ Firma\n"
            "├ Miqdor\n"
            "└ Tavsif\n\n"
            "💡 <i>Bo'sh kataklar avtomatik to'ldiriladi</i>"
        ),
        'firms': (
            "📋 <b>Firmalar shabloni</b>\n\n"
            "Firma ma'lumotlarini to'ldiring."
        ),
        'categories': (
            "📋 <b>Kategoriyalar shabloni</b>\n\n"
            "Kategoriya nomlarini kiriting."
        )
    }
    
    await callback.message.answer_document(
        file,
        caption=caption_text.get(template_type, "📋 Shablon fayl"),
        parse_mode="HTML"
    )
    
    # Faylni o'chirish
    if os.path.exists(file_path):
        os.remove(file_path)


# ==================== ORTGA QAYTISH ====================

@import_export_router.callback_query(F.data == "back_import_export")
async def back_to_import_export(callback: CallbackQuery, state: FSMContext):
    """Import/Export menyusiga qaytish"""
    await state.clear()
    await import_export_menu(callback.message, state)


@import_export_router.callback_query(F.data == "back_to_main")
async def back_to_main_menu(callback: CallbackQuery, state: FSMContext):
    """Asosiy menyuga qaytish"""
    await state.clear()
    
    await callback.message.answer(
        "🏠 Asosiy menyu:",
        reply_markup=get_main_menu()
    )
    await callback.answer()
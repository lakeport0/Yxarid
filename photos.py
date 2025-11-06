"""
Mahsulot rasmlar handlerlari
Rasm yuklash, ZIP import, rasm boshqarish
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
import os
import zipfile
from pathlib import Path

from database import db
from states import ImportExportStates
from config import logger, PHOTOS_DIR, MAX_FILE_SIZE

photos_router = Router()


# ==================== RASM YUKLASH ====================

@photos_router.callback_query(F.data.startswith("upload_photo:"))
async def upload_photo_start(callback: CallbackQuery, state: FSMContext):
    """Rasm yuklashni boshlash"""
    product_id = int(callback.data.split(":")[1])
    
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Mahsulot topilmadi!", show_alert=True)
        return
    
    await state.set_state(ImportExportStates.uploading_photo)
    await state.update_data(product_id=product_id)
    
    text = (
        f"📸 <b>Rasm yuklash</b>\n\n"
        f"📦 Mahsulot: <b>{product['name']}</b>\n\n"
        f"Rasmni yuboring (JPEG, PNG)\n"
        f"Maksimal hajm: {MAX_FILE_SIZE / 1024 / 1024:.0f}MB\n\n"
        f"❌ Bekor qilish: /cancel"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@photos_router.message(ImportExportStates.uploading_photo, F.photo)
async def upload_photo_save(message: Message, state: FSMContext):
    """Rasmni saqlash"""
    data = await state.get_data()
    product_id = data.get('product_id')
    
    product = await db.get_product(product_id)
    
    if not product:
        await message.answer("❌ Mahsulot topilmadi!")
        await state.clear()
        return
    
    # Eng katta rasmni olish
    photo = message.photo[-1]
    
    # Rasmni yuklab olish
    file = await message.bot.get_file(photo.file_id)
    
    # Fayl nomini yaratish
    file_extension = file.file_path.split('.')[-1]
    file_name = f"product_{product_id}_{message.message_id}.{file_extension}"
    file_path = os.path.join(PHOTOS_DIR, file_name)
    
    # Papkani yaratish
    os.makedirs(PHOTOS_DIR, exist_ok=True)
    
    # Rasmni saqlash
    await message.bot.download_file(file.file_path, file_path)
    
    # Database'da rasm yo'lini yangilash
    success = await db.update_product(product_id, photo_path=file_path)
    
    if success:
        text = (
            f"✅ <b>Rasm muvaffaqiyatli yuklandi!</b>\n\n"
            f"📦 Mahsulot: <b>{product['name']}</b>\n"
            f"📸 Rasm: <code>{file_name}</code>"
        )
        
        await message.answer_photo(
            photo=photo.file_id,
            caption=text,
            parse_mode="HTML"
        )
    else:
        await message.answer("❌ Rasmni saqlashda xatolik!")
    
    await state.clear()


# ==================== RASMNI KO'RISH ====================

@photos_router.callback_query(F.data.startswith("view_photo:"))
async def view_photo(callback: CallbackQuery):
    """Mahsulot rasmini ko'rish"""
    product_id = int(callback.data.split(":")[1])
    
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Mahsulot topilmadi!", show_alert=True)
        return
    
    photo_path = product.get('photo_path')
    
    if not photo_path or not os.path.exists(photo_path):
        await callback.answer("❌ Rasm topilmadi!", show_alert=True)
        return
    
    # Rasmni yuborish
    photo = FSInputFile(photo_path)
    
    caption = (
        f"📸 <b>{product['name']}</b>\n\n"
        f"💰 Narx: <b>{product['price']:,.0f} so'm</b>\n"
        f"📁 Kategoriya: {product.get('category_name', 'Yo\'q')}\n"
        f"🏢 Firma: {product.get('firm_name', 'Yo\'q')}"
    )
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📸 Yangi rasm", callback_data=f"upload_photo:{product_id}")
        ],
        [
            InlineKeyboardButton(text="🗑️ Rasmni o'chirish", callback_data=f"delete_photo:{product_id}")
        ],
        [
            InlineKeyboardButton(text="⬅️ Ortga", callback_data=f"view_product:{product_id}")
        ]
    ])
    
    await callback.message.answer_photo(
        photo=photo,
        caption=caption,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


# ==================== RASMNI O'CHIRISH ====================

@photos_router.callback_query(F.data.startswith("delete_photo:"))
async def delete_photo(callback: CallbackQuery):
    """Mahsulot rasmini o'chirish"""
    product_id = int(callback.data.split(":")[1])
    
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Mahsulot topilmadi!", show_alert=True)
        return
    
    photo_path = product.get('photo_path')
    
    if not photo_path:
        await callback.answer("❌ Rasm yo'q!", show_alert=True)
        return
    
    # Faylni o'chirish
    if os.path.exists(photo_path):
        os.remove(photo_path)
    
    # Database'dan o'chirish
    success = await db.update_product(product_id, photo_path=None)
    
    if success:
        text = (
            f"✅ <b>Rasm o'chirildi!</b>\n\n"
            f"📦 Mahsulot: <b>{product['name']}</b>"
        )
        
        await callback.message.edit_text(text, parse_mode="HTML")
        await callback.answer("✅ Rasm o'chirildi!")
    else:
        await callback.answer("❌ Xatolik yuz berdi!", show_alert=True)


# ==================== ZIP IMPORT ====================

@photos_router.callback_query(F.data == "import_photos_zip")
async def import_photos_zip_start(callback: CallbackQuery, state: FSMContext):
    """ZIP orqali rasmlarni import qilish"""
    await state.set_state(ImportExportStates.uploading_zip)
    
    text = (
        "📦 <b>ZIP orqali rasmlar import</b>\n\n"
        "<b>Formatlar:</b>\n"
        "├ ZIP ichida rasmlar\n"
        "├ Rasm nomi = Mahsulot ID\n"
        "└ Masalan: <code>123.jpg</code> → Mahsulot ID 123\n\n"
        "<b>Qo'llab-quvvatlanadigan formatlar:</b>\n"
        "├ .jpg, .jpeg\n"
        "├ .png\n"
        "└ .webp\n\n"
        "ZIP faylni yuboring:\n"
        "❌ Bekor qilish: /cancel"
    )
    
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@photos_router.message(ImportExportStates.uploading_zip, F.document)
async def import_photos_zip_process(message: Message, state: FSMContext):
    """ZIP faylni qayta ishlash"""
    # Fayl hajmini tekshirish
    if message.document.file_size > MAX_FILE_SIZE * 5:  # 5x katta
        await message.answer(
            f"❌ Fayl hajmi juda katta!\n"
            f"Maksimal: {MAX_FILE_SIZE * 5 / 1024 / 1024:.0f}MB"
        )
        return
    
    # Faqat ZIP fayllar
    if not message.document.file_name.endswith('.zip'):
        await message.answer("❌ Faqat ZIP fayllar qabul qilinadi!")
        return
    
    await message.answer("⏳ ZIP fayl qayta ishlanmoqda...")
    
    # ZIP faylni yuklab olish
    file = await message.bot.get_file(message.document.file_id)
    zip_path = f"data/temp_{message.from_user.id}.zip"
    
    await message.bot.download_file(file.file_path, zip_path)
    
    success_count = 0
    error_count = 0
    
    try:
        # ZIP'ni ochish
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Vaqtinchalik papka
            extract_dir = f"data/temp_extract_{message.from_user.id}"
            os.makedirs(extract_dir, exist_ok=True)
            
            zip_ref.extractall(extract_dir)
            
            # Rasmlarni qayta ishlash
            for file_name in os.listdir(extract_dir):
                try:
                    # Faqat rasmlar
                    if not file_name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                        continue
                    
                    # Mahsulot ID ni olish (fayl nomidan)
                    product_id = int(file_name.split('.')[0])
                    
                    # Mahsulot mavjudligini tekshirish
                    product = await db.get_product(product_id)
                    
                    if not product:
                        error_count += 1
                        continue
                    
                    # Rasmni ko'chirish
                    old_path = os.path.join(extract_dir, file_name)
                    new_file_name = f"product_{product_id}_{file_name}"
                    new_path = os.path.join(PHOTOS_DIR, new_file_name)
                    
                    os.makedirs(PHOTOS_DIR, exist_ok=True)
                    
                    # Eski rasmni o'chirish
                    if product.get('photo_path') and os.path.exists(product['photo_path']):
                        os.remove(product['photo_path'])
                    
                    # Yangi rasmni ko'chirish
                    import shutil
                    shutil.copy2(old_path, new_path)
                    
                    # Database'ni yangilash
                    await db.update_product(product_id, photo_path=new_path)
                    
                    success_count += 1
                
                except Exception as e:
                    logger.error(f"Rasmni qayta ishlashda xatolik: {e}")
                    error_count += 1
            
            # Vaqtinchalik papkani o'chirish
            shutil.rmtree(extract_dir, ignore_errors=True)
        
        text = (
            f"✅ <b>Import yakunlandi!</b>\n\n"
            f"📸 Yuklandi: <b>{success_count}</b> ta rasm\n"
        )
        
        if error_count > 0:
            text += f"❌ Xatolar: <b>{error_count}</b> ta\n"
        
        await message.answer(text, parse_mode="HTML")
    
    except Exception as e:
        logger.error(f"ZIP qayta ishlashda xatolik: {e}")
        await message.answer("❌ ZIP faylni qayta ishlashda xatolik!")
    
    finally:
        # ZIP faylni o'chirish
        if os.path.exists(zip_path):
            os.remove(zip_path)
        
        await state.clear()


# ==================== BARCHA RASMLARNI EXPORT ====================

@photos_router.callback_query(F.data == "export_photos_zip")
async def export_photos_zip(callback: CallbackQuery):
    """Barcha rasmlarni ZIP'ga export qilish"""
    await callback.answer("⏳ Rasmlar to'planmoqda...", show_alert=False)
    
    # Rasmli mahsulotlarni olish
    products = await db.get_products(limit=10000)
    products_with_photos = [p for p in products if p.get('photo_path') and os.path.exists(p['photo_path'])]
    
    if not products_with_photos:
        await callback.answer("❌ Rasmlar topilmadi!", show_alert=True)
        return
    
    # ZIP yaratish
    from datetime import datetime
    zip_path = f"data/photos_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    
    with zipfile.ZipFile(zip_path, 'w') as zip_ref:
        for product in products_with_photos:
            photo_path = product['photo_path']
            
            # Fayl nomini yaratish (ID bilan)
            extension = photo_path.split('.')[-1]
            zip_file_name = f"{product['id']}.{extension}"
            
            zip_ref.write(photo_path, zip_file_name)
    
    # ZIP'ni yuborish
    zip_file = FSInputFile(zip_path)
    
    await callback.message.answer_document(
        zip_file,
        caption=(
            f"📦 <b>Rasmlar export</b>\n\n"
            f"📸 Jami: <b>{len(products_with_photos)}</b> ta rasm\n\n"
            f"Har bir rasm nomi = Mahsulot ID"
        ),
        parse_mode="HTML"
    )
    
    # ZIP'ni o'chirish
    if os.path.exists(zip_path):
        os.remove(zip_path)
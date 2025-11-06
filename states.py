"""
FSM (Finite State Machine) State'lari
To'liq versiya - barcha funksiyalar uchun
"""
from aiogram.fsm.state import State, StatesGroup


class ProductStates(StatesGroup):
    """Mahsulot bilan bog'liq state'lar"""
    waiting_name = State()
    waiting_price = State()
    waiting_category = State()
    waiting_firm = State()
    waiting_photo = State()
    waiting_quantity = State()
    waiting_description = State()
    
    editing_name = State()
    editing_price = State()
    editing_category = State()
    editing_firm = State()
    editing_photo = State()
    editing_quantity = State()
    editing_description = State()
    
    searching = State()
    selecting = State()
    goto_page = State()


class FirmStates(StatesGroup):
    """Firma bilan bog'liq state'lar"""
    waiting_name = State()
    waiting_phone = State()
    waiting_address = State()
    
    editing_name = State()
    editing_phone = State()
    editing_address = State()
    
    searching = State()
    selecting = State()


class CategoryStates(StatesGroup):
    """Kategoriya bilan bog'liq state'lar"""
    waiting_name = State()
    editing_name = State()
    searching = State()
    selecting = State()


class PurchaseStates(StatesGroup):
    """Harid bilan bog'liq state'lar - TO'LIQ VERSIYA"""
    # Asosiy harid state'lari
    main_menu = State()                     # Asosiy menyu
    selecting_method = State()              # Usul tanlash (qo'lda/Excel/Qidiruv)
    selecting_firm = State()                # Firma tanlash
    
    # Qo'lda qo'shish (kategoriya orqali)
    selecting_category = State()            # Kategoriya tanlash
    selecting_product = State()             # Mahsulot tanlash
    entering_quantity = State()             # Miqdor tanlash (quick buttons)
    entering_quantity_manual = State()      # Miqdorni qo'lda kiritish
    
    # Qidiruv orqali qo'shish
    searching = State()                     # Mahsulot qidirish (matn kiritish)
    selecting_from_search = State()         # Qidiruv natijasidan tanlash
    
    # Excel orqali qo'shish
    waiting_excel_file = State()            # Excel fayl kutish
    excel_firm_selection = State()          # Excel uchun firma tanlash
    processing_excel = State()              # Excel qayta ishlash
    
    # Harid ro'yxati
    viewing_list = State()                  # Ro'yxatni ko'rish
    editing_item = State()                  # Elementni tahrirlash
    editing_item_quantity = State()         # Element miqdorini tahrirlash
    removing_item = State()                 # Element o'chirish
    
    # Tasdiqlash - firmaga kirish
    selecting_confirmation_firm = State()   # Tasdiqlash uchun firma tanlash
    confirming_in_firm = State()            # Firmada tasdiqlash jarayonida
    
    # Yakunlash
    confirming = State()                    # Tasdiqlash
    completed = State()                     # Yakunlangan


class ImportExportStates(StatesGroup):
    """Import/Export state'lari"""
    main_menu = State()                     # Asosiy menyu
    
    # Import
    waiting_import_file = State()           # Import fayl kutish
    selecting_import_type = State()         # Import turi (products/firms)
    confirming_import = State()             # Import tasdiqlash
    
    # Export
    selecting_export_type = State()         # Export turi
    generating_export = State()             # Export yaratish
    
    # Rasmlar
    uploading_photo = State()               # Rasm yuklash
    uploading_zip = State()                 # ZIP yuklash
    processing_photos = State()             # Rasmlarni qayta ishlash


class ReportStates(StatesGroup):
    """Hisobotlar state'lari"""
    main_menu = State()                     # Asosiy menyu
    selecting_period = State()              # Davr tanlash
    selecting_report_type = State()         # Hisobot turi
    viewing_report = State()                # Hisobotni ko'rish
    exporting_report = State()              # Hisobotni export qilish


class SearchStates(StatesGroup):
    """Qidiruv state'lari"""
    entering_query = State()                # So'rov kiritish
    viewing_results = State()               # Natijalarni ko'rish
    selecting_result = State()              # Natijadan tanlash
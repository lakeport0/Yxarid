"""
Bot konfiguratsiyasi
"""
import os
import logging
from dotenv import load_dotenv

# .env faylni yuklash
load_dotenv()

# Bot Token
BOT_TOKEN = os.getenv("BOT_TOKEN", "7821148123:AAEfdPepRedevYZG2otOctn-75yf_2RSqz4")

# Database
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/bot_database.db")

# Admin IDs
ADMIN_IDS = [int(id_) for id_ in os.getenv("ADMIN_IDS", "").split(",") if id_.strip()]

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, LOG_LEVEL)
)
logger = logging.getLogger(__name__)

# Pagination sozlamalari
PRODUCTS_PER_PAGE = 25
SEARCH_RESULTS_PER_PAGE = 15
IMAGES_PER_PAGE = 6

# Fayl sozlamalari
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_ZIP_SIZE = 2000 * 1024 * 1024  # 2000MB

# Narx sozlamalari
SWITCH_PRICE_PERCENTAGE = 0.96  # 4% chegirma

# Excel sozlamalari
EXCEL_ENGINE = "openpyxl"

# Xabar shablonlari
WELCOME_MESSAGE = "👋 Assalomu alaykum! Mahsulot/Firma boshqaruv botiga xush kelibsiz!"

# Xatolik xabarlari
ERROR_GENERIC = "❌ Xatolik yuz berdi! Iltimos, qaytadan urinib ko'ring."
ERROR_NOT_FOUND = "❌ Topilmadi!"
ERROR_PERMISSION_DENIED = "❌ Bu funksiya faqat adminlar uchun!"
ERROR_FILE_TOO_LARGE = "❌ Fayl hajmi juda katta! Maksimal {max_size}MB ruxsat etilgan."
ERROR_INVALID_FILE = "❌ Noto'g'ri fayl formati!"

# Rasmlar uchun
PHOTOS_DIR = "data/photos"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
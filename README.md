# 🤖 Telegram Bot - Mahsulot va Firma Boshqaruvi

Professional Telegram bot mahsulot va firmalarni boshqarish uchun. **aiogram 3.x** asosida qurilgan.

## ✨ Xususiyatlar

- 📦 **Mahsulotlar boshqaruvi** - Qo'shish, ko'rish, qidirish, tahrirlash
- 🏢 **Firmalar boshqaruvi** - Hamkor firmalarni saqlash va boshqarish
- 🗂 **Kategoriyalar** - Mahsulotlarni kategoriyalarga ajratish
- 🛒 **Harid tizimi** - Mahsulot sotib olish (ishlanmoqda)
- 📊 **Hisobotlar** - Statistika va tahlillar (ishlanmoqda)
- 📁 **Import/Export** - Excel fayl orqali ma'lumot yuklash (ishlanmoqda)
- 💾 **SQLite Database** - Tez va ishonchli ma'lumotlar bazasi
- 🔐 **Xavfsizlik** - Environment variables orqali TOKEN saqlash
- 🔄 **Avtomatik Router Yuklash** - Yangi handlerlar avtomatik yuklanadi

## 📋 Talablar

- Python 3.10+
- pip (Python package manager)

## 🚀 O'rnatish

### 1. Repozitoriyani klonlash yoki yuklab olish

```bash
# Agar zip fayl yuklab olgan bo'lsangiz, uni ochib, papkaga o'ting
cd telegram_bot_aiogram
```

### 2. Virtual environment yaratish (tavsiya etiladi)

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. .env faylini sozlash

`.env.example` faylidan nusxa oling:

```bash
cp .env.example .env
```

`.env` faylini tahrirlang va bot tokeningizni qo'shing:

```env
BOT_TOKEN=1234567890:AAEfdPepRedevYZG2otOctn-75yf_2RSqz4
```

**Bot TOKEN olish:**
1. Telegram'da @BotFather botiga o'ting
2. `/newbot` komandasi bilan yangi bot yarating
3. Token'ni nusxalang va `.env` fayliga joylashtiring

### 5. Botni ishga tushirish

```bash
python main.py
```

Muvaffaqiyatli ishga tushsa, quyidagi xabarni ko'rasiz:

```
✅ Database tayyor
✅ Router yuklandi: start.start_router
✅ Router yuklandi: products.products_router
✅ Router yuklandi: firms.firms_router
...
📦 Jami 11 ta router yuklandi
✅ 11 ta handler yuklandi
🤖 Bot ishga tushdi! To'xtatish uchun Ctrl+C bosing.
```

## 📁 Papka Strukturasi

```
telegram_bot_aiogram/
├── main.py                 # Asosiy ishga tushiruvchi fayl
├── config.py               # Sozlamalar
├── database.py             # Database boshqaruvi
├── states.py               # FSM State'lari
├── requirements.txt        # Python kutubxonalari
├── .env                    # Environment variables (TOKEN)
├── .env.example            # .env misol
├── README.md               # Qo'llanma
│
├── data/                   # Ma'lumotlar papkasi
│   ├── bot_database.db     # SQLite database (avtomatik yaratiladi)
│   └── products.db         # Mahsulotlar database
│
├── handlers/               # Barcha handlerlar (AVTOMATIK YUKLASH)
│   ├── __init__.py        # 🔄 Avtomatik router yuklash tizimi
│   ├── start.py           # Start va asosiy komandalar
│   ├── products.py        # Mahsulotlar handlerlari
│   ├── firms.py           # Firmalar handlerlari
│   ├── categories.py      # Kategoriyalar handlerlari
│   ├── purchase.py        # Harid handlerlari
│   ├── reports.py         # Hisobotlar handlerlari
│   ├── import_export.py   # Import/Export handlerlari
│   ├── firm_visit.py      # Firma tashrif handlerlari
│   ├── price_history.py   # Narx tarixi handlerlari
│   ├── photos.py          # Rasmlar handlerlari
│   └── search.py          # Qidiruv handlerlari
│
└── keyboards/              # Barcha klaviaturalar
    ├── __init__.py
    ├── main_menu.py       # Asosiy menyu
    ├── products.py        # Mahsulot klaviaturalari
    ├── firms.py           # Firma klaviaturalari
    ├── categories.py      # Kategoriya klaviaturalari
    ├── purchase.py        # Harid klaviaturalari
    └── common.py          # Umumiy klaviaturalar
```

## 🔄 Avtomatik Router Yuklash Tizimi

### Bu nimani anglatadi?

Avvalgi tizimda har safar yangi handler yaratganingizda, uni qo'lda `handlers/__init__.py` fayliga qo'shish kerak edi:

```python
# ❌ ESKI USUL - qo'lda qo'shish kerak edi
from .start import start_router
from .products import products_router
from .new_feature import new_feature_router  # Har gal qo'shish kerak!

routers = [start_router, products_router, new_feature_router]
```

**Yangi tizim bilan:**

```python
# ✅ YANGI USUL - avtomatik yuklash
# Faqat yangi handler.py fayl yarating, qolganini tizim o'zi bajaradi!
```

### Qanday ishlaydi?

1. **handlers/** papkasidagi barcha `.py` fayllar avtomatik skanlanadi
2. Har bir faylda `<fayl_nomi>_router` o'zgaruvchisi qidiriladi
3. Topilgan routerlar avtomatik `routers` ro'yxatiga qo'shiladi
4. Log'da qaysi routerlar yuklangani ko'rsatiladi

### Yangi handler qo'shish

Faqat 3 ta qoida:

1. **handlers/** papkasida yangi `.py` fayl yarating
2. Router yarating: `<fayl_nomi>_router = Router()`
3. Handlerlaringizni yozing va routerga ulang

**Misol:** Yangi `analytics.py` handler yaratish:

```python
# handlers/analytics.py
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

# Bu muhim! Router nomi: fayl_nomi + _router
analytics_router = Router()

@analytics_router.message(Command("analytics"))
async def show_analytics(message: Message):
    await message.answer("📊 Statistika:")
```

**Hammasi shu!** 🎉 Bot qayta ishga tushganda `analytics_router` avtomatik yuklanadi.

### Debugging va Monitoring

Agar handler yuklanmasa, log'da sabab ko'rsatiladi:

```
⚠️ analytics_router topilmadi: analytics
```

Bu degani siz `analytics_router` o'rniga boshqa nom ishlatgansiz. To'g'ri nom: `<fayl_nomi>_router`

## 🎮 Foydalanish

### Asosiy komandalar:

- `/start` - Botni ishga tushirish
- `/menu` - Asosiy menyuga qaytish
- `/help` - Yordam

### Asosiy funksiyalar:

1. **📦 Mahsulotlar**
   - Mahsulot qo'shish
   - Mahsulotlar ro'yxati
   - Mahsulot qidirish
   - Mahsulotni tahrirlash

2. **🏢 Firmalar**
   - Firma qo'shish
   - Firmalar ro'yxati
   - Firma qidirish

3. **🗂 Kategoriyalar**
   - Kategoriya qo'shish
   - Kategoriyalar ro'yxati

4. **🛒 Harid** (ishlanmoqda)
5. **📊 Hisobotlar** (ishlanmoqda)
6. **📁 Import/Export** (ishlanmoqda)

## 🛠 Texnologiyalar

- **aiogram 3.16.0** - Async Telegram Bot framework
- **aiosqlite** - Async SQLite driver
- **python-dotenv** - Environment variables
- **openpyxl** - Excel fayl bilan ishlash
- **Pillow** - Rasmlar bilan ishlash
- **pandas** - Ma'lumotlar tahlili

## ⚙️ Sozlamalar

`config.py` faylida quyidagi sozlamalarni o'zgartirish mumkin:

```python
PRODUCTS_PER_PAGE = 25          # Bir sahifada ko'rsatiladigan mahsulotlar
SEARCH_RESULTS_PER_PAGE = 15    # Qidiruv natijalari soni
MAX_FILE_SIZE = 10 * 1024 * 1024  # Maksimal fayl hajmi (10MB)
```

## 🐛 Muammolar va yechimlar

### Bot ishga tushmayapti
- `.env` faylida `BOT_TOKEN` to'g'ri kiritilganini tekshiring
- Internet aloqangizni tekshiring
- Python 3.10+ versiyasini ishlatayotganingizni tekshiring

### Router yuklanmayapti
- Handler fayl nomi va router nomi mos kelishini tekshiring
  - Fayl: `analytics.py` → Router: `analytics_router`
- Router `aiogram.Router` klassidan yaratilganini tekshiring
- Log'da qaysi routerlar yuklangani va qaysilari xato berganini ko'ring

### Database xatoligi
- `data` papkasi mavjudligini tekshiring
- Agar kerak bo'lsa, `data` papkasini yarating: `mkdir data`

### Import xatoligi
- Barcha kutubxonalar o'rnatilganini tekshiring: `pip install -r requirements.txt`

## 📞 Yordam

Muammolar yoki savollar bo'lsa, quyidagi qadamlarni bajaring:

1. Log fayllarni tekshiring (avtomatik router yuklash loglarini ko'ring)
2. `.env` faylini qayta tekshiring
3. Virtual environment aktivligini tekshiring
4. Barcha kutubxonalar o'rnatilganini tekshiring

## 🎯 Kelajakdagi yangilanishlar

- [x] Mahsulotlar CRUD
- [x] Firmalar CRUD
- [x] Kategoriyalar CRUD
- [x] **Avtomatik Router Yuklash** ✨ (YANGI!)
- [ ] To'liq harid tizimi
- [ ] Hisobotlar (Excel export)
- [ ] Import/Export funksiyalari
- [ ] Admin panel
- [ ] Rasmlar bilan ishlash
- [ ] Pagination yaxshilash
- [ ] Statistika dashboard

## 💡 Professional Xususiyatlar

### Avtomatik Router Yuklash
- ✅ Har safar qo'lda import qilish kerak emas
- ✅ Yangi handler qo'shganingizda avtomatik taniladi
- ✅ Xatolarni batafsil log qiladi
- ✅ Type-safe (Router tipini tekshiradi)

### Modulli Arxitektura
- 📁 Barcha handlerlar alohida faylda
- 🔌 Plug-and-play tizim
- 🧩 Oson kengaytirish va test qilish

## 👨‍💻 Muallif

Telegram Bot - Mahsulot va Firma Boshqaruvi
Built with ❤️ using aiogram 3.x

**Yangi xususiyat:** Avtomatik Router Yuklash tizimi qo'shildi! 🚀

---

**Bot bilan ishlashda omad tilaymiz! 🎉**
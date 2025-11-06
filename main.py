"""
Telegram Bot - Harid Boshqaruvi Tizimi
Aiogram 3.x asosida
"""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN, logger
from database import db
from handlers import routers


async def main():
    """Bot ishga tushirish"""
    # Bot va Dispatcher
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Database'ni ishga tushirish
    logger.info("📊 Database ishga tushirilmoqda...")
    await db.init_database()
    logger.info("✅ Database tayyor")
    
    # Barcha handlerlarni ulash
    logger.info("🔌 Handlerlar yuklanmoqda...")
    for router in routers:
        dp.include_router(router)
    logger.info(f"✅ {len(routers)} ta handler yuklandi")
    
    # Botni ishga tushirish
    logger.info("🤖 Bot ishga tushmoqda...")
    logger.info("=" * 50)
    logger.info("✅ Bot muvaffaqiyatli ishga tushdi!")
    logger.info("🛑 To'xtatish uchun: Ctrl+C")
    logger.info("=" * 50)
    
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot to'xtatildi")
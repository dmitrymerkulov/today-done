import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from bot.handlers.start import router as start_router
from bot.handlers.registration import router as registration_router
from bot.handlers.catalog import router as catalog_router
from bot.handlers.cart import router as cart_router
from bot.handlers.orders import router as orders_router
from bot.handlers.profile import router as profile_router
from bot.handlers.menu import router as menu_router


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.include_routers(
        start_router,
        registration_router,
        catalog_router,
        cart_router,
        orders_router,
        profile_router,
        menu_router
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
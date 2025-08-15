from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from bot.keyboards.inline import get_main_menu_inline
from bot.keyboards.reply import get_contact_keyboard
from bot.database.db import Database

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    db = Database()
    user = db.get_user(message.from_user.id)

    if user and db.is_user_fully_registered(message.from_user.id):
        await message.answer(
            "Добро пожаловать в интернет-магазин Sea Food Goood!",
            reply_markup=get_main_menu_inline()
        )
    else:
        await message.answer(
            "Пожалуйста, поделитесь вашим контактом для регистрации",
            reply_markup=get_contact_keyboard()
        )
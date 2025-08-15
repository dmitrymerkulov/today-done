from dotenv import load_dotenv
import os
import aiohttp
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.db import Database
from bot.states.registration import RegistrationStates
from bot.keyboards.inline import get_profile_keyboard, get_main_menu_inline, get_back_keyboard

# Загрузка переменных окружения
load_dotenv()
YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")

router = Router()

@router.message(F.text == "Личный кабинет")
async def show_profile(message: Message):
    db = Database()
    user = db.get_user(message.from_user.id)

    if not user:
        await message.answer("Пользователь не найден", reply_markup=get_main_menu_inline())
        return

    text = (
        f"Имя: {user['full_name']}\n"
        f"Телефон: {user['phone']}\n"
        f"Адрес доставки: {user['delivery_address'] or 'Не указан'}"
    )

    keyboard = get_profile_keyboard()
    keyboard.inline_keyboard.extend(get_main_menu_inline().inline_keyboard)

    await message.answer(text, reply_markup=keyboard)

@router.callback_query(F.data == "edit_address")
async def edit_address(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(  # Изменили с answer на edit_text
        "Пожалуйста, отправьте геолокацию для указания нового адреса доставки.\n"
        "Нажмите на скрепку 📎 и выберите 'Геолокация'.",
        reply_markup=get_back_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_address)
    await callback.answer()

@router.callback_query(RegistrationStates.waiting_for_address, F.data == "back_to_previous")
async def back_from_address_profile(callback: CallbackQuery, state: FSMContext):
    db = Database()
    user = db.get_user(callback.from_user.id)

    if not user:
        await callback.message.edit_text("Пользователь не найден", reply_markup=get_main_menu_inline())
        await state.clear()
        await callback.answer()
        return

    text = (
        f"Имя: {user['full_name']}\n"
        f"Телефон: {user['phone']}\n"
        f"Адрес доставки: {user['delivery_address'] or 'Не указан'}"
    )
    keyboard = get_profile_keyboard()
    keyboard.inline_keyboard.extend(get_main_menu_inline().inline_keyboard)

    await callback.message.edit_text(text, reply_markup=keyboard)
    await state.clear()
    await callback.answer()

@router.message(RegistrationStates.waiting_for_address, F.location)
async def process_address(message: Message, state: FSMContext):
    db = Database()
    location = message.location
    lat = location.latitude
    lon = location.longitude

    async with aiohttp.ClientSession() as session:
        url = f"https://geocode-maps.yandex.ru/1.x/?apikey={YANDEX_API_KEY}&format=json&geocode={lon},{lat}"
        async with session.get(url) as response:
            if response.status != 200:
                await message.answer("Ошибка при получении адреса. Попробуйте снова.", reply_markup=get_back_keyboard())
                return
            result = await response.json()
            try:
                address = result['response']['GeoObjectCollection']['featureMember'][0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['text']
            except (KeyError, IndexError):
                await message.answer("Не удалось определить адрес. Попробуйте другую точку.", reply_markup=get_back_keyboard())
                return

    db.update_user(message.from_user.id, 'delivery_address', address)

    await message.answer(f"Адрес доставки обновлён: {address}")
    await show_profile(message)
    await state.clear()

@router.message(RegistrationStates.waiting_for_address)
async def process_invalid_address(message: Message):
    await message.answer(
        "Пожалуйста, отправьте геолокацию через кнопку со скрепкой 📎, выбрав 'Геолокация'.",
        reply_markup=get_back_keyboard()
    )
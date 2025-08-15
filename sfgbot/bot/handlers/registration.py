from aiogram import Router, F
from aiogram.types import Message, Contact, ReplyKeyboardRemove, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.db import Database
from bot.keyboards.inline import get_main_menu_inline, get_consent_keyboard
from bot.states.registration import RegistrationStates

router = Router()

@router.message(F.content_type == "contact")
async def process_contact(message: Message, state: FSMContext):
    contact = message.contact
    # Сохраняем данные во временное хранилище вместо базы
    await state.update_data(
        user_id=message.from_user.id,
        telegram_id=contact.user_id,
        phone_number=contact.phone_number
    )

    await message.answer(
        "Введите ваше имя:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(RegistrationStates.waiting_for_full_name)

@router.message(RegistrationStates.waiting_for_full_name)
async def process_full_name(message: Message, state: FSMContext):
    # Сохраняем имя во временное хранилище
    await state.update_data(full_name=message.text)

    telegraph_url = "https://telegra.ph/Politika-08-10"  # URL с политикой
    await message.answer(
        f"Пожалуйста, подтвердите согласие на обработку персональных данных.\n"
        f"Ознакомьтесь с условиями: {telegraph_url}",
        reply_markup=get_consent_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_consent)

@router.callback_query(RegistrationStates.waiting_for_consent, F.data == "consent_yes")
async def process_consent(callback: CallbackQuery, state: FSMContext):
    db = Database()
    # Получаем данные из временного хранилища
    user_data = await state.get_data()

    # Регистрируем пользователя в базе данных
    db.register_user(
        user_id=user_data['user_id'],
        telegram_id=user_data['telegram_id'],
        phone=user_data['phone_number']
    )
    db.update_user(user_data['user_id'], 'full_name', user_data['full_name'])
    db.update_user(user_data['user_id'], 'consent_given', True)

    await callback.message.edit_text(
        "Регистрация завершена! Добро пожаловать в Sea Food Goood!",
        reply_markup=get_main_menu_inline()
    )
    await callback.answer()
    await state.clear()

@router.callback_query(RegistrationStates.waiting_for_consent, F.data == "consent_no")
async def process_consent_no(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Регистрация не может быть завершена без согласия на обработку персональных данных.\n"
        "Для регистрации начните заново, отправив команду /start."
    )
    await callback.answer()
    await state.clear()  # Очищаем временные данные
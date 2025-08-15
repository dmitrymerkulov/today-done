from dotenv import load_dotenv
import os
import aiohttp
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.db import Database
from bot.keyboards.inline import get_delivery_keyboard, create_calendar, get_back_to_cart_keyboard, get_back_keyboard
from bot.states.order import OrderStates
from bot.keyboards.inline import get_main_menu_inline
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()
YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")

router = Router()

@router.message(F.text == "Заказы")
async def show_orders(message: Message):
    db = Database()
    orders = db.get_orders(message.from_user.id)

    if not orders:
        await message.answer("У вас нет заказов", reply_markup=get_main_menu_inline())
        return

    status_translations = {
        'new': 'Новый',
        'processing': 'В обработке',
        'shipped': 'Отправлен',
        'completed': 'Завершён',
        'cancelled': 'Отменён'
    }
    delivery_translations = {
        'pickup': 'Самовывоз',
        'delivery': 'Доставка'
    }

    text = "Ваши заказы:\n\n"
    current_order_id = None
    for order in orders:
        if order['id'] != current_order_id:
            status = status_translations.get(order['status'], order['status'])
            delivery = delivery_translations.get(order['delivery_method'], order['delivery_method'])
            delivery_date = order['delivery_date'].strftime("%Y-%m-%d %H:%M") if order['delivery_date'] else "Не указана"
            text += f"**Заказ #{order['id']}** ({status}, {delivery}):\n"
            text += f"Дата доставки: {delivery_date}\n"
            current_order_id = order['id']
        text += f"- {order['name']} x {order['quantity']} шт.\n"
        text += "\n"

    await message.answer(text, parse_mode="Markdown", reply_markup=get_main_menu_inline())

@router.callback_query(F.data == "make_order")
async def start_order(callback: CallbackQuery, state: FSMContext):
    db = Database()
    cart_items = db.get_cart(callback.from_user.id)

    if not cart_items:
        await callback.answer("Ваша корзина пуста", show_alert=True)
        return

    await callback.message.edit_text(
        "Выберите способ получения:",
        reply_markup=get_delivery_keyboard()
    )
    await state.set_state(OrderStates.waiting_for_delivery)
    await callback.answer()

@router.callback_query(F.data.startswith("delivery_"))
async def process_delivery(callback: CallbackQuery, state: FSMContext):
    delivery_method = callback.data.split("_")[1]
    db = Database()
    user = db.get_user(callback.from_user.id)
    cart_items = db.get_cart(callback.from_user.id)

    await state.update_data(delivery_method=delivery_method)

    if delivery_method == "delivery" and not user['delivery_address']:
        await callback.message.edit_text(
            "Пожалуйста, отправьте геолокацию для указания адреса доставки.\n"
            "Нажмите на скрепку 📎 и выберите 'Геолокация'.",
            reply_markup=get_back_keyboard()
        )
        await state.set_state(OrderStates.waiting_for_address)
        await callback.answer()
        return

    if delivery_method == "pickup":
        for item in cart_items:
            if not db.reserve_stock(item['product_id'], item['quantity']):
                await callback.message.edit_text(f"Недостаточно товара {item['name']} на складе")
                await state.clear()
                return

        order_id = db.create_order(
            user_id=callback.from_user.id,
            delivery_method=delivery_method,
            delivery_address=None
        )
        db.add_order_items(order_id, cart_items)
        db.clear_cart(callback.from_user.id)

        await callback.message.edit_text(
            "Заказ успешно оформлен!\n"
            "Адрес магазина: г. Щёлково, ул. Вокзальная ул., 1, стр. 2\n"
            "Вы можете забрать товар в любое время с 09:00 до 20:00.",
            reply_markup=get_back_to_cart_keyboard()
        )
        await callback.message.answer("Главное меню:", reply_markup=get_main_menu_inline())
        await state.clear()
    else:
        current_date = datetime.now()
        await callback.message.edit_text(
            "Выберите дату доставки:",
            reply_markup=create_calendar(current_date.year, current_date.month)
        )
        await state.set_state(OrderStates.waiting_for_date)

    await callback.answer()

@router.callback_query(OrderStates.waiting_for_address, F.data == "back_to_previous")
async def back_from_address_order(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Выберите способ получения:",
        reply_markup=get_delivery_keyboard()
    )
    await state.set_state(OrderStates.waiting_for_delivery)
    await callback.answer()

@router.message(OrderStates.waiting_for_address, F.location)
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

    current_date = datetime.now()
    await message.answer(
        f"Адрес сохранён: {address}\nВыберите дату доставки:",
        reply_markup=create_calendar(current_date.year, current_date.month)
    )
    await state.set_state(OrderStates.waiting_for_date)

@router.message(OrderStates.waiting_for_address)
async def process_invalid_address(message: Message):
    await message.answer(
        "Пожалуйста, отправьте геолокацию через кнопку со скрепкой 📎, выбрав 'Геолокация'.",
        reply_markup=get_back_keyboard()
    )

@router.callback_query(F.data.startswith("calendar_"))
async def process_calendar(callback: CallbackQuery, state: FSMContext):
    data = callback.data.split("_")
    action = data[1]

    if action == "ignore":
        await callback.answer()
        return

    state_data = await state.get_data()
    year = state_data.get('year', datetime.now().year)
    month = state_data.get('month', datetime.now().month)

    if action == "prev":
        month -= 1
        if month < 1:
            month = 12
            year -= 1
    elif action == "next":
        month += 1
        if month > 12:
            month = 1
            year += 1
    elif action == "day":
        day = int(data[2])
        selected_date = datetime(year, month, day)
        if selected_date < datetime.now():
            await callback.answer("Нельзя выбрать прошедшую дату", show_alert=True)
            return

        await state.update_data(selected_date=selected_date)
        await callback.message.edit_text(
            "Выберите время доставки (например, 14:00):"
        )
        await state.set_state(OrderStates.waiting_for_time)
        await callback.answer()
        return

    await state.update_data(year=year, month=month)
    await callback.message.edit_reply_markup(
        reply_markup=create_calendar(year, month)
    )
    await callback.answer()

@router.message(OrderStates.waiting_for_time)
async def process_time(message: Message, state: FSMContext):
    try:
        state_data = await state.get_data()
        logger.info(f"State data: {state_data}")

        delivery_method = state_data.get('delivery_method')
        if not delivery_method:
            await message.answer("Ошибка: способ доставки не выбран. Пожалуйста, начните оформление заказа заново.")
            await state.clear()
            return

        time_str = message.text
        delivery_time = datetime.strptime(time_str, "%H:%M")
        selected_date = state_data['selected_date']

        delivery_datetime = selected_date.replace(
            hour=delivery_time.hour,
            minute=delivery_time.minute
        )

        if delivery_datetime < datetime.now():
            await message.answer("Нельзя выбрать прошедшее время")
            return

        db = Database()
        user = db.get_user(message.from_user.id)
        cart_items = db.get_cart(message.from_user.id)

        for item in cart_items:
            if not db.reserve_stock(item['product_id'], item['quantity']):
                await message.answer(f"Недостаточно товара {item['name']} в магазине")
                await state.clear()
                return

        order_id = db.create_order(
            user_id=message.from_user.id,
            delivery_method=delivery_method,
            delivery_address=user['delivery_address'],
            delivery_date=delivery_datetime
        )
        db.add_order_items(order_id, cart_items)
        db.clear_cart(message.from_user.id)

        await message.answer(
            f"Заказ успешно оформлен!\n"
            f"Доставка по адресу: {user['delivery_address']}\n"
            f"Дата и время: {delivery_datetime.strftime('%Y-%m-%d %H:%M')}",
            reply_markup=get_back_to_cart_keyboard()
        )
        await message.answer("Главное меню:", reply_markup=get_main_menu_inline())
        await state.clear()
    except ValueError:
        await message.answer("Пожалуйста, введите время в формате ЧЧ:ММ (например, 14:00)")
    except Exception as e:
        logger.error(f"Error in process_time: {str(e)}")
        await message.answer("Произошла ошибка при оформлении заказа. Пожалуйста, попробуйте снова.")
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from calendar import monthrange
from datetime import datetime


def get_categories_keyboard(categories):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    for category in categories:
        keyboard.inline_keyboard.append([
            InlineKeyboardButton(
                text=category['name'],
                callback_data=f"category_{category['id']}"
            )
        ])
    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text="Назад", callback_data="back_to_menu")
    ])
    return keyboard


def get_products_keyboard(products):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    for product in products:
        keyboard.inline_keyboard.append([
            InlineKeyboardButton(
                text=f"{product['name']} ({product['price']} руб.)",
                callback_data=f"product_{product['id']}"
            )
        ])
    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text="Назад", callback_data="back_to_menu")
    ])
    return keyboard


def get_product_keyboard(category_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад", callback_data=f"back_to_category_{category_id}")]
    ])


def get_cart_keyboard(cart_items):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    for item in cart_items:
        keyboard.inline_keyboard.append([
            InlineKeyboardButton(
                text="-",
                callback_data=f"cart_quantity_{item['id']}_minus"
            ),
            InlineKeyboardButton(
                text=f"{item['quantity']} шт.",
                callback_data="noop"
            ),
            InlineKeyboardButton(
                text="+",
                callback_data=f"cart_quantity_{item['id']}_plus"
            ),
            InlineKeyboardButton(
                text="Удалить",
                callback_data=f"cart_remove_{item['id']}"
            )
        ])

    keyboard.inline_keyboard.append([
        InlineKeyboardButton(
            text="Очистить корзину",
            callback_data="cart_clear"
        ),
        InlineKeyboardButton(
            text="Оформить заказ",
            callback_data="make_order"
        )
    ])
    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text="Назад", callback_data="back_to_menu")
    ])

    return keyboard


def get_profile_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Изменить адрес доставки",
            callback_data="edit_address"
        )],
        [InlineKeyboardButton(text="Назад", callback_data="back_to_menu")]
    ])


def get_delivery_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="Самовывоз",
                callback_data="delivery_pickup"
            ),
            InlineKeyboardButton(
                text="Доставка",
                callback_data="delivery_delivery"
            )
        ],
        [InlineKeyboardButton(text="Назад", callback_data="back_to_cart")]
    ])


def create_calendar(year, month):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])

    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text=f"{year} {month:02d}", callback_data="calendar_ignore")
    ])

    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text="◄", callback_data=f"calendar_prev_{year}_{month}"),
        InlineKeyboardButton(text=" ", callback_data="calendar_ignore"),
        InlineKeyboardButton(text="►", callback_data=f"calendar_next_{year}_{month}")
    ])

    days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text=day, callback_data="calendar_ignore") for day in days
    ])

    _, num_days = monthrange(year, month)
    first_day = datetime(year, month, 1).weekday()

    week = []
    for _ in range(first_day):
        week.append(InlineKeyboardButton(text=" ", callback_data="calendar_ignore"))

    for day in range(1, num_days + 1):
        week.append(InlineKeyboardButton(
            text=str(day),
            callback_data=f"calendar_day_{day}"
        ))
        if len(week) == 7:
            keyboard.inline_keyboard.append(week)
            week = []

    if week:
        while len(week) < 7:
            week.append(InlineKeyboardButton(text=" ", callback_data="calendar_ignore"))
        keyboard.inline_keyboard.append(week)

    keyboard.inline_keyboard.append([
        InlineKeyboardButton(text="Назад", callback_data="back_to_cart")
    ])

    return keyboard


def get_main_menu_inline():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Каталог", callback_data="menu_catalog"),
            InlineKeyboardButton(text="Корзина", callback_data="menu_cart")
        ],
        [
            InlineKeyboardButton(text="Заказы", callback_data="menu_orders"),
            InlineKeyboardButton(text="Личный кабинет", callback_data="menu_profile")
        ]
    ])


def get_back_to_cart_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад", callback_data="back_to_cart")]
    ])

def get_consent_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Согласен",
                callback_data="consent_yes"
            ),
            InlineKeyboardButton(
                text="❌ Не согласен",
                callback_data="consent_no"
            )
        ]
    ])

def get_back_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад", callback_data="back_to_previous")]
    ])
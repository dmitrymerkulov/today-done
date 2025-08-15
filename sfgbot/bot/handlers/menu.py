from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from bot.database.db import Database
from bot.keyboards.inline import get_categories_keyboard, get_main_menu_inline, get_cart_keyboard, get_profile_keyboard, get_products_keyboard

router = Router()

@router.callback_query(lambda c: c.data.startswith("menu_"))
async def process_menu(callback: CallbackQuery):
    action = callback.data.split("_")[1]
    db = Database()

    if action == "catalog":
        categories = db.get_categories()
        await callback.message.edit_text(
            "Выберите категорию:",
            reply_markup=get_categories_keyboard(categories)
        )
    elif action == "cart":
        cart_items = db.get_cart(callback.from_user.id)
        if not cart_items:
            await callback.message.edit_text("Ваша корзина пуста", reply_markup=get_main_menu_inline())
        else:
            total = sum(item['price'] * item['quantity'] for item in cart_items)
            text = "Ваша корзина:\n\n" + "\n".join(
                f"{item['name']} - {item['quantity']} шт. x {item['price']} руб."
                for item in cart_items
            ) + f"\n\nИтого: {total} руб."
            await callback.message.edit_text(text, reply_markup=get_cart_keyboard(cart_items))
    elif action == "orders":
        orders = db.get_orders(callback.from_user.id)
        if not orders:
            await callback.message.edit_text("У вас нет заказов", reply_markup=get_main_menu_inline())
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

        await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=get_main_menu_inline())
    elif action == "profile":
        user = db.get_user(callback.from_user.id)
        if not user:
            await callback.message.edit_text("Пользователь не найден", reply_markup=get_main_menu_inline())
            return

        text = (
            f"Имя: {user['full_name']}\n"
            f"Телефон: {user['phone']}\n"
            f"Адрес доставки: {user['delivery_address'] or 'Не указан'}"
        )
        keyboard = get_profile_keyboard()
        keyboard.inline_keyboard.extend(get_main_menu_inline().inline_keyboard)
        await callback.message.edit_text(text, reply_markup=keyboard)

    await callback.answer()

@router.callback_query(F.data.startswith("back_to_"))
async def process_back(callback: CallbackQuery):
    action = callback.data.split("_")[2]
    db = Database()

    try:
        if action == "menu":
            await callback.message.edit_text(
                "Главное меню:",
                reply_markup=get_main_menu_inline()
            )
        elif action == "category":
            category_id = int(callback.data.split("_")[3])
            products = db.get_products_by_category(category_id)
            # Проверяем, является ли сообщение медиа
            if callback.message.photo:  # Если сообщение содержит фото
                await callback.message.delete()  # Удаляем сообщение с фото
                await callback.message.answer(
                    "Товары в категории:",
                    reply_markup=get_products_keyboard(products)
                )
            else:
                await callback.message.edit_text(
                    "Товары в категории:",
                    reply_markup=get_products_keyboard(products)
                )
        elif action == "cart":
            cart_items = db.get_cart(callback.from_user.id)
            if not cart_items:
                await callback.message.edit_text("Ваша корзина пуста", reply_markup=get_main_menu_inline())
            else:
                total = sum(item['price'] * item['quantity'] for item in cart_items)
                text = "Ваша корзина:\n\n" + "\n".join(
                    f"{item['name']} - {item['quantity']} шт. x {item['price']} руб."
                    for item in cart_items
                ) + f"\n\nИтого: {total} руб."
                await callback.message.edit_text(text, reply_markup=get_cart_keyboard(cart_items))

    except TelegramBadRequest as e:
        if "there is no text in the message to edit" in str(e):
            # Если сообщение не текстовое, удаляем его и отправляем новое
            await callback.message.delete()
            if action == "menu":
                await callback.message.answer(
                    "Главное меню:",
                    reply_markup=get_main_menu_inline()
                )
            elif action == "category":
                category_id = int(callback.data.split("_")[3])
                products = db.get_products_by_category(category_id)
                await callback.message.answer(
                    "Товары в категории:",
                    reply_markup=get_products_keyboard(products)
                )
            elif action == "cart":
                cart_items = db.get_cart(callback.from_user.id)
                if not cart_items:
                    await callback.message.answer("Ваша корзина пуста", reply_markup=get_main_menu_inline())
                else:
                    total = sum(item['price'] * item['quantity'] for item in cart_items)
                    text = "Ваша корзина:\n\n" + "\n".join(
                        f"{item['name']} - {item['quantity']} шт. x {item['price']} руб."
                        for item in cart_items
                    ) + f"\n\nИтого: {total} руб."
                    await callback.message.answer(text, reply_markup=get_cart_keyboard(cart_items))
        else:
            raise  # Если другая ошибка, пробрасываем её дальше

    await callback.answer()
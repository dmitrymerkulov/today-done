from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.db import Database
from bot.keyboards.inline import get_cart_keyboard, get_main_menu_inline
from bot.states.cart import CartStates

router = Router()


async def display_cart(message: Message, callback: CallbackQuery = None):
    db = Database()
    cart_items = db.get_cart(message.from_user.id)

    if not cart_items:
        text = "Ваша корзина пуста"
        if callback:
            await callback.message.edit_text(text)
        else:
            await message.answer(text)
        await message.answer("Главное меню:", reply_markup=get_main_menu_inline())
        return False

    total = sum(item['price'] * item['quantity'] for item in cart_items)
    text = "Ваша корзина:\n\n" + "\n".join(
        f"{item['name']} - {item['quantity']} шт. x {item['price']} руб."
        for item in cart_items
    ) + f"\n\nИтого: {total} руб."

    try:
        if callback:
            await callback.message.edit_text(text, reply_markup=get_cart_keyboard(cart_items))
        else:
            await message.answer(text, reply_markup=get_cart_keyboard(cart_items))
    except Exception as e:
        if callback:
            await callback.message.answer(text, reply_markup=get_cart_keyboard(cart_items))
        else:
            await message.answer(text, reply_markup=get_cart_keyboard(cart_items))

    return True


@router.message(F.text == "Корзина")
async def show_cart(message: Message):
    await display_cart(message)


@router.callback_query(F.data.startswith("cart_quantity_"))
async def change_quantity(callback: CallbackQuery, state: FSMContext):
    _, _, cart_item_id, action = callback.data.split("_")
    cart_item_id = int(cart_item_id)

    db = Database()
    cart_items = db.get_cart(callback.from_user.id)
    cart_item = next((item for item in cart_items if item['id'] == cart_item_id), None)

    if not cart_item:
        await callback.message.edit_text("Товар не найден в корзине")
        await callback.message.answer("Главное меню:", reply_markup=get_main_menu_inline())
        await callback.answer()
        return

    new_quantity = cart_item['quantity'] + (1 if action == "plus" else -1)

    if new_quantity <= 0:
        db.remove_from_cart(cart_item_id)
    else:
        if new_quantity > cart_item['stock_quantity']:
            await callback.answer("Нельзя заказать больше, чем есть в магазине", show_alert=True)
            return
        db.update_cart_quantity(cart_item_id, new_quantity)

    cart_items = db.get_cart(callback.from_user.id)
    if not cart_items:
        await callback.message.edit_text("Ваша корзина пуста")
        await callback.message.answer("Главное меню:", reply_markup=get_main_menu_inline())
        await callback.answer()
        return

    total = sum(item['price'] * item['quantity'] for item in cart_items)
    text = "Ваша корзина:\n\n" + "\n".join(
        f"{item['name']} - {item['quantity']} шт. x {item['price']} руб."
        for item in cart_items
    ) + f"\n\nИтого: {total} руб."

    try:
        await callback.message.edit_text(text, reply_markup=get_cart_keyboard(cart_items))
    except Exception as e:
        await callback.message.answer(text, reply_markup=get_cart_keyboard(cart_items))

    await callback.answer()


@router.callback_query(F.data == "cart_clear")
async def clear_cart(callback: CallbackQuery):
    db = Database()
    db.clear_cart(callback.from_user.id)
    await callback.message.edit_text("Корзина очищена")
    await callback.message.answer("Главное меню:", reply_markup=get_main_menu_inline())
    await callback.answer()


@router.callback_query(F.data.startswith("cart_remove_"))
async def remove_from_cart(callback: CallbackQuery):
    cart_item_id = int(callback.data.split("_")[2])
    db = Database()
    db.remove_from_cart(cart_item_id)

    cart_items = db.get_cart(callback.from_user.id)
    if not cart_items:
        await callback.message.edit_text("Ваша корзина пуста")
        await callback.message.answer("Главное меню:", reply_markup=get_main_menu_inline())
        await callback.answer()
        return

    total = sum(item['price'] * item['quantity'] for item in cart_items)
    text = "Ваша корзина:\n\n" + "\n".join(
        f"{item['name']} - {item['quantity']} шт. x {item['price']} руб."
        for item in cart_items
    ) + f"\n\nИтого: {total} руб."

    try:
        await callback.message.edit_text(text, reply_markup=get_cart_keyboard(cart_items))
    except Exception as e:
        await callback.message.answer(text, reply_markup=get_cart_keyboard(cart_items))

    await callback.answer()
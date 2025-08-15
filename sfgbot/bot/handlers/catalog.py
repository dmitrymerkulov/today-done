from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.db import Database
from bot.keyboards.inline import get_categories_keyboard, get_products_keyboard, get_product_keyboard, \
    get_back_to_cart_keyboard
from bot.states.cart import CartStates
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = Router()


@router.message(F.text == "Каталог")
async def show_catalog(message: Message):
    db = Database()
    categories = db.get_categories()
    await message.answer(
        "Выберите категорию:",
        reply_markup=get_categories_keyboard(categories)
    )


@router.callback_query(F.data.startswith("category_"))
async def show_products(callback: CallbackQuery):
    category_id = int(callback.data.split("_")[1])
    db = Database()
    products = db.get_products_by_category(category_id)

    await callback.message.edit_text(
        "Товары в категории:",
        reply_markup=get_products_keyboard(products)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("product_"))
async def show_product(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split("_")[1])
    db = Database()
    product = db.get_product(product_id)

    category_id = product['category_id']

    caption = (
        f"{product['name']}\n\n"
        f"Описание: {product['description']}\n"
        f"Цена: {product['price']} руб.\n"
        f"В наличии: {product['stock_quantity']} шт.\n\n"
        f"Введите количество для добавления в корзину:"
    )

    if product['photo_url']:
        try:
            await callback.message.answer_photo(
                photo=product['photo_url'],
                caption=caption,
                reply_markup=get_product_keyboard(category_id)
            )
            await callback.message.delete()
        except Exception as e:
            logger.error(f"Failed to send photo for product {product_id}: {str(e)}")
            try:
                await callback.message.edit_text(caption, reply_markup=get_product_keyboard(category_id))
            except Exception as edit_error:
                logger.error(f"Failed to edit message: {str(edit_error)}")
                await callback.message.answer(caption, reply_markup=get_product_keyboard(category_id))
    else:
        try:
            await callback.message.edit_text(caption, reply_markup=get_product_keyboard(category_id))
        except Exception as e:
            logger.error(f"Failed to edit message: {str(e)}")
            await callback.message.answer(caption, reply_markup=get_product_keyboard(category_id))

    await state.set_state(CartStates.waiting_for_quantity)
    await state.update_data(product_id=product_id, category_id=category_id)
    await callback.answer()


@router.message(CartStates.waiting_for_quantity)
async def process_quantity(message: Message, state: FSMContext):
    db = Database()
    data = await state.get_data()
    product_id = data.get('product_id')
    category_id = data.get('category_id')
    product = db.get_product(product_id)

    try:
        quantity = int(message.text)
        if quantity <= 0:
            await message.answer("Количество должно быть больше 0", reply_markup=get_product_keyboard(category_id))
            return
        if quantity > product['stock_quantity']:
            await message.answer(
                f"Нельзя добавить больше, чем есть в магазине ({product['stock_quantity']} шт.)",
                reply_markup=get_product_keyboard(category_id)
            )
            return
    except ValueError:
        await message.answer("Пожалуйста, введите число", reply_markup=get_product_keyboard(category_id))
        return

    db.add_to_cart(message.from_user.id, product_id, quantity)

    await message.answer(
        f"Добавлено {quantity} шт. {product['name']} в корзину!",
        reply_markup=get_back_to_cart_keyboard()
    )
    await state.clear()
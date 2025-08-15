from aiogram.fsm.state import State, StatesGroup

class OrderStates(StatesGroup):
    waiting_for_delivery = State()
    waiting_for_address = State()
    waiting_for_date = State()
    waiting_for_time = State()
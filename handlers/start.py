from aiogram import Router, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from .question_test import start_test as start_questions_test
from .horoscope_test import start_test as start_horoscope_test

router = Router()

def make_start_keyboard():
    keyboard = [
        [InlineKeyboardButton(text="🔮 Совместимость по гороскопу", callback_data="start_horoscope")],
        [InlineKeyboardButton(text="📝 Тест на процент совместимости", callback_data="start_questions")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


@router.message(CommandStart(deep_link=True))
async def start_handler_with_param(message: types.Message, command: CommandStart, state: FSMContext):
    param = command.args

    if param == "horoscope":
        await start_horoscope_test(message, state)
    elif param == "questions":
        await start_questions_test(message, state)
    else:
        await message.answer("Приветствую. \n\nВыбери тест:", reply_markup=make_start_keyboard())


@router.message(CommandStart())
async def start_handler(message: types.Message):
    await message.answer("Приветствую. \n\nВыбери тест:", reply_markup=make_start_keyboard())


@router.callback_query(F.data == "start_horoscope")
async def start_horoscope(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.delete()
    await start_horoscope_test(callback.message, state)


@router.callback_query(F.data == "start_questions")
async def start_questions(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.delete()
    await start_questions_test(callback.message, state)

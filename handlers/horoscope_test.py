from aiogram import Router, types, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

class HoroscopeTest(StatesGroup):
    q1 = State()
    q2 = State()

QUESTIONS = {
    "q1": {
        "text": "Какой знак зодиака у макана?",
        "options": ["Овен", "Телец", "Близнецы", "Рак",
                    "Лев", "Дева", "Весы", "Скорпион",
                    "Стрелец", "Козерог", "Водолей", "Рыбы"],
        "answer": "Близнецы"
    },
    "q2": {
        "text": "Какой знак зодиака подошёл бы Макану?",
        "options": ["Овен", "Телец", "Близнецы", "Рак",
                    "Лев", "Дева", "Весы", "Скорпион",
                    "Стрелец", "Козерог", "Водолей", "Рыбы"],
        "answer": "Козерог"
    },
}

def make_keyboard(options, done_button=True):
    buttons = [[InlineKeyboardButton(text=opt, callback_data=f"opt:{opt}")] for opt in options]
    if done_button:
        buttons.append([InlineKeyboardButton(text="✅ Дальше", callback_data="next")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@router.message(Command("horoscope"))
async def start_test(message: types.Message, state: FSMContext):
    await state.set_state(HoroscopeTest.q1)
    await state.update_data(answers={})
    q = QUESTIONS["q1"]
    await message.answer(q["text"], reply_markup=make_keyboard(q["options"]))

@router.callback_query(F.data.startswith("opt:"))
async def option_selected(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    answers = data.get("answers", {})

    current_state = await state.get_state()
    question_key = current_state.split(":")[-1]

    selected = callback.data.split("opt:")[1]

    answers[question_key] = [selected]
    await state.update_data(answers=answers)

    await callback.answer(f"Выбран ответ: {selected}", show_alert=False)

@router.callback_query(F.data == "next")
async def go_next(callback: types.CallbackQuery, state: FSMContext):
    current_state = await state.get_state()

    if current_state == HoroscopeTest.q1.state:
        await state.set_state(HoroscopeTest.q2)
        q = QUESTIONS["q2"]
        await callback.message.edit_text(q["text"], reply_markup=make_keyboard(q["options"]))

    elif current_state == HoroscopeTest.q2.state:
        data = await state.get_data()
        answers = data.get("answers", {})

        correct_count = 0
        result_text = "🔮 Результаты гороскоп-теста:\n\n"

        for q, info in QUESTIONS.items():
            user_ans = answers.get(q, ["—"])[0]
            correct_ans = info["answer"]
            if user_ans == correct_ans:
                correct_count += 1
                result_text += f"Угадал(а). {info['text']}\nТвой ответ: {user_ans} (верно)\n\n"
            else:
                result_text += f"НЕПРАВИЛЬНО. {info['text']}\nТвой ответ: {user_ans}, правильный: {correct_ans}\n\n"

        if correct_count == 2:
            result_text += "Отлично! Оба ответа верные, совместимость: 100%."
        elif correct_count == 1:
            result_text += "Можно было постараться. Всего 1 из 2. Совместимость: 50%."
        else:
            result_text += "Это было ужасно. Совместимость: 0%"

        await callback.message.edit_text(result_text)
        await state.clear()

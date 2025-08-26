from aiogram import Router, types, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

class QuestionTest(StatesGroup):
    q1 = State()
    q2 = State()
    q3 = State()
    q4 = State()
    q5 = State()

QUESTIONS = {
    "q1": {
        "text": "Последний альбом макана называется ...LAND",
        "options": ["БРАТ", "ZOV", "MOPS", "BRAT"],
        "answer": "BRAT"
    },
    "q2": {
        "text": "Какой у тебя любимый исполнитель?",
        "options": ["MACAN", "nkei", "MORGENSHTERN", "Не знаю"],
        "answer": "MACAN"
    },
    "q3": {
        "text": "Ты любишь серьезных парней?",
        "options": ["Да", "Нет"],
        "answer": "Да"
    },
    "q4": {
        "text": "Твоя любимая песня?",
        "options": ["ASPHALT 8 - MACAN", "Любая песня нкея"],
        "answer": "ASPHALT 8 - MACAN"
    },
    "q5": {
        "text": "Забив 5 на 5 или ужин в ресторане?",
        "options": ["Забив 5 на 5", "Ужин в ресторане"],
        "answer": "Забив 5 на 5"
    }
}

def make_keyboard(options, done_button=True):
    buttons = [[InlineKeyboardButton(text=opt, callback_data=f"q_opt:{opt}")] for opt in options]
    if done_button:
        buttons.append([InlineKeyboardButton(text="✅ Дальше", callback_data="q_next")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@router.message(Command("questions"))
async def start_test(message: types.Message, state: FSMContext):
    await state.set_state(QuestionTest.q1)
    await state.update_data(answers={})
    q = QUESTIONS["q1"]
    await message.answer(q["text"], reply_markup=make_keyboard(q["options"]))

@router.callback_query(F.data.startswith("q_opt:"))
async def option_selected(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    answers = data.get("answers", {})

    current_state = await state.get_state()
    question_key = current_state.split(":")[-1]

    selected = callback.data.split("q_opt:")[1]

    answers[question_key] = [selected]
    await state.update_data(answers=answers)

    await callback.answer(f"Выбран ответ: {selected}", show_alert=False)

@router.callback_query(F.data == "q_next")
async def go_next(callback: types.CallbackQuery, state: FSMContext):
    current_state = await state.get_state()

    if current_state == QuestionTest.q1.state:
        await state.set_state(QuestionTest.q2)
        q = QUESTIONS["q2"]
        await callback.message.edit_text(q["text"], reply_markup=make_keyboard(q["options"]))

    elif current_state == QuestionTest.q2.state:
        await state.set_state(QuestionTest.q3)
        q = QUESTIONS["q3"]
        await callback.message.edit_text(q["text"], reply_markup=make_keyboard(q["options"]))

    elif current_state == QuestionTest.q3:
        await state.set_state(QuestionTest.q4)
        q = QUESTIONS["q4"]
        await callback.message.edit_text(q["text"], reply_markup=make_keyboard(q["options"]))

    elif current_state == QuestionTest.q4:
        await state.set_state(QuestionTest.q5)
        q = QUESTIONS["q5"]
        await callback.message.edit_text(q["text"], reply_markup=make_keyboard(q["options"]))

    elif current_state == QuestionTest.q5.state:
        data = await state.get_data()
        answers = data.get("answers", {})

        correct_count = 0
        result_text = "Результаты теста на совместимость:\n\n"

        for q, info in QUESTIONS.items():
            user_ans = answers.get(q, ["—"])[0]
            correct_ans = info["answer"]
            if user_ans == correct_ans:
                correct_count += 1
                result_text += f"Угадал(а). {info['text']}\nТвой ответ: {user_ans} (верно)\n\n"
            else:
                result_text += f"Думай перед ответом. {info['text']}\nТвой ответ: {user_ans}, правильный: {correct_ans}\n\n"

        if correct_count > 3:
            result_text += f"Поздравляю. Ты ответил(а) правильно на {correct_count}/5 Совместимость 100%."
        elif correct_count == 3:
            result_text += f"Могло быть и хуже. Ты ответил(а) правильно на {correct_count}/5 Совместимость: 50%."
        else:
            result_text += f"Ужасно. Старайся лучше. Правильных ответов {correct_count}/5. Совместимость НОЛЬ%"

        await callback.message.edit_text(result_text)
        await state.clear()
import random
import json
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8737483234:AAER_AzKJpuuq8hNxWOavR1ktSvtq54cFXo"
DATA_FILE = "users.json"

import os
TOKEN = os.getenv("TOKEN")

waiting_for_name = set()
waiting_mood = set()

mood_stats = {}

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(user_data, f, ensure_ascii=False, indent=2)

user_data = load_data()

CREATOR_TEXT = "\n\n💖 хвалить тут\nпиши скорее : @lera_Durman"

messages = [
    "Сегодня ты справишься со всеми трудностями",
    "Ты НАМНОГО сильнее, чем думаешь. Жучок, всегда помни об этом",
    "Журавлик, ты на правильном пути, все сложится наилучшим образом",
    "Твой потенциал НАМНОГО БОЛЬШЕ, чем ты думаешь",
    "Твоя харизма сегодня сразит немало людей"
]

advice = [
    "Сделай маленький шаг сегодня",
    "Ты обязательно справишься, бусинка 🤍",
    "Не сравнивай себя с другими. И так понятно, что ты лучше"
]

easter_eggs = [
    "Помни, что я рядом..",
    "Ты важен(важна), даже если не веришь в это",
    "Это сообщение не случайно, ОНО - твой знак 🤍",
    "Поддерживаю тебя, буська",
    "Закрой глаза и представь, что я рядом. Ты не один/одна🤍",
    "Лучшее лекарство от всего - частичка тепла. Дарю тебе свое",
    "Крепко-крепко тебя обнимаю"
]

names = ["бусинка", "солнышко", "журавлик", "котик", "лучик"]

def get_name():
    return random.choice(names)

def maybe_easter():
    if random.randint(1, 10) == 1:
        return random.choice(easter_eggs)
    return None

def main_menu():
    return ReplyKeyboardMarkup(
        [
            ["Послание дня"],
            ["Совет дня"],
            ["💬 Как ты?"],
            ["💖 Хочу тепла"],
            ["🎲 Сюрприз"],
            ["🧠 Вопрос на подумать"],
            ["📊 Наша связь"],
            ["Связаться с создателем"]
        ],
        resize_keyboard=True
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    waiting_for_name.add(user_id)

    await update.message.reply_text(
        "Привет, мой милый друг! Подскажи мне, как к тебе лучше обращаться? 😊"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    user_id = str(update.message.from_user.id)
    text = update.message.text.strip()

    user = user_data.get(user_id)

    if isinstance(user, str):
        user_data[user_id] = {
            "name": user,
            "messages": 1
        }
        save_data()
        user = user_data[user_id]

    # 👤 имя
    if user_id in waiting_for_name:
        user_data[user_id] = {
            "name": text,
            "messages": 1
        }
        save_data()
        waiting_for_name.remove(user_id)

        await update.message.reply_text(
            f"{text}, приятно познакомиться 💖",
            reply_markup=main_menu()
        )
        return

    if not user:
        await update.message.reply_text("Нажми /start сначала 🤍")
        return

    name = user["name"]

    user["messages"] += 1
    save_data()
    count = user["messages"]

    # 📊 периодический отклик
    if count % 10 == 0:
        await update.message.reply_text(
            f"{name}, мы с тобой уже {count} раз пересеклись 🤍\nМне это нравится"
        )

    # 💬 КАК ТЫ (вход)
    if text == "💬 Как ты?":
        waiting_mood.add(user_id)

        keyboard = ReplyKeyboardMarkup(
            [["хорошо 😊", "норм 😐"], ["плохо 😔"]],
            resize_keyboard=True
        )

        await update.message.reply_text(
            "Как ты себя сейчас чувствуешь? Поделись со мной 🤍",
            reply_markup=keyboard
        )
        return

    # 💥 ОТВЕТ НА НАСТРОЕНИЕ (СРАЗУ В TELEGRAM К ТЕБЕ)
    if user_id in waiting_mood and text in ["хорошо 😊", "норм 😐", "плохо 😔"]:
        waiting_mood.remove(user_id)

        mood_stats.setdefault(user_id, {"good": 0, "neutral": 0, "bad": 0})

        tg_link = "https://t.me/lera_Durman"

        if "хорошо" in text:
            mood_stats[user_id]["good"] += 1

            msg = (
                f"{name}, рад это слышать 🤍\n\n"
                f"Если захочешь — можем обсудить это подробнее или просто поболтать:\n"
                f"👉 {tg_link}"
            )

        elif "норм" in text:
            mood_stats[user_id]["neutral"] += 1

            msg = (
                f"{name}, понял тебя 🤍\n\n"
                f"Если хочешь обсудить — я рядом:\n"
                f"👉 {tg_link}"
            )

        else:
            mood_stats[user_id]["bad"] += 1

            msg = (
                f"{name}, я рядом 🤍\n\n"
                f"Если захочешь выговориться — напиши мне:\n"
                f"👉 {tg_link}"
            )

        await update.message.reply_text(msg, reply_markup=main_menu())
        return

    # 📩 послание (ТВОИ ТЕКСТЫ НЕ ТРОГАЮ)
    if text == "Послание дня":
        msg = random.choice(messages)
        secret = maybe_easter()

        await update.message.reply_text(
            f"{name}, {msg}{CREATOR_TEXT}" +
            (f"\n\n{secret}" if secret else "")
        )
        return

    # 💡 совет
    if text == "Совет дня":
        msg = random.choice(advice)
        secret = maybe_easter()

        await update.message.reply_text(
            f"{name}, {msg}{CREATOR_TEXT}" +
            (f"\n\n{secret}" if secret else "")
        )
        return

    # 💖 тепло
    if text == "💖 Хочу тепла":
        warm = [
            "Обнимаю тебя крепко-крепко 🤍",
            "Я мысленно рядом с тобой 💖",
            "Лови частичку моего тепла ✨",
            "Ты милашка. Всегда помни об этом 🌿",
            "Что это за красотулина мне пишет??"
        ]

        secret = maybe_easter()

        msg = f"{name}, {random.choice(warm)}{CREATOR_TEXT}"

        if secret:
            msg += f"\n\n{secret}"

        await update.message.reply_text(msg)
        return

    # 🎲 сюрприз
    if text == "🎲 Сюрприз":
        surprise = [
            "Ты сегодня справишься 💪",
            "Сделай шаг — и станет легче",
            "Ты больше, чем думаешь ✨"
        ]

        await update.message.reply_text(
            f"{name}, {random.choice(surprise)}{CREATOR_TEXT}"
        )
        return

    # 🧠 вопрос
    if text == "🧠 Вопрос на подумать":
        questions = [
            "Какое воспоминание из детства запомнилось тебе больше всего?",
            "Есть ли человек, которому ты можешь доверить всё?",
            "Когда ты последний раз чувствовал(а) себя собой?",
            "Чего ты боишься больше всего?"
        ]

        await update.message.reply_text(
            f"{name}, {random.choice(questions)}{CREATOR_TEXT}"
        )
        return

    # 📊 связь
    if text == "📊 Наша связь":
        phrases = [
            f"{name}, мы с тобой уже {count} раз пересекались 🤍",
            f"Я насчитал(а) {count} разговоров…",
            f"{count} раз ты уже был(а) здесь 💖"
        ]

        await update.message.reply_text(random.choice(phrases))
        return

    # создатель
    if text == "Связаться с создателем":
        await update.message.reply_text("Напиши сюда: @lera_Durman 💌")
        return


if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Бот запущен...")
    app.run_polling()
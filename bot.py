import os
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message

# ==========================
# НАСТРОЙКИ
# ==========================

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("Переменная окружения BOT_TOKEN не задана.")

REPORT_GROUP_ID = -1003506483867

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
    )
)

dp = Dispatcher()

user_states = {}


# ==========================
# КОМАНДЫ
# ==========================

@dp.message(Command("start"))
async def start(message: Message):
    if message.chat.type != "private":
        return

    await message.answer(
        "📋 Система подачи отчетов\n\n"
        "Используйте команду /report"
    )


@dp.message(Command("report"))
async def report(message: Message):

    if message.chat.type != "private":
        await message.reply(
            "❌ Подавать отчеты можно только в личных сообщениях бота."
        )
        return

    user_states[message.from_user.id] = {
        "step": "number"
    }

    await message.answer(
        "Введите номер отчета:"
    )


@dp.message(Command("groupid"))
async def groupid(message: Message):

    if message.chat.type in ["group", "supergroup"]:
        await message.answer(
            f"ID группы:\n<code>{message.chat.id}</code>"
        )


# ==========================
# ОБРАБОТКА
# ==========================

@dp.message()
async def process(message: Message):

    if message.chat.type != "private":
        return

    user_id = message.from_user.id

    if user_id not in user_states:
        return

    state = user_states[user_id]

    if state["step"] == "number":

        if not message.text:
            await message.answer(
                "Введите номер текстом."
            )
            return

        state["number"] = message.text
        state["step"] = "comment"

        await message.answer(
            "Введите комментарий.\n"
            "Если его нет — отправьте '-'."
        )
        return

    if state["step"] == "comment":

        if not message.text:
            await message.answer(
                "Комментарий должен быть текстом."
            )
            return

        state["comment"] = message.text
        state["step"] = "proof"

        await message.answer(
            "Отправьте фото или видео."
        )
        return

    if state["step"] == "proof":

        username = (
            f"@{message.from_user.username}"
            if message.from_user.username
            else "Отсутствует"
        )

        profile = (
            f"<a href='tg://user?id={message.from_user.id}'>"
            f"Открыть профиль</a>"
        )

        caption = (
            "📋 <b>НОВЫЙ ОТЧЕТ</b>\n\n"
            f"🔹 Номер: {state['number']}\n"
            f"🔹 Комментарий: {state['comment']}\n\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "<b>Отправитель:</b>\n"
            f"👤 {profile}\n"
            f"📎 Username: {username}\n"
            f"🆔 ID: <code>{message.from_user.id}</code>"
        )

        try:

            if message.photo:
                await bot.send_photo(
                    REPORT_GROUP_ID,
                    message.photo[-1].file_id,
                    caption=caption
                )

            elif message.video:
                await bot.send_video(
                    REPORT_GROUP_ID,
                    message.video.file_id,
                    caption=caption
                )

            else:
                await message.answer(
                    "❌ Нужно отправить фото или видео."
                )
                return

            await message.answer(
                "✅ Отчет успешно отправлен."
            )

            del user_states[user_id]

        except Exception as e:
            await message.answer(
                f"Ошибка:\n<code>{e}</code>"
            )


# ==========================
# ЗАПУСК
# ==========================

async def main():
    print("Бот запущен.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

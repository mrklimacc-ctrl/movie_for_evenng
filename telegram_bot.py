"""Telegram-интерфейс для выбора фильмов из Google Sheets."""

import asyncio
import logging
import os

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from films import MovieManager
from repository.from_gsheets import FilmsGSheets

load_dotenv()
logger = logging.getLogger(__name__)
SHEETS_LOCK = asyncio.Lock()


def _get_film(number: int):
    """Загружает и выбирает фильм через существующий репозиторий Google Sheets."""
    with MovieManager(db=FilmsGSheets()) as catalog:
        if not catalog._films:
            return None
        return catalog.check_film_by_id(number)


def _choose_film(title: str) -> str | None:
    """Перемещает выбранный фильм из films в removed в Google Sheets."""
    with MovieManager(db=FilmsGSheets()) as catalog:
        if not catalog._films or title not in catalog._films:
            return None
        catalog.cur_film_name = title
        return catalog.choose_film()


def _format_film(film) -> str:
    freshness = "новый" if film.is_new else "не новый"
    return (
        f'Тебе выпал {freshness} фильм «{film.title_ru}» ({film.title_en})\n'
        f"Год: {film.year}\n"
        f"Длительность: {film.duration_min} минут(-ы)\n"
        f"Страна: {film.country}\n"
        f"Жанр: {film.genre}\n"
        f"Средний рейтинг: {film.avg_rating:.1f}\n"
        f"Режиссер: {film.director}"
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("film_title", None)
    await update.message.reply_text(
        "Добро пожаловать в приложение для выбора фильма на вечер!\n"
        "Введи любое число, чтобы выбрать фильм."
    )


async def number_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        number = int(update.message.text.strip())
    except (TypeError, ValueError):
        await update.message.reply_text("Введи любое целое число.")
        return

    try:
        async with SHEETS_LOCK:
            film = await asyncio.to_thread(_get_film, number)
    except Exception:
        logger.exception("Не удалось загрузить список фильмов из Google Sheets")
        await update.message.reply_text(
            "Не удалось подключиться к списку фильмов. Проверь доступ к Google Sheets и попробуй позже."
        )
        return

    if film is None:
        context.user_data.pop("film_title", None)
        await update.message.reply_text("В списке больше нет фильмов.")
        return

    context.user_data["film_title"] = film.title_ru
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("Да, выбираю", callback_data="choose"),
          InlineKeyboardButton("Нет, другой", callback_data="retry")]]
    )
    await update.message.reply_text(_format_film(film), reply_markup=keyboard)


async def decision(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    title = context.user_data.get("film_title")
    if not title:
        await query.edit_message_text("Сначала введи число, чтобы получить фильм. Напиши /start.")
        return

    if query.data == "retry":
        context.user_data.pop("film_title", None)
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text("Тогда повторим процедуру. Введи любое число.")
        return

    try:
        async with SHEETS_LOCK:
            removed = await asyncio.to_thread(_choose_film, title)
    except Exception:
        logger.exception("Не удалось переместить фильм в просмотренные в Google Sheets")
        await query.message.reply_text("Не удалось обновить таблицу. Попробуй позже.")
        return

    context.user_data.pop("film_title", None)
    await query.edit_message_reply_markup(reply_markup=None)
    if removed is None:
        await query.message.reply_text(
            "Этот фильм уже отсутствует в списке. Введи число, чтобы выбрать другой."
        )
        return

    await query.message.reply_text(
        f'Фильм «{removed}» перемещен в просмотренные.\n'
        "Наша компания желает Вам приятного просмотра!\n\n"
        "Чтобы выбрать еще один фильм, введи любое число."
    )


def main() -> None:
    token = os.getenv("TELEGRAM_API_KEY")
    if not token:
        raise RuntimeError("Не задан TELEGRAM_API_KEY в .env")

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(decision, pattern="^(choose|retry)$"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, number_received))
    logger.info("Telegram-бот запущен")
    application.run_polling()


if __name__ == "__main__":
    main()

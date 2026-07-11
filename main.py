import asyncio
import os

from aiogram import Bot, Dispatcher, types
from aiogram.enums import ParseMode, ContentType
from aiogram.filters import Command
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Инициализация бота и диспетчера
BOT_TOKEN = '8689534383:AAE3Yr9MBDCO2aubks2OdDooJa8LDXLJmBM'


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Эмодзи-триггер
TRIGGER_EMOJI = "🎰"


def contains_emoji(text: str, emoji: str) -> bool:
    """Проверяет содержит ли текст указанный эмодзи"""
    if not text:
        return False
    return emoji in text


async def handle_trigger_message(message: types.Message):
    """Общая логика обработки сообщений с триггером"""
    # Игнорируем сообщения от самого бота
    if message.from_user and message.from_user.id == bot.id:
        return

    try:
        # Сохраняем информацию о пользователе
        user = message.from_user
        user_mention = f"<a href='tg://user?id={user.id}'>{user.full_name}</a>"
        username = f"@{user.username}" if user.username else user.full_name

        # Проверяем, является ли сообщение комментарием к посту
        is_comment_to_post = False
        
        if message.reply_to_message:
            reply_msg = message.reply_to_message
            
            # Проверяем признаки комментария к посту канала
            if (reply_msg.forward_from_chat and reply_msg.forward_from_chat.type == 'channel') or \
               (reply_msg.sender_chat and reply_msg.sender_chat.type == 'channel'):
                is_comment_to_post = True

        # Если пользователь пишет в комментариях к посту, не удаляем
        if is_comment_to_post:
            return

        # Удаляем сообщение пользователя
        await message.delete()

        # Отправляем напоминание
        reminder_text = (
            f"{user_mention}, пожалуйста, пиши в комментариях к посту!\n"
            f"Иначе твой выигрыш не будет засчитан. {TRIGGER_EMOJI}\n\n"
            f"👉 Найди пост с конкурсом в канале и напиши свой ответ там."
        )
        
        await message.answer(
            reminder_text,
            parse_mode=ParseMode.HTML,
            disable_notification=False
        )

    except Exception:
        # Игнорируем ошибки в продакшене
        pass


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    await message.answer(
        "Бот для модерации группового чата запущен!\n"
        f"Я буду удалять сообщения с эмодзи {TRIGGER_EMOJI} и напоминать "
        "пользователям писать в комментариях к посту."
    )


@dp.message(lambda message: message.content_type == ContentType.DICE)
async def dice_handler(message: types.Message):
    """Обработчик для сообщений с игральными костями (dice)"""
    if message.dice and message.dice.emoji == TRIGGER_EMOJI:
        await handle_trigger_message(message)


@dp.message()
async def moderate_messages(message: types.Message):
    """
    Основной обработчик для всех остальных типов сообщений
    """
    # Игнорируем сообщения от самого бота
    if message.from_user and message.from_user.id == bot.id:
        return

    # Проверяем наличие эмодзи-триггера в разных типах сообщений
    has_trigger = False
    
    # Проверка для обычного текста
    if message.text and contains_emoji(message.text, TRIGGER_EMOJI):
        has_trigger = True
    
    # Проверка для подписей к медиа
    elif message.caption and contains_emoji(message.caption, TRIGGER_EMOJI):
        has_trigger = True
    
    # Проверка для стикеров
    elif message.sticker and message.sticker.emoji and contains_emoji(message.sticker.emoji, TRIGGER_EMOJI):
        has_trigger = True

    if has_trigger:
        await handle_trigger_message(message)




async def main():
    """Главная функция запуска бота"""
    try:
        # Пропускаем накопившиеся апдейты и запускаем поллинг
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
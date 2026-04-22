import asyncio
import httpx
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.request import HTTPXRequest
import os

# --- КОНФИГУРАЦИЯ ---
BOT_TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not BOT_TOKEN:
    raise ValueError("Переменная окружения TELEGRAM_TOKEN не установлена!")

# Настройка SOCKS5-прокси (Tor)
proxy = httpx.Proxy(url="socks5://127.0.0.1:9050")
request = HTTPXRequest(proxy=proxy)  # ← правильное имя параметра

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет! Я помогу тебе получить оригиналы фото из профилей Telegram.\n\n"
        "Просто отправь мне команду `/photo <имя пользователя>` (например, `/photo username`), "
        "и я пришлю тебе оригинал аватарки."
    )

async def get_user_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Пожалуйста, укажите имя пользователя. Например: `/photo username`")
        return

    username = context.args[0].strip('@')
    chat_id = update.effective_chat.id

    try:
        user_profile_photos = await context.bot.get_user_profile_photos(username)
        if user_profile_photos.total_count == 0:
            await update.message.reply_text(f"❌ У пользователя @{username} нет фотографий профиля.")
            return

        largest_photo = user_profile_photos.photos[0][-1]
        file_info = await context.bot.get_file(largest_photo.file_id)
        file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_info.file_path}"

        await context.bot.send_photo(
            chat_id=chat_id,
            photo=file_url,
            caption=f"📸 Вот оригинальное фото профиля пользователя @{username}. Скопируй ссылку, чтобы скачать."
        )

    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка: {e}\nУбедитесь, что пользователь существует, не скрыл фото и бот имеет к ним доступ.")

def main():
    application = Application.builder().token(BOT_TOKEN).request(request).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("photo", get_user_photo))
    print("Бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
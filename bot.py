import os
import yt_dlp
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

TOKEN = os.getenv("TOKEN")  # токен берём из переменной окружения
bot = Bot(token=TOKEN)
dp = Dispatcher(bot)


# --- Функция скачивания видео/аудио ---
def download_youtube(url, quality):
    if quality == "360p":
        ydl_opts = {
            'format': 'bestvideo[height<=360]+bestaudio/best[height<=360]',
            'outtmpl': 'video.%(ext)s'
        }
    elif quality == "480p":
        ydl_opts = {
            'format': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
            'outtmpl': 'video.%(ext)s'
        }
    elif quality == "mp3":
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': 'audio.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
    else:
        return None

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        file_path = ydl.prepare_filename(info)

        if quality == "mp3":
            file_path = file_path.rsplit(".", 1)[0] + ".mp3"

        return file_path


# --- Обработчик получения ссылки ---
@dp.message_handler(lambda message: "youtube.com" in message.text or "youtu.be" in message.text)
async def process_youtube(message: types.Message):
    url = message.text.strip()

    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton("🎥 360p", callback_data=f"360p|{url}"))
    keyboard.add(types.InlineKeyboardButton("🎥 480p", callback_data=f"480p|{url}"))
    keyboard.add(types.InlineKeyboardButton("🎵 MP3", callback_data=f"mp3|{url}"))

    await message.reply("Выбери формат:", reply_markup=keyboard)


# --- Обработчик нажатия кнопок ---
@dp.callback_query_handler(lambda c: "|" in c.data)
async def process_callback(callback: types.CallbackQuery):
    quality, url = callback.data.split("|")

    await callback.message.answer(f"Скачиваю {quality}...")

    try:
        file_path = download_youtube(url, quality)

        if not file_path or not os.path.exists(file_path):
            await callback.message.answer("Ошибка при скачивании 😢")
            return

        if quality == "mp3":
            await bot.send_audio(callback.message.chat.id, open(file_path, "rb"))
        else:
            await bot.send_video(callback.message.chat.id, open(file_path, "rb"))

        os.remove(file_path)  # удаляем после отправки

    except Exception as e:
        await callback.message.answer(f"Ошибка: {e}")


# --- Запуск бота ---
if __name__ == "__main__":
    executor.start_polling(dp)
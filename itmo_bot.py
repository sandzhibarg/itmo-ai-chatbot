import os
import sys
import asyncio
import logging

from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

project_name = 'itmo-ai-chatbot'
work_parent_dir = os.path.dirname(__file__).split(project_name)[0]
project_dir = os.path.join(work_parent_dir, project_name)
if project_dir not in sys.path:
    sys.path.append(project_dir)

from src.itmo_parser import download_with_selenium_headless
from src.pdf_process import process_pdf_file

load_dotenv()

# логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# инициализация бота и диспетчера
BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("Не установлен TG_BOT_TOKEN в переменных окружения")

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    welcome_text = """
🤖 <b>Добро пожаловать в ITMO AI Chatbot!</b>

Я помогу вам работать с данными ИТМО. Доступные команды:

📋 <b>/start</b> - показать это сообщение
🔄 <b>/update</b> - обновить данные
⚖️ <b>/compare</b> - сравнить данные

Выберите нужную команду для начала работы.
    """
    await message.answer(welcome_text)

# обработчик команды /update
@dp.message(Command("update"))
async def cmd_update(message: Message):
    """Обработчик команды /update"""
    await message.answer("🔄 <b>Обновление данных...</b>\n\nНачинаю загрузку учебного плана...")
    
    try:
        # парсим сайт и получаем pdf с учебным планом
        filepath = download_with_selenium_headless()
        
        if filepath:
            await message.answer("📄 <b>PDF файл загружен!</b>\n\nОбрабатываю данные...")
            
            # обрабатываем этот файл и сохраняем в csv
            # Передаем путь к файлу в функцию обработки
            process_pdf_file(filepath)

            await message.answer("✅ <b>Данные успешно обновлены!</b>\n\nУчебный план обработан и сохранен в CSV файл.")
        else:
            await message.answer("❌ <b>Ошибка загрузки!</b>\n\nНе удалось загрузить PDF файл с сайта ИТМО.")
            
    except Exception as e:
        logger.error(f"Ошибка при обновлении данных: {e}")
        await message.answer(f"❌ <b>Произошла ошибка:</b>\n\n{str(e)}")

# обработчик команды /compare
@dp.message(Command("compare"))
async def cmd_compare(message: Message):
    """Обработчик команды /compare"""
    await message.answer("⚖️ <b>Сравнение данных...</b>\n\nЭта функция будет реализована позже.")
    
    # Здесь будет логика сравнения данных
    
    # await message.answer("📊 <b>Результаты сравнения:</b>\n\n...")

# обработчик неизвестных команд
@dp.message()
async def echo_handler(message: Message):
    """Обработчик всех остальных сообщений"""
    await message.answer(
        "❓ <b>Неизвестная команда</b>\n\n"
        "Используйте /start для просмотра доступных команд."
    )

# обработчик ошибок
@dp.errors()
async def errors_handler(update: types.Update, exception: Exception):
    """Обработчик ошибок"""
    logger.error(f"Ошибка при обработке {update}: {exception}")
    try:
        if update.message:
            await update.message.answer(
                "❌ <b>Произошла ошибка при обработке запроса</b>\n"
                "Попробуйте еще раз или обратитесь к администратору."
            )
    except Exception as e:
        logger.error(f"Не удалось отправить сообщение об ошибке: {e}")

async def main():
    """Главная функция запуска бота"""
    logger.info("Запуск ITMO AI Chatbot...")
    
    try:
        # Запуск бота
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main()) 

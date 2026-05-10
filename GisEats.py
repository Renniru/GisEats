import asyncio
import logging
import httpx
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.client.session.aiohttp import AiohttpSession

# --- НАСТРОЙКИ ---
BOT_TOKEN = "8489288477:AAEiFvXizz6JKukO64CRQSqgrdnCFWeO_LE"
GIS_API_KEY = "1b8bfcab-7907-4b9c-a029-ee413286bcb2"

logging.basicConfig(level=logging.INFO)

# --- ПРОКСИ ДЛЯ PYTHONANYWHERE ---
# Это позволяет бесплатному аккаунту подключаться к серверам Telegram
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def get_places(query):
    url = "https://catalog.api.2gis.com/3.0/items"
    params = {
        "q": query,
        "key": GIS_API_KEY,
        "fields": "items.reviews,items.address",
        "page_size": 5 
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.get(url, params=params)
            if response.status_code != 200:
                return []
            
            data = response.json()
            items = data.get("result", {}).get("items", [])
            
            # Сортировка по рейтингу (от большего к меньшему)
            return sorted(
                items, 
                key=lambda x: x.get("reviews", {}).get("general_rating", 0), 
                reverse=True
            )
        except Exception as e:
            print(f"Ошибка API: {e}")
            return []

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🚀 Бот запущен на сервере!\n\n"
        "Просто напиши, что ты хочешь найти.\n"
        "Пример: пицца Тюмень или кофе Москва."
    )

@dp.message()
async def search_handler(message: types.Message):
    user_query = message.text.strip()
    
    if len(user_query) < 2:
        return

    status_msg = await message.answer(f"🔎 Ищу *{user_query}*...")

    places = await get_places(user_query)

    if not places:
        await status_msg.edit_text("😔 Ничего не нашлось. Попробуй уточнить запрос.")
        return

    await status_msg.delete()

    response_text = f"📍 Результаты по запросу '{user_query}':\n\n"
    
    for p in places:
        name = p.get("name", "Без названия")
        rating = p.get("reviews", {}).get("general_rating", "0.0")
        address = p.get("address_name", "Адрес не указан")
        link = f"https://2gis.ru/firm/{p.get('id')}"
        
        response_text += f"⭐ {rating} | {name}\n🏠 {address}\n🔗 [Открыть в 2GIS]({link})\n\n"

    await message.answer(response_text, parse_mode="Markdown", disable_web_page_preview=True)

async def main():
    print("Бот запущен через прокси!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
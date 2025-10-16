import requests
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
from supabase import create_client, Client

# === Загружаем токены и.env ===
load_dotenv()
TG_TOKEN = os.getenv("TG_TOKEN")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# === Функция поиска продукта ===
def get_nutrition(product_name):
    url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={product_name}&search_simple=1&json=1&page_size=1"
    response = requests.get(url)
    data = response.json()

    if data["count"] == 0:
        return None

    product = data["products"][0]
    nutriments = product.get("nutriments", {})
    calories = nutriments.get("energy-kcal_100g")
    protein = nutriments.get("proteins_100g")
    fat = nutriments.get("fat_100g")
    carbs = nutriments.get("carbohydrates_100g")

    return {
        "name": product_name,
        "calories": calories,
        "protein": protein,
        "fat": fat,
        "carbs": carbs
    }

# === Сохранение в Supabase ===
def save_to_supabase(data):
    try:
        response = supabase.table("products").insert(data).execute()
        print("✅ Успешно сохранено в Supabase:", response)
    except Exception as e:
        print("❌ Ошибка при сохранении в Supabase:", e)

# === Обработка сообщений ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    product_name = update.message.text.strip()
    nutrition = get_nutrition(product_name)

    if nutrition:
        msg = (
            f"🍎 *{product_name.title()}*\n\n"
            f"🔥 Калории: *{nutrition['calories'] or '—'}* ккал\n"
            f"💪 Белки: *{nutrition['protein'] or '—'}* г\n"
            f"🥑 Жиры: *{nutrition['fat'] or '—'}* г\n"
            f"🍞 Углеводы: *{nutrition['carbs'] or '—'}* г"
        )

        # Сохраняем данные в Supabase
        save_to_supabase(nutrition)
    else:
        msg = f"😕 Продукт *{product_name}* не найден в базе."

    await update.message.reply_text(msg, parse_mode="Markdown")

# === Команда /start ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Напиши название продукта, и я покажу КБЖУ 🍎")

# === Запуск бота ===
if __name__ == "__main__":
    app = ApplicationBuilder().token(TG_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("🚀 Бот запущен...")
    app.run_polling()

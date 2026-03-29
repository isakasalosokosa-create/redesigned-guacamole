import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from dotenv import load_dotenv

# Загружаем токен из .env
load_dotenv()
TOKEN = os.getenv("8631725881:AAFW8uvcgs5gWxsnHNv-z_ybj3EN_GeKw1U")

# Состояния пользователей
STATE = {}

# Приветствие и стартовое меню
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    greeting = (
        f"👋 Привет, {user_name}!\n"
        "🔥 Ты запустил имбового бота!\n"
        "Здесь можно выбрать платформу, услугу и количество для супер заказа!\n"
        "👇 Начнём!"
    )
    await update.message.reply_text(greeting)

    # Кнопки платформ
    keyboard = [
        [InlineKeyboardButton("🌐 TikTok", callback_data="platform_tt"),
         InlineKeyboardButton("🌐 Instagram", callback_data="platform_ig")],
        [InlineKeyboardButton("🌐 YouTube", callback_data="platform_yt")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    STATE[update.effective_chat.id] = {}
    await update.message.reply_text("Выберите платформу:", reply_markup=reply_markup)

# Обработка кнопок
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat.id
    data = query.data

    # Выбор платформы
    if data.startswith("platform_"):
        STATE[chat_id]["platform"] = data.replace("platform_", "")
        keyboard = [
            [InlineKeyboardButton("🚀 Просмотры", callback_data="service_views"),
             InlineKeyboardButton("❤️ Лайки", callback_data="service_likes")],
            [InlineKeyboardButton("💬 Комментарии", callback_data="service_comments")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.edit_text("Выберите услугу:", reply_markup=reply_markup)
        return

    # Выбор услуги
    if data.startswith("service_"):
        STATE[chat_id]["service"] = data.replace("service_", "")
        keyboard = [
            [InlineKeyboardButton("100", callback_data="amount_100"),
             InlineKeyboardButton("500", callback_data="amount_500"),
             InlineKeyboardButton("Своё", callback_data="amount_custom")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.edit_text("Выберите количество:", reply_markup=reply_markup)
        return

    # Выбор количества
    if data.startswith("amount_"):
        amount = data.replace("amount_", "")
        if amount == "custom":
            await query.message.edit_text("✍️ Напиши своё количество цифрами:")
            STATE[chat_id]["awaiting_custom"] = True
            return
        STATE[chat_id]["amount"] = amount
        await send_summary(query.message, chat_id)

# Получение пользовательского количества
async def custom_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if STATE.get(chat_id, {}).get("awaiting_custom"):
        STATE[chat_id]["amount"] = update.message.text
        STATE[chat_id]["awaiting_custom"] = False
        await send_summary(update.message, chat_id)

# Итоговое сообщение
async def send_summary(message, chat_id):
    data = STATE.get(chat_id, {})
    text = (
        f"💥 Имбово выбран заказ! 💥\n"
        f"🌐 Платформа: {data.get('platform', 'не выбрано')}\n"
        f"🚀 Услуга: {data.get('service', 'не выбрано')}\n"
        f"👥 Количество: {data.get('amount', 'не выбрано')}\n\n"
        "📋 Скопируй текст и отправь администратору:\n"
        f"Я выбираю {data.get('platform')} {data.get('service')} {data.get('amount')}!"
    )
    await message.reply_text(text)

# Запуск бота
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, custom_amount))
    print("✅ Бот запущен...")
    app.run_polling()
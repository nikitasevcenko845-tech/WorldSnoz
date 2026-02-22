from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters
)
from datetime import datetime, timedelta
import asyncio

# ===== НАСТРОЙКИ =====
TOKEN = "8036490397:AAGaRKeFTpX3xab98hR7wwoAo6lnWaPqoKk"  # токен BotFather
ADMIN_ID = 5437842780  # твой Telegram ID

# ===== Данные в памяти =====
subscriptions = {}       # user_id: дата окончания подписки
registration_time = {}   # user_id: дата регистрации

# ===== Меню =====
def main_menu():
    keyboard = [
        [InlineKeyboardButton("❄️ Znoz", callback_data="znoz")],
        [InlineKeyboardButton("👤 Профиль", callback_data="profile")],
        [InlineKeyboardButton("💬 Поддержка", url="https://t.me/yswkm")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ===== /start =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in registration_time:
        registration_time[user_id] = datetime.now()
    await update.message.reply_text(
        "❄️ Добро пожаловать в WorldZnoz", 
        reply_markup=main_menu()
    )

# ===== Профиль =====
async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    sub = subscriptions.get(user_id)
    status = f"Активна до {sub}" if sub and sub > datetime.now() else "Не активна ❌"
    reg = datetime.now() - registration_time.get(user_id, datetime.now())
    keyboard = InlineKeyboardMarkup([[InlineKeyboardButton("Купить подписку", callback_data="buy")]])
    await update.callback_query.message.reply_text(
        f"👤 Профиль\nПодписка: {status}\nВ боте: {reg.days} дней",
        reply_markup=keyboard
    )

# ===== Меню покупки =====
async def buy_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("1 день — 100⭐", callback_data="sub_1")],
        [InlineKeyboardButton("7 дней — 250⭐", callback_data="sub_7")],
        [InlineKeyboardButton("30 дней — 500⭐", callback_data="sub_30")],
        [InlineKeyboardButton("Навсегда — 1000⭐", callback_data="sub_inf")]
    ]
    await update.callback_query.message.reply_text(
        "Выберите тариф:\n\nПосле нажатия любой кнопки напишите @yswkm по поводу оплаты, после чего он выдаст вам подписку ⭐",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ===== Обработка покупки =====
async def handle_purchase(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # при нажатии любой кнопки тарифа выводим текст о том, что нужно писать @yswkm
    await update.callback_query.message.reply_text(
        "📌 Напишите @yswkm по поводу оплаты, после чего он выдаст вам подписку ⭐"
    )

# ===== Znoz =====
async def znoz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    sub = subscriptions.get(user_id)
    if not sub or sub < datetime.now():
        await update.callback_query.message.reply_text("❌ У вас нет активной подписки.")
        return
    await update.callback_query.message.reply_text("Введите username для Znoz:")
    context.user_data["waiting_username"] = True

async def handle_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_username"):
        username = update.message.text
        await update.message.reply_text(f"Ожидайте Znoz для {username}...")
        await asyncio.sleep(30)
        await update.message.reply_text(f"Аккаунт {username} успешно Znezen ✅")
        context.user_data["waiting_username"] = False

# ===== Обработка кнопок =====
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "profile": await profile(update, context)
    elif query.data == "buy": await buy_menu(update, context)
    elif query.data.startswith("sub_"): await handle_purchase(update, context)
    elif query.data == "znoz": await znoz(update, context)

# ===== Команда админа для выдачи подписки =====
async def addsub(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("❌ У вас нет прав для этой команды.")
        return
    try:
        args = context.args
        target_id = int(args[0])
        days = int(args[1])
        subscriptions[target_id] = datetime.now() + timedelta(days=days)
        await update.message.reply_text(f"✅ Подписка выдана пользователю {target_id} на {days} дней.")
    except:
        await update.message.reply_text("❌ Использование: /addsub <user_id> <дни>")

# ===== Запуск бота через polling =====
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addsub", addsub))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_username))
    print("Бот запущен через polling!")
    app.run_polling()
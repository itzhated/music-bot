from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = "8939555381:AAEEZGwoF8jNe-kXL4zjvE8LlynAeBDDQXk"

user_playlists = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(":mag: جستجوی آهنگ", callback_data="search")],
        [InlineKeyboardButton(":musical_note: پلی‌لیست‌های من", web_app=WebAppInfo(url="https://آدرس-وب-اپت.github.io"))],
    ]
    await update.message.reply_text(
        ":notes: به ربات موزیک خوش اومدی!\nچه کاری می‌خوای انجام بدی؟",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "search":
        await query.message.reply_text(":mag: اسم آهنگ یا بخشی از متن رو بفرست:")
        context.user_data["waiting_for_search"] = True

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_for_search"):
        song_name = update.message.text
        
        # اینجا باید جستجو انجام بشه
        await update.message.reply_text(
            f":mag_right: در حال جستجوی: {song_name}\n\n"
            "متأسفانه ارتباط مستقیم با @whatsmusic.bot ممکن نیست.\n"
            "لطفاً خودت داخل @whatsmusic.bot سرچ کن و آهنگ رو بفرست به من تا ذخیره کنم."
        )
        
        context.user_data["waiting_for_search"] = False

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 ربات داره اجرا میشه...")
    app.run_polling()

if __name__ == "__main__":
    main()

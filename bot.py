#!/usr/bin/env python3
import os
import asyncio
from flask import Flask, request, jsonify, render_template
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

from config import BOT_TOKEN, FLASK_PORT
from database import Database

db = Database()
app = Flask(__name__, template_folder='static')

# ==================== BOT HANDLERS ====================

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.add_user(user.id, user.first_name, user.username)
    await update.message.reply_text(f":musical_note: سلام {user.first_name}!\n\nآهنگ مورد نظرت رو بفرست!")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.add_user(user.id, user.first_name, user.username)
    
    audio = update.message.audio or update.message.voice
    file_name = audio.file_name if hasattr(audio, 'file_name') else "آهنگ"
    
    db.save_temp_audio(user.id, file_name)
    
    keyboard = [
        [InlineKeyboardButton(":memo: ساخت پلی‌لیست", callback_data="create_playlist"),
         InlineKeyboardButton(":heart: افزودن به علاقه‌مندی‌ها", callback_data="add_favorites")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f":musical_note: آهنگ: {file_name}\n\nخب، الان با این شاهکار چیکار کنیم؟",
        reply_markup=reply_markup
    )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    
    if query.data == "add_favorites":
        temp_audio = db.get_temp_audio(user_id)
        if temp_audio:
            db.add_to_playlist(user_id, "علاقه‌مندی‌ها :heart:", temp_audio)
            await query.message.reply_text(":heart: آهنگ به علاقه‌مندی‌ها اضافه شد!")
        else:
            await query.message.reply_text(":x: اول یه آهنگ بفرست")
    
    elif query.data == "open_app":
        keyboard = [[InlineKeyboardButton(":musical_note: باز کردن پلی‌لیست", 
            web_app=WebAppInfo(url="https://itzhated.pythonanywhere.com/"))]]
        await query.message.reply_text("پلی‌لیست‌های تو:", reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    
    temp = db.get_temp_audio(user_id)
    if temp:
        db.create_playlist(user_id, text)
        db.add_to_playlist(user_id, text, temp)
        await update.message.reply_text(f":white_check_mark: پلی‌لیست '{text}' ساخته شد!")
    else:
        await update.message.reply_text("آهنگ مورد نظرت رو بفرست! :musical_note:")

# ==================== FLASK ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/playlists/<int:user_id>')
def get_playlists(user_id):
    return jsonify(db.get_playlists(user_id))

@app.route('/api/playlist/<int:playlist_id>/songs')
def get_playlist_songs(playlist_id):
    return jsonify(db.get_playlist_songs(playlist_id))

@app.route('/api/playlist/create', methods=['POST'])
def create_playlist():
    data = request.json
    playlist_id = db.create_playlist(data['user_id'], data['name'])
    return jsonify({'success': True, 'playlist_id': playlist_id})

# ==================== MAIN ====================

def main():
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.AUDIO | filters.VOICE, handle_audio))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    from threading import Thread
    def run_flask():
        app.run(host='0.0.0.0', port=FLASK_PORT, debug=False)
    
    flask_threa
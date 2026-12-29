#!/usr/bin/env python3
"""
Sipariş Takip Telegram Botu
Resimleri günlere ayırır (tercihen günde max 2, esnek), her saat başı hatırlatma atar.
"""

import json
import os
from datetime import datetime, date, timedelta
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ===================== AYARLAR =====================
import os
TOKEN = os.getenv("TOKEN")
if not TOKEN:
    print("TOKEN bulunamadı! Environment variable olarak ayarla.")
    exit(1) # @BotFather'dan aldığın token
DATA_FILE = Path("siparisler.json")
MAX_PER_DAY_SOFT = 2          # Tercih edilen max
MAX_PER_DAY_HARD = 5          # Bunun üstüne çıkmasın (çok aşırı olmasın)
# ===================================================

def load_orders():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_orders(orders):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

def get_chat_id(context: ContextTypes.DEFAULT_TYPE):
    """Hatırlatma göndermek için chat_id'yi sakla"""
    if context.bot_data.get("chat_id"):
        return context.bot_data["chat_id"]
    return None

def set_chat_id(chat_id, context: ContextTypes.DEFAULT_TYPE):
    context.bot_data["chat_id"] = chat_id

def count_orders_on_date(orders, target_date: str):
    return sum(1 for o in orders if o["date"] == target_date)

def assign_date(orders):
    """En uygun tarihi bul. Önce <2 olan günleri tercih et."""
    today = date.today()
    for delta in range(0, 60):  # 60 güne kadar bak
        d = (today + timedelta(days=delta)).isoformat()
        count = count_orders_on_date(orders, d)
        if count < MAX_PER_DAY_SOFT:
            return d
    # Hepsinde 2 veya daha fazla varsa, en az olanı bul
    min_count = float("inf")
    best_date = None
    for delta in range(0, 60):
        d = (today + timedelta(days=delta)).isoformat()
        count = count_orders_on_date(orders, d)
        if count < min_count and count < MAX_PER_DAY_HARD:
            min_count = count
            best_date = d
    if best_date:
        return best_date
    # Hepsini doldurduysa yine de ekle (son güne)
    return (today + timedelta(days=59)).isoformat()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    set_chat_id(update.effective_chat.id, context)
    await update.message.reply_text(
        "Sipariş takip botuna hoş geldin!\n\n"
        "Resim atınca otomatik olarak uygun güne yazıyorum.\n"
        "Her saat başı bugünün siparişlerini hatırlatıyorum.\n\n"
        "Komutlar:\n"
        "/bugun - Bugünün siparişlerini göster\n"
        "/liste - Önümüzdeki günlerin özetini göster\n"
        "/temizle - Tüm siparişleri sil (dikkat!)"
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    set_chat_id(update.effective_chat.id, context)
    photo = update.message.photo[-1]  # En büyük çözünürlük
    file_id = photo.file_id
    caption = update.message.caption or "Sipariş"

    orders = load_orders()
    assigned_date = assign_date(orders)

    order = {
        "date": assigned_date,
        "file_id": file_id,
        "caption": caption,
        "added": datetime.now().isoformat()
    }
    orders.append(order)
    save_orders(orders)

    count_today = count_orders_on_date(orders, assigned_date)
    await update.message.reply_text(
        f"Aldım!\n"
        f"Tarih: {assigned_date}\n"
        f"Bu günde toplam: {count_today} sipariş"
    )

async def bugun(update: Update, context: ContextTypes.DEFAULT_TYPE):
    set_chat_id(update.effective_chat.id, context)
    today = date.today().isoformat()
    orders = load_orders()
    todays = [o for o in orders if o["date"] == today]

    if not todays:
        await update.message.reply_text("Bugün alman gereken sipariş yok. Rahat takıl :)")
        return

    await update.message.reply_text(f"Bugün alman gereken {len(todays)} sipariş var:")
    for o in todays:
        await context.bot.send_photo(
            chat_id=update.effective_chat.id,
            photo=o["file_id"],
            caption=f"{o['caption']}\nTarih: {o['date']}"
        )

async def liste(update: Update, context: ContextTypes.DEFAULT_TYPE):
    set_chat_id(update.effective_chat.id, context)
    orders = load_orders()
    if not orders:
        await update.message.reply_text("Hiç sipariş yok.")
        return

    from collections import Counter
    counts = Counter(o["date"] for o in orders)
    lines = ["Önümüzdeki günler:\n"]
    for d in sorted(counts.keys()):
        lines.append(f"{d}: {counts[d]} sipariş")
    await update.message.reply_text("\n".join(lines))

async def temizle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    save_orders([])
    await update.message.reply_text("Tüm siparişler silindi.")

async def hourly_reminder(context: ContextTypes.DEFAULT_TYPE):
    chat_id = get_chat_id(context)
    if not chat_id:
        return

    today = date.today().isoformat()
    orders = load_orders()
    todays = [o for o in orders if o["date"] == today]

    if not todays:
        return

    await context.bot.send_message(
        chat_id=chat_id,
        text=f"⏰ Saatlik hatırlatma!\nBugün alman gereken {len(todays)} sipariş var:"
    )
    for o in todays:
        try:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=o["file_id"],
                caption=f"Bugün bunu alman lazım!\n{o['caption']}"
            )
        except Exception as e:
            print(f"Foto gönderilemedi: {e}")

def main():
    if import os
TOKEN = os.getenv("TOKEN")
if not TOKEN:
    print("TOKEN bulunamadı! Environment variable olarak ayarla.")
    exit(1)
    print("Lütfen TOKEN'ı değiştir!")
    return

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bugun", bugun))
    app.add_handler(CommandHandler("liste", liste))
    app.add_handler(CommandHandler("temizle", temizle))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    # Her saat başı hatırlatma
    job_queue = app.job_queue
    job_queue.run_repeating(hourly_reminder, interval=3600, first=10)

    print("Bot çalışıyor...")
    app.run_polling()

if __name__ == "__main__":
    main()

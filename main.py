import sqlite3
import logging
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ====== TOKEN ======
TOKEN = os.getenv("TOKEN")

if not TOKEN:
    print("❌ LỖI: Thiếu TOKEN trong Environment Variables")
    exit()

print("✅ TOKEN OK")

# ====== LOG ======
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ====== DATABASE ======
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    balance INTEGER DEFAULT 0
)
""")
conn.commit()

# ====== MENU ======
menu_keyboard = [
    ["💰 Nạp tiền", "🆕 Tạo acc"],
    ["👤 Tài khoản"]
]

reply_markup = ReplyKeyboardMarkup(menu_keyboard, resize_keyboard=True)

# ====== START ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 Bot đang hoạt động!", reply_markup=reply_markup)

# ====== TẠO ACC ======
async def create_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user

    cursor.execute("SELECT * FROM users WHERE user_id=?", (user.id,))
    if cursor.fetchone():
        await update.message.reply_text("❌ Bạn đã có tài khoản rồi!")
        return

    cursor.execute(
        "INSERT INTO users (user_id, username, balance) VALUES (?, ?, ?)",
        (user.id, user.username, 0)
    )
    conn.commit()

    await update.message.reply_text("✅ Tạo tài khoản thành công!")

# ====== XEM TÀI KHOẢN ======
async def get_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user

    cursor.execute("SELECT * FROM users WHERE user_id=?", (user.id,))
    data = cursor.fetchone()

    if not data:
        await update.message.reply_text("❌ Bạn chưa có tài khoản!")
        return

    await update.message.reply_text(
        f"👤 Username: {data[1]}\n💰 Số dư: {data[2]}đ"
    )

# ====== NẠP TIỀN ======
async def deposit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user

    cursor.execute("SELECT * FROM users WHERE user_id=?", (user.id,))
    data = cursor.fetchone()

    if not data:
        await update.message.reply_text("❌ Bạn chưa có tài khoản!")
        return

    new_balance = data[2] + 10000

    cursor.execute(
        "UPDATE users SET balance=? WHERE user_id=?",
        (new_balance, user.id)
    )
    conn.commit()

    await update.message.reply_text(
        f"💰 Nạp +10.000đ\n👉 Số dư: {new_balance}đ"
    )

# ====== HANDLE ======
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "🆕 Tạo acc":
        await create_account(update, context)

    elif text == "👤 Tài khoản":
        await get_account(update, context)

    elif text == "💰 Nạp tiền":
        await deposit(update, context)

    else:
        await update.message.reply_text("❌ Chọn đúng chức năng!")

# ====== MAIN ======
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot đang chạy...")
    app.run_polling()

if __name__ == "__main__":
    main()

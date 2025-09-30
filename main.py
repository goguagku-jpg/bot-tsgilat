import logging
from telegram import Update, ForceReply
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ConversationHandler, ContextTypes, Defaults
from config import TELEGRAM_BOT_TOKEN, ADMIN_CHAT_ID
import db
import asyncio

logging.basicConfig(level=logging.INFO)

FIELDS = [
    "first_name", "last_name", "dob", "nationality", "passport_no", "passport_expiry", "phone", "destination_country"
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome! Use /new to register for a VFS appointment."
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 1:
        await update.message.reply_text("Usage: /status <id>")
        return
    user = db.get_user(context.args[0])
    if user:
        await update.message.reply_text(f"Status: {user[11]}\nMessage: {user[12]}")
    else:
        await update.message.reply_text("User not found.")

async def list_pending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_CHAT_ID:
        await update.message.reply_text("Unauthorized.")
        return
    users = db.list_pending()
    if not users:
        await update.message.reply_text("No pending users.")
        return
    msg = "Pending users:\n" + "\n".join([f"ID: {u[0]}, Name: {u[2]} {u[3]}" for u in users])
    await update.message.reply_text(msg)

async def new_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_user'] = {'telegram_id': str(update.effective_user.id)}
    context.user_data['field_idx'] = 0
    await update.message.reply_text(f"Enter {FIELDS[0]}:")
    return 0

async def new_collect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    idx = context.user_data['field_idx']
    field = FIELDS[idx]
    context.user_data['new_user'][field] = update.message.text
    idx += 1
    if idx < len(FIELDS):
        context.user_data['field_idx'] = idx
        await update.message.reply_text(f"Enter {FIELDS[idx]}:")
        return 0
    user_id = db.insert_user(context.user_data['new_user'])
    await update.message.reply_text(f"Submitted! Your registration ID is {user_id}.")
    # Notify admin
    from utils import notify_admin
    asyncio.create_task(notify_admin(f"New user submitted: ID {user_id}", TELEGRAM_BOT_TOKEN))
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END

def main():
    app = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .concurrent_updates(True)
        .job_queue(None)  # Disable job queue to avoid timezone issues
        .build()
    )
    conv = ConversationHandler(
        entry_points=[CommandHandler("new", new_start)],
        states={0: [MessageHandler(filters.TEXT & ~filters.COMMAND, new_collect)]},
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("list_pending", list_pending))
    app.add_handler(conv)
    app.run_polling()

if __name__ == "__main__":
    main()

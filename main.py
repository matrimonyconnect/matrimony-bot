import os
from flask import Flask
import threading
flask_app = Flask(__name__)
@flask_app.route('/')
def home():
    return "Bot is running!"
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler, CallbackQueryHandler

# States for registration
NAME, AGE, GENDER, COUNTRY, CITY, RELIGION, STATUS, LOOKING_FOR, ABOUT, GUARDIAN = range(10)

TOKEN = os.getenv("BOT_TOKEN")

# Simple database - in memory for now, we will upgrade to real database later
users_db = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to MatrimonyConnect 💍\n\nSerious Marriage Only. Nigeria + International.\n\nLet's create your profile.\n\nWhat is your full name?"
    )
    return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['name'] = update.message.text
    await update.message.reply_text("How old are you? (Example: 25)")
    return AGE

async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['age'] = update.message.text
    keyboard = [[InlineKeyboardButton("Male", callback_data="Male"), InlineKeyboardButton("Female", callback_data="Female")]]
    await update.message.reply_text("Select your gender:", reply_markup=InlineKeyboardMarkup(keyboard))
    return GENDER

async def get_gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data['gender'] = query.data
    await query.message.reply_text("Which country are you in? (Example: Nigeria, UK, USA, UAE)")
    return COUNTRY

async def get_country(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['country'] = update.message.text
    await update.message.reply_text("Which city? (Example: Lagos, Kano, London)")
    return CITY

async def get_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['city'] = update.message.text
    keyboard = [[InlineKeyboardButton("Muslim", callback_data="Muslim"), InlineKeyboardButton("Christian", callback_data="Christian"), InlineKeyboardButton("Other", callback_data="Other")]]
    await update.message.reply_text("Your religion:", reply_markup=InlineKeyboardMarkup(keyboard))
    return RELIGION

async def get_religion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data['religion'] = query.data
    await query.message.reply_text("Marital Status? (Single / Divorced / Widowed)")
    return STATUS

async def get_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['status'] = update.message.text
    await update.message.reply_text("What are you looking for? Example: Female, 22-28, Lagos, Muslim")
    return LOOKING_FOR

async def get_looking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['looking_for'] = update.message.text
    await update.message.reply_text("Write about yourself in 2-3 lines. Job, Education, What you want in marriage:")
    return ABOUT

async def get_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['about'] = update.message.text
    # If Muslim Female, ask for guardian
    if context.user_data.get('religion') == 'Muslim' and context.user_data.get('gender') == 'Female':
        await update.message.reply_text("For safety, please provide your Guardian / Wali name and phone number:")
        return GUARDIAN
    else:
        return await finish_registration(update, context)

async def get_guardian(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['guardian'] = update.message.text
    return await finish_registration(update, context)

async def finish_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    users_db[user_id] = context.user_data
    profile = f"✅ Profile Created!\n\nName: {context.user_data['name']}\nAge: {context.user_data['age']}\nGender: {context.user_data['gender']}\nCountry: {context.user_data['country']}\nCity: {context.user_data['city']}\nReligion: {context.user_data['religion']}\nStatus: {context.user_data['status']}\nLooking for: {context.user_data['looking_for']}\nAbout: {context.user_data['about']}\n\nYour profile is under review. We will approve in 24 hours.\n\nCommands:\n/browse - See matches\n/profile - View your profile\n/premium - Upgrade"
    if update.message:
        await update.message.reply_text(profile)
    else:
        await update.callback_query.message.reply_text(profile)
    return ConversationHandler.END

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in users_db:
        await update.message.reply_text("You have no profile yet. Type /start to create one.")
        return
    data = users_db[user_id]
    await update.message.reply_text(f"Your Profile:\n{data}")

async def browse(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Simple matching: show other users
    user_id = update.effective_user.id
    others = [u for uid, u in users_db.items() if uid != user_id]
    if not others:
        await update.message.reply_text("No matches yet. More people are joining daily. Share the bot with friends: t.me/MatrimonyConnectBot")
        return
    for person in others[:3]:
        text = f"💍 Profile\nName: {person['name']}\nAge: {person['age']}\nCountry: {person['country']}, {person['city']}\nReligion: {person['religion']}\nAbout: {person['about']}"
        keyboard = [[InlineKeyboardButton("✅ Interested", callback_data=f"like_{person['name']}"), InlineKeyboardButton("❌ Pass", callback_data="pass")]]
        await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def premium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💎 PREMIUM - MatrimonyConnect\n\nNigeria: 5,000 Naira / month\nInternational: $10 / month\n\nBenefits:\n- Unlimited browsing\n- See who liked you\n- Priority matching\n\nNigeria: Pay to 8035001380 (Opay) and send receipt here.\nInternational: PayPal - matrimonyconnect@gmail.com\n\nAfter payment, send /paid"
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Registration cancelled. Type /start to try again.")
    return ConversationHandler.END

def main():
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_age)],
            GENDER: [CallbackQueryHandler(get_gender)],
            COUNTRY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_country)],
            CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city)],
            RELIGION: [CallbackQueryHandler(get_religion)],
            STATUS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_status)],
            LOOKING_FOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_looking)],
            ABOUT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_about)],
            GUARDIAN: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_guardian)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("browse", browse))
    app.add_handler(CommandHandler("premium", premium))
    app.run_polling()

if __name__ == '__main__':
    threading.Thread(target=lambda: flask_app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))).start()
    main()

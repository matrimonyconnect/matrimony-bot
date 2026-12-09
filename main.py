import os
from flask import Flask
import threading
flask_app = Flask(__name__)
@flask_app.route('/')
def home():
    return "Bot is running!"
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler, CallbackQueryHandler
NAME, AGE, GENDER, COUNTRY, CITY, RELIGION, STATUS, LOOKING_FOR, ABOUT, PHONE, EMAIL, PHOTO, GUARDIAN, WALI_PHONE, WITNESS, WITNESS_PHONE = range(16)
TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 5769987418
ADMIN_IDS = [ADMIN_ID]
users_db = {}
likes_db = {}
CONTACT_TEXT = "\n\n📞 Contact Us:\n📱 WhatsApp: 08035001380\n📱 WhatsApp: 09062142560\n📞 Call: +2349041950080\n📧 matrimonyconnectnig@gmail.com"
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome to MatrimonyConnect 💍\n\nSerious Marriage Only. Nigeria + International. African Style Marriage.\n\nWe are for SERIOUS people ready to marry. No dating, no games.\n\nWe collect Wali / Guardian + Witness phone to protect you and make marriage open with family.\n\nLet's create your profile.\n\nWhat is your full name?" + CONTACT_TEXT)
    return NAME
async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['name'] = update.message.text
    await update.message.reply_text("How old are you? (Example: 25)")
    return AGE
async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.text.isdigit():
        await update.message.reply_text("Please send only your age number, e.g. 25")
        return AGE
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
    await update.message.reply_text("Write about yourself in 2-3 lines. Job, Education, What you want in marriage. Are you ready to marry in 3-6 months?")
    return ABOUT
async def get_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['about'] = update.message.text
    await update.message.reply_text("📱 What is your Phone Number? (Example: +2348035001380)\n\n🔒 PRIVATE: Your phone is NEVER shown in browse. Only Admin sees it. We share it ONLY after BOTH parties pay.")
    return PHONE
async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['phone'] = update.message.text
    await update.message.reply_text("📧 What is your Email? (Example: you@gmail.com)\n\n🔒 PRIVATE: Your email is NEVER shown in browse. Only Admin sees it.")
    return EMAIL
async def get_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['email'] = update.message.text
    await update.message.reply_text("📸 Now send your photo. Send a clear face photo - African style, modest, clear face. Not a document.")
    return PHOTO
async def get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo:
        await update.message.reply_text("Please send a photo, not text. Send your face photo.")
        return PHOTO
    photo = update.message.photo[-1]
    context.user_data['photo'] = photo.file_id
    await update.message.reply_text("👨‍👩‍👧 Who is your Wali / Guardian? Provide Name.\n\nExample: Alhaji Musa - Father\nExample: Pastor John - Guardian\n\nThis is for serious marriage. Marriage must be open with family, not secret.")
    return GUARDIAN
async def get_guardian(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['guardian'] = update.message.text
    await update.message.reply_text("📱 What is your Wali / Guardian Phone Number?\n\nExample: 08035001380\n\n🔒 PRIVATE: Only Admin sees it. We contact your Wali when a serious match is found.")
    return WALI_PHONE
async def get_wali_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['wali_phone'] = update.message.text
    await update.message.reply_text("👤 Who is your Witness? Provide Name.\n\nExample: Ibrahim - Friend / Brother\nExample: Sister Grace - Church Member\n\nWitness must know you are serious for marriage.")
    return WITNESS
async def get_witness(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['witness'] = update.message.text
    await update.message.reply_text("📱 What is your Witness Phone Number?\n\nExample: 09062142560\n\n🔒 PRIVATE: Only Admin sees it.")
    return WITNESS_PHONE
async def get_witness_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['witness_phone'] = update.message.text
    return await finish_registration(update, context)
async def finish_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data['user_id'] = user_id
    context.user_data['username'] = update.effective_user.username
    context.user_data['premium'] = False
    users_db[user_id] = dict(context.user_data)
    d = context.user_data
    profile = f"✅ Profile Created!\n\nName: {d['name']}\nAge: {d['age']}\nGender: {d['gender']}\nCountry: {d['country']}\nCity: {d['city']}\nReligion: {d['religion']}\nStatus: {d['status']}\nLooking for: {d['looking_for']}\nAbout: {d['about']}\nPhone: {d.get('phone')} (Private)\nEmail: {d.get('email')} (Private)\nWali / Guardian: {d.get('guardian')} - {d.get('wali_phone')} (Private)\nWitness: {d.get('witness')} - {d.get('witness_phone')} (Private)\n\nYour profile is under review. We will approve in 24 hours.\n\n💍 SERIOUSNESS: You are joining for serious marriage with family involved. No secret marriage.\n\n⚠️ RULE: We NEVER connect you until BOTH parties have paid Premium.\n✅ GUARANTEE: If no match in 30 days, we extend FREE + Admin finds you a match manually.\n\nCommands:\n/browse - See matches\n/profile - View your profile\n/premium - Upgrade\n/support - Get help if you paid but no match\n/contact - Our contact" + CONTACT_TEXT
    if update.message:
        if 'photo' in d:
            await update.message.reply_photo(photo=d['photo'], caption=profile)
        else:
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
    text = f"Your Profile:\nName: {data.get('name')}\nAge: {data.get('age')}\nGender: {data.get('gender')}\nCountry: {data.get('country')}, {data.get('city')}\nReligion: {data.get('religion')}\nStatus: {data.get('status')}\nPhone: {data.get('phone')}\nEmail: {data.get('email')}\nWali: {data.get('guardian')} - {data.get('wali_phone')}\nWitness: {data.get('witness')} - {data.get('witness_phone')}\nPremium: {'Yes 💎' if data.get('premium') else 'No - /premium to upgrade'}"
    if data.get('photo'):
        await update.message.reply_photo(photo=data['photo'], caption=text)
    else:
        await update.message.reply_text(text)
async def browse(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in users_db:
        await update.message.reply_text("Create your profile first with /start")
        return
    me = users_db[user_id]
    others = [u for uid, u in users_db.items() if uid != user_id]
    if me.get('gender') == 'Male':
        filtered = [u for u in others if u.get('gender') == 'Female']
    elif me.get('gender') == 'Female':
        filtered = [u for u in others if u.get('gender') == 'Male']
    else:
        filtered = others
    if not filtered:
        filtered = others
    if not filtered:
        await update.message.reply_text("No matches yet. More people are joining daily. Share the bot: t.me/MatrimonyNG_bot\n\nIf you paid Premium and have no match, type /support - Admin will manually find you a match." + CONTACT_TEXT)
        return
    limit = 10 if me.get('premium') else 3
    for person in filtered[:limit]:
        text = f"💍 Profile - Serious Marriage\nName: {person.get('name')}\nAge: {person.get('age')}\nCountry: {person.get('country')}, {person.get('city')}\nReligion: {person.get('religion')}\nStatus: {person.get('status')}\nAbout: {person.get('about')}\n\n🔒 Phone, Email, Wali & Witness are hidden until BOTH pay. Marriage with family involved."
        keyboard = [[InlineKeyboardButton("✅ Interested", callback_data=f"like_{person.get('user_id')}"), InlineKeyboardButton("❌ Pass", callback_data="pass")]]
        if person.get('photo'):
            await update.message.reply_photo(photo=person['photo'], caption=text, reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    if not me.get('premium') and len(filtered) > 3:
        await update.message.reply_text("You saw 3 free profiles. Upgrade to Premium to see all: /premium")
async def handle_like(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("You liked this profile ❤️")
    data = query.data
    if data == "pass":
        await query.message.reply_text("Passed. Type /browse for next.")
        return
    if data.startswith("like_"):
        target_id = int(data.split("_")[1])
        liker_id = query.from_user.id
        liker = users_db.get(liker_id, {})
        target = users_db.get(target_id, {})
        likes_db.setdefault(target_id, []).append(liker.get('name', 'Someone'))
        liker_paid = liker.get('premium', False)
        target_paid = target.get('premium', False)
        if liker_paid and target_paid:
            try:
                await context.bot.send_message(chat_id=target_id, text=f"💖 MATCH! Both of you have paid Premium! {liker.get('name')} ({liker.get('age')}, {liker.get('city')}) liked you.\n\n📱 Phone: {liker.get('phone')}\n📧 Email: {liker.get('email')}\n👨‍👩‍👧 Wali: {liker.get('guardian')} - {liker.get('wali_phone')}\n👤 Witness: {liker.get('witness')} - {liker.get('witness_phone')}\n\nYou can now connect for serious marriage discussion with Wali involved. Admin will contact you." + CONTACT_TEXT)
                await query.message.reply_text(f"🎉 MATCH! Both of you have paid! You can now connect with {target.get('name')} for serious marriage discussion.\n\n📱 Their Phone: {target.get('phone')}\n📧 Their Email: {target.get('email')}\n👨‍👩‍👧 Their Wali: {target.get('guardian')} - {target.get('wali_phone')}\n👤 Their Witness: {target.get('witness')} - {target.get('witness_phone')}\n\nPlease contact respectfully with Wali / Guardian involved. Admin will also contact you." + CONTACT_TEXT)
            except:
                pass
        elif not liker_paid:
            await query.message.reply_text(f"✅ Interest sent to {target.get('name')}!\n\n⚠️ RULE: We NEVER connect until BOTH parties pay Premium (₦20,000 / $20).\nYou have NOT paid yet. Pay now with /premium, then ask {target.get('name')} to also pay. When both pay, we share phone, Wali & Witness.")
        else:
            await query.message.reply_text(f"✅ Interest sent to {target.get('name')}!\n\nYou have paid, but {target.get('name')} has NOT paid yet. We will notify them to pay. When BOTH pay, we share phone, Wali & Witness. No connection until both pay.")
            try:
                await context.bot.send_message(chat_id=target_id, text=f"💖 Someone is interested in you! {liker.get('name')} ({liker.get('age')}, {liker.get('city')}) liked you and has PAID Premium.\n\n⚠️ To connect, YOU must also pay Premium (₦20,000 / $20). Type /premium to pay. We NEVER connect until BOTH pay.")
            except:
                pass
async def premium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("💎 PREMIUM - MatrimonyConnect\n\nNigeria: ₦20,000 / month\nInternational: $20 / month\n\n⚠️ RULE: We NEVER connect you until BOTH parties have paid. No contact, no phone number, no private chat until both man and woman pay.\n\n💍 SERIOUSNESS: Marriage with family involved. Wali + Witness required. No secret marriage.\n\n✅ GUARANTEE:\n- If you pay and get NO match in 30 days, we extend you FREE for 30 more days\n- Admin will MANUALLY search and find you a match\n- If STILL no match after 60 days total, you get FULL REFUND\n\nBenefits:\n- Unlimited browsing\n- See who liked you\n- Priority matching\n- Connection ONLY after BOTH pay + Wali involved\n\nNigeria: Pay to 08035001380 (Opay) and send receipt here.\nInternational: PayPal - matrimonyconnectnig@gmail.com\n\nAfter payment, send /paid" + CONTACT_TEXT)
async def paid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Thanks! Send your payment receipt photo here. Admin will verify and activate your Premium in 24h.\n\n✅ Your Guarantee starts now: If no match in 30 days, type /support and Admin will manually find you a match." + CONTACT_TEXT)
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(chat_id=admin_id, text=f"New payment claim from {update.effective_user.username} (ID: {update.effective_user.id}). Check and activate with /approve {update.effective_user.id}")
        except:
            pass
async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = users_db.get(user_id, {})
    if not user:
        await update.message.reply_text("Create your profile first with /start")
        return
    if not user.get('premium'):
        await update.message.reply_text("Support is for Premium users. You have not paid yet.\n\nTo get Admin manual matching, pay Premium first: /premium\n\nIf you already paid, send /paid with your receipt." + CONTACT_TEXT)
        return
    await update.message.reply_text("✅ Support request sent!\n\nAdmin has been notified. Admin will MANUALLY search for a match for you in your city / age / religion and send you profiles within 24 hours.\n\nIf no match in 30 days, we extend you FREE. If still no match after 60 days, you get FULL REFUND." + CONTACT_TEXT)
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(chat_id=admin_id, text=f"🆘 SUPPORT REQUEST - PAID USER NO MATCH\n\nName: {user.get('name')}\nAge: {user.get('age')}\nGender: {user.get('gender')}\nCity: {user.get('city')}, {user.get('country')}\nReligion: {user.get('religion')}\nLooking for: {user.get('looking_for')}\nPhone: {user.get('phone')}\nEmail: {user.get('email')}\nWali: {user.get('guardian')} - {user.get('wali_phone')}\nWitness: {user.get('witness')} - {user.get('witness_phone')}\nID: {user_id}\n\nACTION: Manually find this user a match NOW.")
        except:
            pass
async def refund_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("💰 REFUND POLICY - MatrimonyConnect\n\n- If you paid Premium and got NO match in 30 days, type /support - we extend you FREE + Admin manually finds you a match.\n- If STILL no match after 60 days total, type /support and ask for REFUND - you get FULL ₦20,000 / $20 back.\n- Refund is processed within 7 days to your Opay / Bank / PayPal." + CONTACT_TEXT)
async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📞 CONTACT MATRIMONYCONNECT\n\nFor Premium, Ads, Support, Refund, Complaints:\n\n📱 WhatsApp:\n08035001380\n09062142560\n\n📞 Call:\n+2349041950080\n\n📧 Email:\nmatrimonyconnectnig@gmail.com\n\n💬 Telegram:\n@MatrimonyNG_bot\n\nWe reply within 24 hours. Serious Marriage Only.")
async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("You are not admin.")
        return
    total = len(users_db)
    premium_count = sum(1 for u in users_db.values() if u.get('premium'))
    text = f"👑 ADMIN PANEL\n\nTotal Users: {total}\nPremium Users: {premium_count}\nFree Users: {total - premium_count}\n\n⚠️ RULE: Connect ONLY after BOTH pay.\n✅ GUARANTEE: No match in 30 days = FREE extend + Manual matching. 60 days = FULL REFUND.\n\nCommands:\n/users - List all users\n/approve <user_id> - Make premium\n/broadcast <message> - Send to all" + CONTACT_TEXT
    await update.message.reply_text(text)
async def list_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not users_db:
        await update.message.reply_text("No users yet.")
        return
    msg = "All Users:\n\n"
    for uid, u in users_db.items():
        msg += f"{u.get('name')} | {u.get('age')} | {u.get('gender')} | {u.get('city')} | Phone: {u.get('phone')} | Email: {u.get('email')} | Wali: {u.get('guardian')} {u.get('wali_phone')} | Witness: {u.get('witness')} {u.get('witness_phone')} | ID: {uid} | Premium: {u.get('premium')}\n"
    await update.message.reply_text(msg[:4000])
async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        await update.message.reply_text("Use: /approve 123456789")
        return
    try:
        target = int(context.args[0])
        if target in users_db:
            users_db[target]['premium'] = True
            await update.message.reply_text(f"✅ {users_db[target].get('name')} is now Premium!")
            await context.bot.send_message(chat_id=target, text="🎉 Your Premium is activated! Type /browse\n\nRemember: We connect you ONLY after BOTH you and your match have paid.\n✅ Guarantee: If no match in 30 days, type /support - Admin will manually find you one." + CONTACT_TEXT)
        else:
            await update.message.reply_text("User not found.")
    except:
        await update.message.reply_text("Invalid ID.")
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    msg = " ".join(context.args)
    if not msg:
        await update.message.reply_text("Use: /broadcast Hello everyone")
        return
    sent = 0
    for uid in users_db.keys():
        try:
            await context.bot.send_message(chat_id=uid, text=f"📢 Announcement:\n\n{msg}" + CONTACT_TEXT)
            sent += 1
        except:
            pass
    await update.message.reply_text(f"Broadcast sent to {sent} users.")
async def mylikes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    likes = likes_db.get(uid, [])
    if not likes:
        await update.message.reply_text("No one has liked you yet. Share: t.me/MatrimonyNG_bot")
    else:
        await update.message.reply_text(f"💖 {len(likes)} people liked you: {', '.join(likes)}")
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
            GENDER: [CallbackQueryHandler(get_gender, pattern="^(Male|Female)$")],
            COUNTRY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_country)],
            CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city)],
            RELIGION: [CallbackQueryHandler(get_religion, pattern="^(Muslim|Christian|Other)$")],
            STATUS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_status)],
            LOOKING_FOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_looking)],
            ABOUT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_about)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
            EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_email)],
            PHOTO: [MessageHandler(filters.PHOTO, get_photo)],
            GUARDIAN: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_guardian)],
            WALI_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_wali_phone)],
            WITNESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_witness)],
            WITNESS_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_witness_phone)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("browse", browse))
    app.add_handler(CommandHandler("premium", premium))
    app.add_handler(CommandHandler("paid", paid))
    app.add_handler(CommandHandler("support", support))
    app.add_handler(CommandHandler("refund", refund_info))
    app.add_handler(CommandHandler("contact", contact))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("users", list_users))
    app.add_handler(CommandHandler("approve", approve))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("mylikes", mylikes))
    app.add_handler(CallbackQueryHandler(handle_like, pattern="^(like_|pass)"))
    app.run_polling()
if __name__ == '__main__':
    threading.Thread(target=lambda: flask_app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))).start()
    main()

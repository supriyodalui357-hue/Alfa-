# bot.py
import json
import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler

TOKEN = "8209237950:AAGRrB9lIct2APgWEDN1wTXiSJDTJ3OQFXo"
OWNER_USERNAME = "Nobita_nobi25"

CHANNEL_ID = "@testingmotivation"
CHANNEL_LINK = "https://t.me/testingmotivation"

DB_FILE = "motivation_db.json"


# -------------------- JSON DATABASE FUNCTIONS --------------------

def load_db():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"users": {}, "stats": {"total_users": 0, "total_motivation_sent": 0}}

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)


def register_user(user):
    db = load_db()
    user_id = str(user.id)

    if user_id not in db["users"]:
        db["users"][user_id] = {
            "name": user.full_name,
            "username": user.username,
            "joined": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "last_used": "Never",
            "motivation_count": 0
        }
        db["stats"]["total_users"] += 1

    save_db(db)


def update_user_usage(user):
    db = load_db()
    user_id = str(user.id)

    db["users"][user_id]["last_used"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db["users"][user_id]["motivation_count"] += 1
    db["stats"]["total_motivation_sent"] += 1

    save_db(db)


# -------------------- NEW MOTIVATION QUOTES (50+) --------------------

MOTIVATIONS = [
    "তুমি আজ যে বই খুলে বসেছো, হয়তো সেই পাতাগুলো তোমাকে এখনই কিছু দিচ্ছে না— কিন্তু বিশ্বাস করো, প্রতিটি শব্দ, প্রতিটি অনুচ্ছেদ তোমাকে এমন এক শক্তি দিচ্ছে, যা তুমি আজ বুঝবে না, কিন্তু ভবিষ্যতের তুমি সেই শক্তিকেই অস্ত্র হিসেবে ব্যবহার করে নিজের পথ বানাবে।",
    "অনেক সময় মনে হবে সবাই তোমার চেয়ে এগিয়ে, আর তুমি পিছিয়ে— কিন্তু তুমি জানো না, তোমার এই সংগ্রামের ভেতর কতটা গভীর শক্তি তৈরি হচ্ছে; যেদিন তা ফুটে উঠবে, সেদিন সবাই থেমে গিয়ে শুধুই তোমার গল্প শুনবে।",
    "যে সাফল্য আজ দূর মনে হচ্ছে, সেটাই ধীরে ধীরে তোমার কাছে আসছে— প্রতিদিনের পড়া, প্রতিদিনের সিদ্ধান্ত, প্রতিদিনের পরিশ্রম তাকে তোমার দিকে টেনে আনছে, আর তুমি ধৈর্য ধরে এগোলে সেটা তোমার হাত ধরবেই।",
    "তুমি হয়তো কখনো কখনো নিজের ওপর রাগ করো— “কেন পারছি না?” কিন্তু মনে রেখো, এই প্রশ্নটাই প্রমাণ করে তুমি হাল ছাড়োনি; যে মানুষ নিজের সীমাকে চ্যালেঞ্জ করে, একদিন তার সীমাই তাকে মাথা নিচু করে সালাম দেয়।",
    "তোমার দিনগুলো হয়তো এখন একঘেয়ে লাগে, পড়াশোনার চাপ মনে হয় পাহাড়— কিন্তু ঠিক এই চাপই একদিন তোমার জীবনের সবচেয়ে সুন্দর অধ্যায় খুলে দেবে।",
    "তুমি যে কোনো ছোট ছোট ভুল করছো, সেগুলো ব্যর্থতা নয়— বরং তোমাকে আরও নিখুঁত হওয়ার দিকে ঠেলে দেওয়া অদৃশ্য শিক্ষাগুলো।",
    "যে রাতে তুমি কাঁদতে কাঁদতে বই খুলে রাখো, সে রাতগুলো কারো অজানা থাকে, কিন্তু ইতিহাস তৈরি হয় ঠিক সেই অন্ধকার রাতেই।",
    "সবাই তোমার সাফল্য উদযাপন করবে, কিন্তু আজকের পরিশ্রম, আজকের সংগ্রাম, আজকের চোখের জল— এগুলো শুধু তুমি জানো।",
    "স্বপ্ন কখনো সহজ পথে হাঁটতে শেখায় না— স্বপ্ন সবসময় সেই পথেই নিয়ে যায়, যেখানে তুমি ভয় পাবে, কাঁপবে, ভেঙে পড়বে।",
    "তুমি আজ যে ছোট ছোট লক্ষ্য পূরণ করছো— একটি অধ্যায় শেষ করা, একটি টপিক বোঝা— এগুলোই একদিন বড় সাফল্যের সিঁড়ি হয়ে দাঁড়াবে।",
    "তুমি ক্লান্ত হলে একটু থামতে পারো, কিন্তু থেমে যাওয়া চলবে না— কারণ তুমি থেমে গেলে তোমার স্বপ্ন থেমে যাবে।",
    "তোমার জীবনের সবচেয়ে সুন্দর দিনগুলো এখনো আসেনি— আর সেসব দিনকে স্বাগত জানানোর একমাত্র উপায় হলো আজকের কষ্টকে গ্রহণ করা।",
    "যে হীরেকে পৃথিবীর সবচেয়ে বেশি চাপ সহ্য করতে হয়, সেই হীরেই পরে সবচেয়ে বেশি দ্যুতি ছড়ায়।",
    "যখন বুঝতে পারো তোমাকে কেউ সাহায্য করছে না, তখন খুশি হও— কারণ সাফল্যের সবচেয়ে শক্তিশালী যাত্রা হলো একা লড়াই করা।",
    "তুমি আজ যতবার নিজের জন্য কিছু করছো— নোট তৈরি, রিভিশন, প্রশ্ন অনুশীলন— ততবার তুমি নিজের ভবিষ্যতের জন্য স্বর্ণের পথ তৈরি করছো।",
    "তুমি আজ যেভাবে নিজের ভবিষ্যৎ নিয়ে চিন্তা করছো, সেটাই প্রমাণ করে তুমি সাধারণ নও।",
    "তোমার এখনকার সংগ্রামগুলোই একদিন তোমার আত্মবিশ্বাসের সবচেয়ে শক্ত স্তম্ভ হয়ে দাঁড়াবে।",
    "যে ছাত্র নিজের দুর্বলতাকে স্বীকার করে এগোতে চায়, তার ভবিষ্যৎ সবসময় উজ্জ্বল হয়।",
    "ভবিষ্যৎকে তুমি কী দিচ্ছো— পড়া, পরিশ্রম, ইচ্ছাশক্তি— সেটা ভাবলে শক্তি পাবে।",
    "যে ছাত্র নিজের দুর্বল জায়গাগুলো ঠিক করতে শুরু করে, তার উন্নতি অন্যদের চেয়ে দ্রুত আসে।",
    "তোমার স্বপ্ন যতই বড় হোক, বাস্তবে সেটাকে অর্জন করার শুরুটা সবসময় আজকের ছোট ছোট সিদ্ধান্ত থেকে হয়।",
    "আজকের কষ্টই আগামী দিনের আরাম।",
    "যে নিজের জীবন বদলাতে চায়, পৃথিবীর কোনো শক্তিই তাকে আটকাতে পারে না।",
    "তোমার ভবিষ্যতের দরজা সবসময় খোলা— শুধু নিয়মিততা আর আত্মবিশ্বাসই যথেষ্ট।",
    "যখন তুমি পড়ার টেবিলে বসে লড়াই করো, তখন মনে রেখো—এই চুপচাপ সময়টাই তোমার সবচেয়ে বড় অস্ত্র।",
    "জীবনে সবারই স্বপ্ন থাকে, কিন্তু সেই স্বপ্ন পূরণ হয় শুধু তাদের যাদের ইচ্ছাশক্তি ঘুমায় না।",
    "হয়তো তোমার পাশে কেউ নেই তোমাকে তাড়াতাড়ি উঠতে বলার জন্য— কিন্তু যাদের পাশে কেউ থাকে না, তারাই শেষ পর্যন্ত নিজের উপর দাঁড়াতে শেখে।",
    "প্রতিদিন একটু একটু করে পড়ো—এটাই তোমাকে সেই জায়গায় নিয়ে যাবে যেখানে তুমি সবসময় যেতে চেয়েছো।",
    "নিজেকে কখনও ছোট ভাববে না। তোমার ভেতরে এমন শক্তি আছে যা তুমি এখনো চেনো না।",
    "যেদিন তুমি বুঝবে—‘পড়াশোনা শুধু নম্বর নয়, এটি আমার ভবিষ্যতের মর্যাদা’—সেদিন থেকেই তোমার জীবন বদলাতে শুরু করবে।",
    "রাস্তা যত কঠিন, জয়ের আনন্দ তত বড়।",
    "আজ যেটা কঠিন লাগছে, কিছুদিন পর সেটাই তোমার শক্তি হয়ে যাবে।",
    "ব্যর্থতা তোমাকে থামাতে নয়, শেখাতে আসে।",
    "তোমার ভবিষ্যৎ ঠিক করবে তোমার আজকের সিদ্ধান্ত।",
    "পৃথিবী তাদের দরজা খুলে দেয় যারা নক করতে জানে।",
    "অন্যরা ছুটি কাটাচ্ছে, আর তুমি যখন পড়ছো—সেই মুহূর্তেই তুমি তাদের থেকে অনেকটা এগিয়ে যাচ্ছ।",
    "নিজেকে বদলাতে কখনও খুব দেরি হয় না।",
    "‘পারবো না’ এই শব্দটা শুধু অলস মানুষের জন্য। তুমি সেই মানুষ নও।",
    "যদি তুমি সত্যিই সফল হতে চাও, তবে আজ থেকেই নিজেকে প্রমাণ করতে শুরু করো।",
    "পড়ার সময় মনোযোগ ভেঙে গেলে ভাবো—‘আমি এটা কাদের জন্য করছি?’ উত্তর পেলেই শক্তি ফিরে আসবে।",
    "যে ছাত্র নিজের স্বপ্নের জন্য রাত জাগে, সৃষ্টিকর্তাও তাকে হতাশ করেন না।",
    "তুমি ঠিক পথেই আছো। শুধু থেমে যেও না। আর একটু চেষ্টা, আর একটু ধৈর্য—তাহলেই তুমি সফলতার দরজা ভেঙে ঢুকে পড়বে।",
    "তোমার আজকের প্রতিটি মিনিটের পরিশ্রম ভবিষ্যতের দরজা খুলে দিচ্ছে। এই কষ্টটাই একদিন তোমাকে অন্যদের থেকে আলাদা করবে।"
]

# বাকি কোড একদম আগের মতোই (শুধু উপরের MOTIVATIONS লিস্ট বদলেছে)

# -------------------- FORCE JOIN CHECK --------------------

async def check_membership(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> bool:
    try:
        member = await context.bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False


async def not_joined_message(update: Update):
    keyboard = [
        [InlineKeyboardButton("Join Group First", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ I Have Joined", callback_data="check_join")]
    ]
    await update.message.reply_text(
        "বট ব্যবহার করতে হলে আগে আমাদের গ্রুপে জয়েন করো!\nজয়েন করার পর আবার /start দাও।",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# -------------------- BOT COMMANDS --------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    if not await check_membership(context, user_id):
        await not_joined_message(update)
        return

    register_user(user)

    await update.message.reply_text(
        "স্বাগতম Class 10 Motivation Bot-এ!\n\n"
        "যখনই মোটিভেশন লাগবে — /motivation লিখবে 🔥",
        parse_mode='HTML'
    )


async def motivation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    if not await check_membership(context, user_id):
        await not_joined_message(update)
        return

    register_user(user)
    update_user_usage(user)

    quote = random.choice(MOTIVATIONS)
    await update.message.reply_text(f"{quote}\n\nBy @{OWNER_USERNAME}")


async def health(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if user.username != OWNER_USERNAME:
        await update.message.reply_text("❌ You are not authorized to use this command.")
        return

    db = load_db()

    msg = "📊 <b>Bot Health Report</b>\n\n"
    msg += f"👥 Total Users: <b>{db['stats']['total_users']}</b>\n"
    msg += f"🔥 Total Motivation Sent: <b>{db['stats']['total_motivation_sent']}</b>\n\n"
    msg += "🧾 <b>User List</b>:\n\n"

    for uid, info in db["users"].items():
        msg += (
            f"🆔 <b>{uid}</b>\n"
            f"👤 {info['name']}\n"
            f"📅 Joined: {info['joined']}\n"
            f"⏳ Last Used: {info['last_used']}\n"
            f"💬 Quotes Taken: {info['motivation_count']}\n"
            f"------------------------\n"
        )

    await update.message.reply_text(msg, parse_mode="HTML")


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "check_join":
        if await check_membership(context, query.from_user.id):
            await query.edit_message_text("জয়েন করার জন্য ধন্যবাদ! এখন /motivation লিখে ব্যবহার করো।")
        else:
            await query.answer("এখনো জয়েন করোনি!", show_alert=True)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("motivation", motivation))
    app.add_handler(CommandHandler("health", health))
    app.add_handler(CallbackQueryHandler(button_callback))

    print("বট চালু হয়েছে ✔ Motivation Bot + JSON Database Active")
    app.run_polling()


if __name__ == "__main__":
    main()
from telegram import *
from telegram.ext import *
from telegram.ext import CallbackQueryHandler
import json , os , sys
from dotenv import load_dotenv

load_dotenv()
ADMIN_ID = os.getenv("ADMIN_ID")
TOKEN = os.getenv("TOKEN")
BOT_USERNAME = "@MyTestBot2025bt_bot"
WORK_HOURS = (7,23)
WORK = {
     "work1" : 6 ,
     "work2" : 2 ,
     "work3" : 1 , 
}

def load_data():
     try :
          with open("appointments.json", "r", encoding="utf-8") as f:
               return json.load(f)
     except:
          return []
def save_data (data):
     with open("appointments.json", "w", encoding="utf-8") as f:
          json.dump(data, f, ensure_ascii=False, indent=4)

user_state = {}
temp_data = {}

async def start (update: Update, context: ContextTypes.DEFAULT_TYPE):
    Keyboard = [
            [
                InlineKeyboardButton("رزرو نوبت", callback_data="reserve")
                ],
            [
                InlineKeyboardButton("پیگیری نوبت", callback_data="followup")
            ],

            [
                InlineKeyboardButton("لغو نوبت", callback_data="cancel"),
                ],
            [
                InlineKeyboardButton("پشتیبانی", callback_data="contact")
            ]
    ]   
    reply_markup = InlineKeyboardMarkup(Keyboard)
    user = update.effective_user
    user_name = user.first_name if user else "عزیز"
    await update.message.reply_text(f"سلام {user_name} خوشحال میشیم بهتون کمک کنیم \n چه کاری کنم؟", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "contact":
        keyboard_C = [
        [
            InlineKeyboardButton("⬅", callback_data="back")
        ]
        ]
        reply_markup_C = InlineKeyboardMarkup(keyboard_C)

        await query.edit_message_text(text="برای پشتیبانی به شماره 123 پیام بدید", reply_markup=reply_markup_C)
    if query.data == "back":
            Keyboard_b = [
                    [
                        InlineKeyboardButton("رزرو نوبت", callback_data="reserve"),
                        InlineKeyboardButton("پیگیری نوبت", callback_data="follow up"),
                        ],
                    [
                        InlineKeyboardButton("پشتیبانی", callback_data="contact"),
                        InlineKeyboardButton("لغو نوبت", callback_data="cancel"),
                        ],
            
            ]   
            reply_markup_b = InlineKeyboardMarkup(Keyboard_b)
            await query.edit_message_text("برگشتی به منوی اصلی", reply_markup=reply_markup_b)
    if query.data == "reserve":
         user_state[query.from_user.id] = "waiting for name"
         temp_data[query.from_user.id]= {}
         await query.edit_message_text("نام و نام خانوادگی خود را وارد کنید :")

async def handle_message(update: Update , context: ContextTypes.DEFAULT_TYPE):
    print(" follow up called")
    global user_state
    user_id = update.message.from_user.id
    text = update.message.text
    if user_id not in user_state:
        return
    state = user_state[user_id]
    if state == "waiting for name":
        temp_data[user_id]["name"] = text
        user_state[user_id] = "waiting for job"
        await update.message.reply_text("کار خود را بدون غلط املایی وارد کنید \n work1 \n work2 \n work3")
    elif state == "waiting for job":
        temp_data[user_id]["job"] = text 
        user_state[user_id] = "waiting for time"
        await update.message.reply_text("تایم مورد نظر خود را وارد کنید \nمثلا 18:00")
    elif state == "waiting for time":
        temp_data[user_id]["time"] = text 
        user_state[user_id] = "waiting for date"
        await update.message.reply_text("تاریخ مورد نظر خود را وارد کنید \n مثلا : 20.8.1404")
    elif state == "waiting for date" :
        temp_data[user_id]["date"] = text
        user_state[user_id] = "waiting for phonenumber"
        await update.message.reply_text("شماره تلفن خود را وارد کنید")
    elif state == "waiting for phonenumber":
        temp_data[user_id]["phonenumber"] = text
        temp_data[user_id]["user_id"] = user_id
        data = load_data()
        data.append(temp_data[user_id])
        save_data(data)

        await context.bot.send_message(
             chat_id = ADMIN_ID, text=(
                f"کاربر جدید نوبت گرفت 📩: \n\n"
                f"نام 💁: {temp_data[user_id]['name']}\n"
                f"خدمات 💼: {temp_data[user_id]['job']}\n"
                f"زمان 🕒: {temp_data[user_id]['time']}\n"
                f"تاریخ 📅: {temp_data[user_id]['date']}\n"
                f"شماره تلفن 📞: {temp_data[user_id]['phonenumber']}"
                f"آیدی کاربر 🆔: {user_id}"
             )
        )

        del user_state[user_id]
        del temp_data[user_id]

        Keyboard_R = [
             [
                  InlineKeyboardButton("پیگیری نوبت", callback_data="followup")
             ],
             
             [
                  InlineKeyboardButton("لغو نوبت", callback_data="cancel")
             ],

             [
                  InlineKeyboardButton("پشتیبانی", callback_data="contact")
             ]
        ]
        reply_markup_R = InlineKeyboardMarkup(Keyboard_R)
        await update.message.reply_text("نوبت شما با موفقیت ذخیره شد", reply_markup=reply_markup_R)

async def check_appointment(update, context):
    query = update.callback_query
    user_id = query.from_user.id
    data = load_data()

    appointment = next((item for item in data if item.get("user_id")==user_id), None)
    if appointment:
         text = (
              f"نوبت شما  📋 : \n\n"
              f"اسم 💁 : {appointment['name']}\n"
              f"خدمات 💼 : {appointment['job']}\n"
              f"زمان 🕒 : {appointment['time']}\n\n"
              f"تاریخ 📅 : {appointment['date']}\n"
              f"برای رزرو نوبت جدید ابتدا نوبت فعلی لغو کنید و سپس نوبت جدید اضافه کنید ⬇️"
         )
    else:
         text = "هنوز نوبتی برای شما ثبت نشده"

    Keyboard_P = [
         [
            InlineKeyboardButton("لغو نوبت", callback_data="cancel")
         ],

         [
            InlineKeyboardButton("رزرو نوبت", callback_data="reserve")
         ],

         [
            InlineKeyboardButton("پشتیبانی", callback_data="contact")    
         ]
    ]
    reply_markup_P = InlineKeyboardMarkup(Keyboard_P)
    
    await query.edit_message_text(text=text, reply_markup=reply_markup_P)

async def cancel_appointment(update, context):
     query = update.callback_query
     await query.answer()

     user_id = query.from_user.id
     data = load_data()
     new_data = [item for item in data if item.get("user_id") != user_id]
     save_data(new_data)
     await query.edit_message_text("نوبت شما با موفقیت لغو شد")

async def admin_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ فقط ادمین می‌تونه از این دستور استفاده کنه.")
        return
    
    try:
        user_id = int(context.args[0])
        message = " ".join(context.args[1:])
        await context.bot.send_message(chat_id=user_id, text=f"📢 پیام از ادمین:\n\n{message}")
        await update.message.reply_text("✅ پیام برای کاربر ارسال شد.")
    except (IndexError, ValueError):
        await update.message.reply_text("❗ استفاده درست: /msg user_id پیام شما", parse_mode="Markdown")

def main ():
    APP = ApplicationBuilder().token(TOKEN).build()

    start_handler = CommandHandler("start", start)
    APP.add_handler(start_handler)
    check_handler = CallbackQueryHandler(check_appointment, pattern="followup")
    APP.add_handler(check_handler)
    APP.add_handler(CallbackQueryHandler(cancel_appointment , pattern="cancel"))
    APP.add_handler(CallbackQueryHandler(button_handler))
    APP.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    APP.add_handler(CommandHandler("msg", admin_message))
    
    APP.run_polling()
if __name__ == "__main__" :
    main()
import asyncio
import os

from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

# =========================================================
# تنظیمات
# =========================================================

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN داخل فایل .env قرار داده نشده است.")

if not ADMIN_ID:
    raise ValueError("ADMIN_ID داخل فایل .env قرار داده نشده است.")

try:
    ADMIN_ID = int(ADMIN_ID)
except ValueError:
    raise ValueError("ADMIN_ID باید یک آیدی عددی تلگرام باشد.")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# =========================================================
# قیمت سرویس‌ها
# =========================================================

PLANS = [
    ("۲ گیگابایت", "130,000"),
    ("۵ گیگابایت", "160,000"),
    ("۱۰ گیگابایت", "210,000"),
    ("۱۵ گیگابایت", "260,000"),
    ("۲۰ گیگابایت", "310,000"),
    ("۳۰ گیگابایت", "410,000"),
    ("۴۰ گیگابایت", "510,000"),
    ("۵۰ گیگابایت", "610,000"),
    ("۱۰۰ گیگابایت", "1,110,000"),
]


# =========================================================
# اطلاعات موقت سفارش‌ها
# =========================================================

pending_orders = {}

waiting_for_receipt = set()


# =========================================================
# پیام خوشامدگویی
# =========================================================

WELCOME_TEXT = """
⚡ <b>به Nova VPN خوش اومدی!</b>

🚀 به ربات رسمی Nova VPN خوش آمدید.

🔐 سرویس‌های پایدار و پرسرعت
⚡ فعال‌سازی سریع
🛒 خرید آسان
📦 مدیریت سرویس‌ها از داخل ربات

👇 از منوی زیر گزینه موردنظرت رو انتخاب کن:
"""


# =========================================================
# منوی اصلی
# =========================================================

def main_menu():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔐 خرید اشتراک",
                    callback_data="buy",
                    style="success"
                ),
                InlineKeyboardButton(
                    text="♻️ تمدید سرویس",
                    callback_data="renew",
                    style="primary"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🛡️ سرویس‌های من",
                    callback_data="my_services",
                    style="danger"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔑 اکانت تست",
                    callback_data="test_account",
                    style="primary"
                ),
                InlineKeyboardButton(
                    text="📖 راهنما",
                    callback_data="help",
                    style="success"
                )
            ]
        ]
    )


# =========================================================
# منوی حجم سرویس‌ها
# =========================================================

def plans_menu():

    buttons = []

    for index, (volume, price) in enumerate(PLANS):

        buttons.append([
            InlineKeyboardButton(
                text=f"🔹 {volume} — {price} تومان",
                callback_data=f"plan_{index}"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            text="🔙 بازگشت",
            callback_data="back"
        )
    ])

    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )


# =========================================================
# /start
# =========================================================

@dp.message(CommandStart())
async def start(message: Message):

    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


# =========================================================
# خرید سرویس
# =========================================================

@dp.callback_query(F.data == "buy")
async def buy_service(callback: CallbackQuery):

    await callback.message.edit_text(
        "🛒 <b>خرید سرویس</b>\n\n"
        "📅 مدت سرویس: <b>۱ ماهه</b>\n\n"
        "📦 حجم موردنظر خودت رو انتخاب کن:",
        reply_markup=plans_menu(),
        parse_mode="HTML"
    )

    await callback.answer()


# =========================================================
# انتخاب حجم
# =========================================================

@dp.callback_query(F.data.startswith("plan_"))
async def select_plan(callback: CallbackQuery):

    index = int(callback.data.split("_")[1])

    if index < 0 or index >= len(PLANS):
        await callback.answer(
            "❌ سرویس پیدا نشد.",
            show_alert=True
        )
        return

    volume, price = PLANS[index]

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💳 ادامه پرداخت",
                    callback_data=f"pay_{index}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔙 بازگشت",
                    callback_data="buy"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        f"⚡ <b>سرویس انتخابی</b>\n\n"
        f"📦 حجم: <b>{volume}</b>\n"
        f"📅 مدت: <b>۱ ماه</b>\n"
        f"💰 قیمت: <b>{price} تومان</b>\n\n"
        f"برای ادامه خرید روی دکمه زیر بزن:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )

    await callback.answer()


# =========================================================
# ادامه پرداخت
# =========================================================

@dp.callback_query(F.data.startswith("pay_"))
async def payment(callback: CallbackQuery):

    index = int(callback.data.split("_")[1])

    if index < 0 or index >= len(PLANS):
        await callback.answer(
            "❌ سرویس پیدا نشد.",
            show_alert=True
        )
        return

    volume, price = PLANS[index]

    user_id = callback.from_user.id

    pending_orders[user_id] = {
        "volume": volume,
        "price": price,
        "duration": "۱ ماه",
        "link": None,
        "waiting_for_link": False,
    }

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📸 ارسال رسید",
                    callback_data="send_receipt"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔙 بازگشت",
                    callback_data="buy"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        f"💳 <b>ادامه پرداخت</b>\n\n"
        f"📦 سرویس: <b>{volume}</b>\n"
        f"📅 مدت: <b>۱ ماه</b>\n"
        f"💰 مبلغ: <b>{price} تومان</b>\n\n"
        f"لطفاً مبلغ را به کارت زیر واریز کنید:\n\n"
        f"💳 <b>شماره کارت:</b>\n"
        f"<code>5047061660546587</code>\n\n"
        f"👤 <b>به نام: مجید برزگر</b>\n\n"
        f"بعد از پرداخت، تصویر رسید را از طریق دکمه زیر ارسال کن.",
        reply_markup=keyboard,
        parse_mode="HTML"
    )

    await callback.answer()


# =========================================================
# ارسال رسید
# =========================================================

@dp.callback_query(F.data == "send_receipt")
async def request_receipt(callback: CallbackQuery):

    user_id = callback.from_user.id

    if user_id not in pending_orders:
        await callback.answer(
            "❌ ابتدا یک سرویس انتخاب کن.",
            show_alert=True
        )
        return

    waiting_for_receipt.add(user_id)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔙 بازگشت",
                    callback_data="back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        "📸 <b>ارسال رسید</b>\n\n"
        "لطفاً تصویر رسید پرداخت را همینجا ارسال کن.\n\n"
        "⚠️ تصویر رسید را به صورت عکس ارسال کن.",
        reply_markup=keyboard,
        parse_mode="HTML"
    )

    await callback.answer()


# =========================================================
# دریافت رسید
# =========================================================

@dp.message(F.photo)
async def receive_receipt(message: Message):

    user_id = message.from_user.id

    if user_id not in waiting_for_receipt:
        return

    waiting_for_receipt.discard(user_id)

    order = pending_orders.get(user_id)

    if not order:
        await message.answer(
            "❌ اطلاعات سفارش پیدا نشد.\n"
            "لطفاً دوباره از قسمت خرید سرویس اقدام کن."
        )
        return

    volume = order["volume"]
    price = order["price"]
    duration = order["duration"]

    user = message.from_user

    username = (
        f"@{user.username}"
        if user.username
        else "ندارد"
    )

    # =====================================================
    # اطلاعات سفارش برای ادمین
    # =====================================================

    admin_text = (
        "🔔 <b>رسید پرداخت جدید</b>\n\n"

        f"👤 نام مشتری: <b>{user.full_name}</b>\n"
        f"🆔 آیدی عددی: <code>{user.id}</code>\n"
        f"📱 یوزرنیم: {username}\n\n"

        f"📦 حجم: <b>{volume}</b>\n"
        f"📅 مدت: <b>{duration}</b>\n"
        f"💰 مبلغ: <b>{price} تومان</b>\n\n"

        "👇 بعد از بررسی پرداخت، لینک اشتراک را برای مشتری ارسال کن."
    )

    admin_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔗 فرستادن لینک اشتراک",
                    callback_data=f"send_link_{user_id}"
                )
            ]
        ]
    )

    # ارسال عکس رسید به ادمین
    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=message.photo[-1].file_id,
        caption=admin_text,
        reply_markup=admin_keyboard,
        parse_mode="HTML"
    )

    # پیام به مشتری
    await message.answer(
        "✅ <b>رسید شما ثبت شد.</b>\n\n"
        "مشتری عزیز، رسید شما ثبت و برای ادمین ارسال خواهد شد.\n\n"
        "⏳ پس از پیگیری و تأیید پرداخت، لینک اشتراک شما ارسال خواهد شد.",
        parse_mode="HTML"
    )


# =========================================================
# ادمین - فرستادن لینک اشتراک
# =========================================================

@dp.callback_query(F.data.startswith("send_link_"))
async def admin_send_link(callback: CallbackQuery):

    if callback.from_user.id != ADMIN_ID:
        await callback.answer(
            "⛔ شما دسترسی ادمین ندارید.",
            show_alert=True
        )
        return

    user_id = int(callback.data.split("_")[2])

    if user_id not in pending_orders:
        await callback.answer(
            "❌ سفارش پیدا نشد.",
            show_alert=True
        )
        return

    pending_orders[user_id]["waiting_for_link"] = True

    await callback.message.answer(
        "🔗 <b>فرستادن لینک اشتراک</b>\n\n"
        f"👤 آیدی مشتری:\n"
        f"<code>{user_id}</code>\n\n"
        "حالا لینک اشتراک را در یک پیام ارسال کن.",
        parse_mode="HTML"
    )

    await callback.answer()


# =========================================================
# ادمین - دریافت لینک
# =========================================================

@dp.message(F.text)
async def receive_link(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    link = message.text.strip()

    target_user_id = None

    for user_id, order in pending_orders.items():

        if order.get("waiting_for_link") is True:
            target_user_id = user_id
            break

    if not target_user_id:
        return

    pending_orders[target_user_id]["waiting_for_link"] = False
    pending_orders[target_user_id]["link"] = link

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🏠 منوی اصلی",
                    callback_data="back"
                )
            ]
        ]
    )

    try:

        await bot.send_message(
            chat_id=target_user_id,
            text=(
                "🎉 <b>لینک اشتراک شما آماده است!</b>\n\n"

                "🔗 <b>لینک اشتراک شما:</b>\n\n"

                f"<code>{link}</code>\n\n"

                "⚡ با تشکر از انتخاب Nova VPN ❤️"
            ),
            reply_markup=keyboard,
            parse_mode="HTML"
        )

        await message.answer(
            "✅ لینک با موفقیت برای مشتری ارسال شد."
        )

    except Exception as error:

        await message.answer(
            f"❌ ارسال لینک ناموفق بود:\n\n{error}"
        )


# =========================================================
# سرویس‌های من
# =========================================================

@dp.callback_query(F.data == "my_services")
async def my_services(callback: CallbackQuery):

    user_id = callback.from_user.id

    order = pending_orders.get(user_id)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔙 بازگشت",
                    callback_data="back"
                )
            ]
        ]
    )

    if order and order.get("link"):

        await callback.message.edit_text(
            "📦 <b>سرویس‌های من</b>\n\n"

            f"📦 حجم: <b>{order['volume']}</b>\n"
            f"📅 مدت: <b>{order['duration']}</b>\n"
            f"💰 مبلغ: <b>{order['price']} تومان</b>\n\n"

            "🔗 <b>لینک اشتراک:</b>\n"
            f"<code>{order['link']}</code>",

            reply_markup=keyboard,
            parse_mode="HTML"
        )

    else:

        await callback.message.edit_text(
            "📦 <b>سرویس‌های من</b>\n\n"
            "هنوز لینک اشتراکی برای حساب شما ثبت نشده است. ❌",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    await callback.answer()


# =========================================================
# راهنما
# =========================================================

@dp.callback_query(F.data == "help")
async def help_menu(callback: CallbackQuery):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔙 بازگشت",
                    callback_data="back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        "📖 <b>راهنمای Nova VPN</b>\n\n"

        "🛒 <b>خرید سرویس</b>\n"
        "از قسمت خرید سرویس، حجم موردنظرت را انتخاب کن.\n\n"

        "💳 <b>پرداخت</b>\n"
        "مبلغ سرویس را به شماره کارت اعلام‌شده واریز کن.\n\n"

        "📸 <b>ارسال رسید</b>\n"
        "بعد از پرداخت، تصویر رسید را ارسال کن.\n\n"

        "📦 <b>سرویس‌های من</b>\n"
        "بعد از تأیید پرداخت، لینک اشتراک از این قسمت هم قابل مشاهده است.\n\n"

        "⚡ <b>Nova VPN</b>\n"
        "سریع، ساده و مطمئن.",

        reply_markup=keyboard,
        parse_mode="HTML"
    )

    await callback.answer()


# =========================================================
# بازگشت به منوی اصلی
# =========================================================

@dp.callback_query(F.data == "back")
async def back(callback: CallbackQuery):

    user_id = callback.from_user.id

    waiting_for_receipt.discard(user_id)

    await callback.message.edit_text(
        WELCOME_TEXT,
        reply_markup=main_menu(),
        parse_mode="HTML"
    )

    await callback.answer()


# =========================================================
# اجرای ربات
# =========================================================

async def main():

    print("⚡ Nova VPN Bot Started...")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

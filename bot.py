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

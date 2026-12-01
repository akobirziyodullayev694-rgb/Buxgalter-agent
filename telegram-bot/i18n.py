"""Bot interface texts in Uzbek, Russian and English."""

from __future__ import annotations

LANGS = ("uz", "ru", "en")
DEFAULT_LANG = "uz"
LANG_NAMES = {"uz": "🇺🇿 O'zbekcha", "ru": "🇷🇺 Русский", "en": "🇬🇧 English"}
# Language name used in the agent instructions
LANG_FULL = {"uz": "Uzbek (Latin script)", "ru": "Russian", "en": "English"}

T: dict[str, dict[str, str]] = {
    "start": {
        "uz": (
            "Assalomu alaykum! Men Buxgalter AI agentman (IFRS + O'zbekiston soliqlari).\n\n"
            "Nima qila olaman:\n"
            "• Bank ko'chirmasi, hisob-faktura, Excel yuborsangiz — provodka va hisobot\n"
            "• Ish haqi, QQS, foyda solig'i hisoblash\n"
            "• Oy yopilishi, moliyaviy hisobotlar, solishtirish\n"
            "• IFRS va buxgalteriya savollari\n\n"
            "Fayl yuboring, savol yozing yoki 🎤 ovozli xabar yuboring — o'zbek, rus yoki ingliz tilida.\n\n"
            "Buyruqlar:\n/report — oylik hisobot\n/daily — har kuni 21:00 da hisobot\n/call — hisobotni qo'ng'iroq qilib aytish\n/profile — biznes profili\n/new — yangi suhbat\n/files — fayllar\n/lang — til\n/id — ID raqamingiz"
        ),
        "ru": (
            "Здравствуйте! Я — AI-бухгалтер (МСФО + налоги Узбекистана).\n\n"
            "Что я умею:\n"
            "• Пришлите банковскую выписку, счёт-фактуру или Excel — сделаю проводки и отчёт\n"
            "• Расчёт зарплаты, НДС, налога на прибыль\n"
            "• Закрытие месяца, финансовая отчётность, сверки\n"
            "• Вопросы по МСФО и бухучёту\n\n"
            "Отправьте файл, напишите вопрос или 🎤 голосовое — на русском, узбекском или английском.\n\n"
            "Команды:\n/report — месячный отчёт\n/daily — отчёт каждый день в 21:00\n/call — отчёт звонком\n/profile — профиль бизнеса\n/new — новый диалог\n/files — файлы\n/lang — язык\n/id — ваш ID"
        ),
        "en": (
            "Hello! I'm an AI accountant (IFRS + Uzbekistan taxes).\n\n"
            "What I can do:\n"
            "• Send a bank statement, invoice or Excel file — I'll draft journal entries and a report\n"
            "• Payroll, VAT and profit tax calculations\n"
            "• Month-end close, financial statements, reconciliations\n"
            "• IFRS and accounting questions\n\n"
            "Send a file, type a question or send a 🎤 voice message — in English, Uzbek or Russian.\n\n"
            "Commands:\n/report — monthly report\n/daily — daily report at 21:00\n/call — report by phone call\n/profile — business profile\n/new — new conversation\n/files — files\n/lang — language\n/id — your ID"
        ),
    },
    "no_access": {
        "uz": "Sizda ruxsat yo'q. ID raqamingiz: {id}\nUni bot egasiga yuboring — ruxsat ro'yxatiga qo'shadi.",
        "ru": "У вас нет доступа. Ваш ID: {id}\nОтправьте его владельцу бота, чтобы он добавил вас в список.",
        "en": "You don't have access. Your ID: {id}\nSend it to the bot owner to be added to the allow list.",
    },
    "no_access_short": {
        "uz": "Ruxsat yo'q. /start bosing.",
        "ru": "Нет доступа. Нажмите /start.",
        "en": "No access. Press /start.",
    },
    "new": {
        "uz": "🆕 Yangi suhbat boshlandi. Yuklangan fayllar saqlanib qoldi.",
        "ru": "🆕 Начат новый диалог. Загруженные файлы сохранены.",
        "en": "🆕 New conversation started. Uploaded files are kept.",
    },
    "files": {
        "uz": "📥 Yuklangan:\n{ins}\n\n📤 Hisobotlar:\n{outs}",
        "ru": "📥 Загружено:\n{ins}\n\n📤 Отчёты:\n{outs}",
        "en": "📥 Uploaded:\n{ins}\n\n📤 Reports:\n{outs}",
    },
    "id": {"uz": "Sizning Telegram ID: {id}", "ru": "Ваш Telegram ID: {id}", "en": "Your Telegram ID: {id}"},
    "busy": {
        "uz": "⏳ Oldingi so'rov hali ishlanmoqda, biroz kuting.",
        "ru": "⏳ Предыдущий запрос ещё обрабатывается, подождите.",
        "en": "⏳ Your previous request is still running, please wait.",
    },
    "done": {"uz": "✅ Tayyor.", "ru": "✅ Готово.", "en": "✅ Done."},
    "error": {
        "uz": "Xatolik yuz berdi: {err}. Qayta urinib ko'ring yoki /new bosing.",
        "ru": "Произошла ошибка: {err}. Попробуйте ещё раз или нажмите /new.",
        "en": "An error occurred: {err}. Try again or press /new.",
    },
    "no_answer": {
        "uz": "Agent javob qaytarmadi. Qayta urinib ko'ring.",
        "ru": "Агент не вернул ответ. Попробуйте ещё раз.",
        "en": "The agent returned no answer. Please try again.",
    },
    "too_big": {
        "uz": "Fayl juda katta (>{mb} MB).",
        "ru": "Файл слишком большой (>{mb} МБ).",
        "en": "File is too large (>{mb} MB).",
    },
    "stt_off": {
        "uz": "🎤 Ovozli xabar hali sozlanmagan (bot egasi .env da STT kalitini ko'rsatishi kerak). Hozircha matn yozing.",
        "ru": "🎤 Голосовые сообщения ещё не настроены (владельцу бота нужно указать ключ STT в .env). Пока напишите текстом.",
        "en": "🎤 Voice messages are not set up yet (the bot owner must add an STT key in .env). Please type for now.",
    },
    "stt_fail": {
        "uz": "🎤 Ovozni matnga aylantirib bo'lmadi ({err}). Matn bilan yozib ko'ring.",
        "ru": "🎤 Не удалось распознать голос ({err}). Попробуйте написать текстом.",
        "en": "🎤 Couldn't transcribe the voice message ({err}). Please try typing.",
    },
    "heard": {"uz": "🎤 Tushundim: «{text}»", "ru": "🎤 Распознано: «{text}»", "en": "🎤 I heard: “{text}”"},
    "choose_lang": {
        "uz": "Tilni tanlang:",
        "ru": "Выберите язык:",
        "en": "Choose your language:",
    },
    "lang_set": {
        "uz": "✅ Til: O'zbekcha. Istalgan tilda yozishingiz mumkin — men shu tilda javob beraman.",
        "ru": "✅ Язык: русский. Можете писать на любом из трёх языков — я отвечу на нём же.",
        "en": "✅ Language: English. You can write in any of the three languages — I'll reply in the same one.",
    },
    "daily_title": {"uz": "🌙 Bugungi hisobot", "ru": "🌙 Отчёт за сегодня", "en": "🌙 Today's report"},
    "daily_on": {
        "uz": "✅ Har kuni soat {time} da bugungi savdo hisobotini matn va ovozli xabar qilib yuboraman. O'chirish: /daily off. Hozir ko'rish: /daily now",
        "ru": "✅ Каждый день в {time} буду присылать отчёт за день текстом и голосом. Выключить: /daily off. Сейчас: /daily now",
        "en": "✅ Every day at {time} I'll send today's report as text and a voice message. Turn off: /daily off. Now: /daily now",
    },
    "daily_off": {
        "uz": "🔕 Kunlik hisobot o'chirildi. Yoqish: /daily on",
        "ru": "🔕 Ежедневный отчёт выключен. Включить: /daily on",
        "en": "🔕 Daily report turned off. Turn on: /daily on",
    },
    "call_on": {
        "uz": "📞 Tayyor! Har kuni {time} da {user} ga Telegram orqali qo'ng'iroq qilib, hisobotni o'zbekcha o'qib beraman.\n\nMuhim: bir marta @CallMeBot_txtbot ga /start yozing — busiz qo'ng'iroq kelmaydi.\nSinash: /call test · O'chirish: /call off",
        "ru": "📞 Готово! Каждый день в {time} буду звонить {user} в Telegram и зачитывать отчёт.\n\nВажно: один раз отправьте /start боту @CallMeBot_txtbot — без этого звонок не придёт.\nПроверить: /call test · Выключить: /call off",
        "en": "📞 Done! Every day at {time} I'll call {user} on Telegram and read the report aloud.\n\nImportant: send /start to @CallMeBot_txtbot once — calls won't arrive without it.\nTest: /call test · Turn off: /call off",
    },
    "call_off": {"uz": "📵 Qo'ng'iroq o'chirildi. Hisobot matn va ovozli xabar bo'lib keladi.", "ru": "📵 Звонки выключены. Отчёт будет приходить текстом и голосовым.", "en": "📵 Calls turned off. The report will come as text and a voice message."},
    "call_need_user": {
        "uz": "Telegram username'ingizni yozing, masalan: /call @akobir. (Username Telegram sozlamalarida o'rnatiladi.)",
        "ru": "Укажите ваш Telegram username, например: /call @akobir. (Username задаётся в настройках Telegram.)",
        "en": "Send your Telegram username, e.g. /call @akobir. (Set it in Telegram settings.)",
    },
    "call_not_setup": {
        "uz": "📞 Qo'ng'iroq hali sozlanmagan: bot egasi .env da PUBLIC_BASE_URL va AISHA_API_KEY ni ko'rsatishi kerak.",
        "ru": "📞 Звонки ещё не настроены: владельцу бота нужно указать PUBLIC_BASE_URL и AISHA_API_KEY в .env.",
        "en": "📞 Calls are not set up yet: the bot owner must set PUBLIC_BASE_URL and AISHA_API_KEY in .env.",
    },
    "call_failed": {"uz": "📞 Qo'ng'iroq qilib bo'lmadi ({err}). Hisobot yuqorida.", "ru": "📞 Не удалось позвонить ({err}). Отчёт выше.", "en": "📞 Couldn't place the call ({err}). The report is above."},
    "call_test_text": {
        "uz": "Assalomu alaykum! Bu buxgalter botingiz. Qo'ng'iroq ishlayapti, har kuni kechqurun shu tarzda hisobot beraman.",
        "ru": "Здравствуйте! Это ваш бот-бухгалтер. Звонок работает, каждый вечер я буду так докладывать отчёт.",
        "en": "Hello! This is your accountant bot. Calls work — I'll report like this every evening.",
    },
}

COMMANDS = {
    "uz": [("report", "Oylik hisobot"), ("daily", "Kunlik hisobot 21:00"), ("call", "Qo'ng'iroq bilan hisobot"), ("profile", "Biznes profili"), ("new", "Yangi suhbat"), ("files", "Fayllar va hisobotlar"), ("lang", "Tilni o'zgartirish"), ("id", "ID raqamim")],
    "ru": [("report", "Месячный отчёт"), ("daily", "Отчёт в 21:00"), ("call", "Отчёт звонком"), ("profile", "Профиль бизнеса"), ("new", "Новый диалог"), ("files", "Файлы и отчёты"), ("lang", "Сменить язык"), ("id", "Мой ID")],
    "en": [("report", "Monthly report"), ("daily", "Daily report 21:00"), ("call", "Report by phone call"), ("profile", "Business profile"), ("new", "New conversation"), ("files", "Files and reports"), ("lang", "Change language"), ("id", "My ID")],
}


def t(key: str, lang: str, **kw) -> str:
    text = T[key].get(lang) or T[key][DEFAULT_LANG]
    return text.format(**kw) if kw else text


def from_telegram(code: str | None) -> str:
    """Map a Telegram language_code (e.g. 'ru', 'en-US', 'uz') to a supported language."""
    base = (code or "").split("-")[0].lower()
    return base if base in LANGS else DEFAULT_LANG

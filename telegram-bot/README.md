# Buxgalter — Telegram bot

Buxgalter AI agentni Telegram orqali ishlatish: savol yozasiz yoki fayl yuborasiz
(bank ko'chirmasi, hisob-faktura, Excel, PDF, rasm) — agent ishlab, javob va Excel
hisobotni chatga qaytaradi.

## Qanday ishlaydi
```
Telegram  →  bot.py  →  Claude Agent SDK  →  CLAUDE.md + 109 skill
   ↑                                             │
   └──── javob matni + workspace/<chat>/outbox/*.xlsx
```
- Har bir chatning o'z papkasi bor: `workspace/<chat_id>/inbox` (yuklangan fayllar)
  va `outbox` (tayyor hisobotlar).
- Suhbat davom etadi (agent oldingi xabarlarni eslaydi). `/new` — yangi suhbat.
- Faqat `ALLOWED_USER_IDS` dagi foydalanuvchilar ishlata oladi.

## 💻 Kompyuterda sinab ko'rish (eng oson yo'l)
**Windows:**
1. [Python](https://www.python.org/downloads/) o'rnating — o'rnatishda **"Add python.exe to PATH"** belgisini qo'ying.
2. [Git for Windows](https://git-scm.com/download/win) o'rnating (agent uchun kerak).
3. GitHub'dan loyihani yuklab oling: **Code → Download ZIP**, keyin ZIP'ni oching (Extract All).
4. `telegram-bot` papkasidagi **`start-windows.bat`** ni ikki marta bosing.
   - Birinchi marta Bloknot ochiladi: token, API kalit va ID'ni yozib, saqlang.
   - Yana ikki marta bosing — bot ishga tushadi (birinchi safar 2–5 daqiqa o'rnatadi).
5. Telegram'da botingizga `/start` yozing.

**Mac:** `start-mac.command` ni ikki marta bosing (birinchi safar: o'ng tugma → Open).

⚠️ Kompyuter o'chsa yoki uxlasa, bot ham to'xtaydi. Doimiy ishlashi uchun keyin serverga ko'chiramiz (pastda).

## 1. Kerakli narsalar
1. **Bot token** — Telegram'da [@BotFather](https://t.me/BotFather) → `/newbot` → tokenni nusxalang.
2. **Anthropic API kaliti** — https://console.anthropic.com → API Keys (to'lov kartasi ulangan bo'lishi kerak).
3. **Server** — 24/7 ishlashi uchun VPS (1 vCPU, 1–2 GB RAM yetadi), Docker o'rnatilgan.
   Sinab ko'rish uchun o'z kompyuteringizda ham ishga tushirsa bo'ladi.

## 2. Ishga tushirish (Docker — tavsiya)
```bash
git clone https://github.com/<user>/buxgalter-agent.git
cd buxgalter-agent
cp telegram-bot/.env.example telegram-bot/.env
nano telegram-bot/.env        # token, API kalit, ID larni yozing
docker compose up -d --build
docker compose logs -f        # loglarni ko'rish
```

**Telegram ID ni bilish:** botni ishga tushiring, unga `/id` yozing, chiqqan raqamni
`ALLOWED_USER_IDS` ga qo'shing va `docker compose restart` qiling.

## 3. Dockersiz (Python 3.10+)
```bash
pip install -r telegram-bot/requirements.txt
export $(grep -v '^#' telegram-bot/.env | xargs)
python telegram-bot/bot.py
```

## 🌐 Uch til: o'zbek, rus, ingliz
- **Agent** qaysi tilda yozsangiz yoki gapirsangiz, o'sha tilda javob beradi va o'sha
  tilning buxgalteriya atamalarini ishlatadi (provodka / проводка / journal entry).
  Excel hisobot ham shu tilda bo'ladi.
- **Bot menyusi va xabarlari** — Telegram ilovangiz tiliga qarab avtomatik tanlanadi.
- `/lang` — tilni qo'lda tanlash (🇺🇿 / 🇷🇺 / 🇬🇧 tugmalari). Tanlov ovozni tanishda ham ishlatiladi.
- O'zbek tilida lotin yozuvi standart; kirillcha yozsangiz, kirillchada javob beradi.

## 🎤 Ovozli xabarlar
Botga ovozli xabar (yoki audio fayl, dumaloq video) yuborsangiz, u avval ovozni matnga
aylantiradi, "🎤 Tushundim: «…»" deb ko'rsatadi va keyin agent sifatida javob beradi.

`.env` da provayderni tanlang:

| `STT_PROVIDER` | Kalit | Qachon tanlash kerak |
|---|---|---|
| `aisha` (standart) | `AISHA_API_KEY` — [space.aisha.group](https://space.aisha.group) | O'zbek tili uchun maxsus o'qitilgan, sheva va aralash (o'zbek-rus) nutqni yaxshi tushunadi |
| `openai` | `OPENAI_API_KEY` — [platform.openai.com](https://platform.openai.com/api-keys) | Allaqachon OpenAI kalitingiz bo'lsa; rus va ingliz tilida ham kuchli |

Ovoz yozuvlari matnga aylantirilgandan keyin serverda saqlanmaydi (o'chiriladi).
Kalit ko'rsatilmasa, bot ovozli xabarga "hali sozlanmagan" deb javob beradi va matn bilan ishlashda davom etadi.

## 📒 Hisob daftari va 🌙 kunlik hisobot
- **Daftar**: sotuv, xarid yoki xarajatni oddiy gapirib yuborasiz — *"Bugun Aliga 2 ta
  Chanel sotdim, 300 mingdan, Click"* — bot uni `hisob.xlsx` daftariga yozadi va qisqa
  tasdiq beradi. Ma'lumot yetishmasa (soni, narxi), so'raydi. O'xshash nomli tovar bo'lsa,
  dublikat ochmasdan "shu tovarmi?" deb so'raydi.
- **Kunlik hisobot**: `/daily` ni bosing — har kuni soat **21:00** da (Toshkent vaqti) bot
  bugungi tushum, buyurtmalar, foyda, eng ko'p sotilgan tovar va tugayotgan qoldiqni
  **matn + ovozli xabar** qilib yuboradi va "Bugun yana sotuv bo'ldimi?" deb so'raydi.
  Ovoz bilan javob berasiz — bot daftarga qo'shadi.
  - `/daily now` — hisobotni hozir olish, `/daily off` — o'chirish.
  - Vaqtni `.env` dagi `DAILY_REPORT_TIME` bilan o'zgartirasiz.
  - Ovozli xabar uchun `AISHA_API_KEY` kerak (o'zbek, rus, ingliz). Kalit bo'lmasa — faqat matn.

## 📞 Hisobotni Telegram qo'ng'irog'i bilan olish (o'zbekcha ovozda)
Telegram botlari o'zi qo'ng'iroq qila olmaydi, shuning uchun qo'ng'iroqni **CallMeBot**
xizmati qiladi, ovozni esa **Aisha** (o'zbekcha Gulnoza ovozi) tayyorlaydi:

```
21:00 → agent hisobot yozadi → Aisha o'zbekcha ovoz → MP3 → CallMeBot Telegram'dan qo'ng'iroq qiladi
```

Sozlash (bir marta):
1. Telegram'da **@CallMeBot_txtbot** ga `/start` yozing (ruxsat berish uchun, majburiy).
2. Telegram sozlamalarida **username** o'rnating (masalan `@akobir`).
3. `.env` da `AISHA_API_KEY` va `PUBLIC_BASE_URL=http://SERVER_IP:8080` ni yozing,
   serverda 8080-portni oching (`docker-compose.yml` da ochilgan).
4. Botga `/call` yozing (yoki `/call @username`), keyin `/daily` yoqilgan bo'lsin.
5. Sinab ko'ring: `/call test` — darhol qo'ng'iroq keladi.

Bilish kerak:
- Bepul qo'ng'iroq qisqa (~30 soniya), shuning uchun qo'ng'iroqda **qisqa xulosa**
  o'qiladi; batafsil matn va ovozli xabar chatga keladi.
- Qo'ng'iroq bir tomonlama (bot gapiradi). Javobni ovozli xabar bilan yozasiz.
- CallMeBot — tashqi, norasmiy xizmat; hisobot audiosi unga havola orqali beriladi
  (tasodifiy nomli fayl, 1 soatdan keyin o'chiriladi).
- `/call off` — qo'ng'iroqni o'chirish.

## Buyruqlar
| Buyruq | Vazifasi |
|---|---|
| `/start` | Salomlashish va imkoniyatlar |
| `/daily` | Har kuni 21:00 da kunlik hisobot (matn + ovoz). `/daily now` — hozir, `/daily off` — o'chirish |
| `/call` | Kunlik hisobotni Telegram qo'ng'irog'i bilan o'zbekcha o'qib berish. `/call test` — sinash, `/call off` — o'chirish |
| `/report` | Oylik hisobot (Excel): foyda-zarar, pul oqimi, soliqlar, qarzdorlar, ogohlantirishlar. Davr ko'rsatish mumkin: `/report noyabr 2026` |
| `/profile` | Biznes profili: agent biznesingizni bir marta so'rab, eslab qoladi |
| `/new` | Yangi suhbat (fayllar saqlanadi) |
| `/files` | Yuklangan fayllar va hisobotlar ro'yxati |
| `/lang` | Tilni tanlash: o'zbek / rus / ingliz |
| `/id` | Telegram ID raqamingiz |

## Misollar
- 📎 `bank_noyabr.xlsx` + izoh: *"Noyabr bank ko'chirmasidan provodka qilib ber"*
- *"5 ta xodim uchun noyabr oyligini hisobla: …"*
- 📎 `oborot.xlsx` + izoh: *"IFRS bo'yicha foyda-zarar hisobotini tuz"*
- *"QQS to'lovchiga o'tsam qancha soliq to'layman? Aylanma 3 mlrd"*
- 🎤 *"Bugun Anvarga 5 million naqd avans berdim, provodkasini qil"*
- *"Сделай акт сверки с поставщиком по приложенной выписке"*
- *"Prepare an IFRS cash flow statement from this trial balance"*

## Xarajat va xavfsizlik
- Har bir so'rov Anthropic API orqali to'lanadi. `MAX_BUDGET_USD` bitta so'rov uchun
  chegarani belgilaydi; `CLAUDE_MODEL=sonnet` arzonroq, `opus` kuchliroq.
- Bot faqat ruxsat berilgan ID larga javob beradi. Tokenni va `.env` ni hech kimga bermang.
- Agent `workspace/` papkasida ishlaydi va internetga chiqmaydi (WebFetch/WebSearch o'chirilgan).
- Moliyaviy ma'lumotlar Anthropic API orqali qayta ishlanadi — kompaniya siyosatiga mosligini tekshiring.
- Agent faqat qoralama tayyorlaydi: provodka va soliq hisobotini buxgalter tasdiqlaydi.

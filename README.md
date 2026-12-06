# 🚗 Avto Zapchast Telegram Bot

Avto ehtiyot qismlar do'koni uchun Telegram bot. Mijoz mahsulot kodini yuborsa narxini Excel katalogdan topib beradi,
avto zapchast haqida savol bersa Gemini AI orqali o'zbek tilida javob beradi.

## Bot nima qiladi?
- 🔢 Kod yuborsangiz (masalan `00001`) → nomi, narxi, markasi va izohini ko'rsatadi
- 💬 Savol yuborsangiz → Gemini AI javob beradi
- 📋 `/katalog` → mavjud mahsulotlar ro'yxati (birinchi 20 tasi)

## Ishga tushirish

1. Python 3.10+ o'rnating: https://python.org
2. Kutubxonalarni o'rnating:
   ```
   pip install -r requirements.txt
   ```
3. `.env.example` faylini `.env` deb nusxalang va ichiga kalitlarni yozing:
   - `TELEGRAM_TOKEN`: [@BotFather](https://t.me/BotFather) bergan bot tokeni
   - `GEMINI_API_KEY`: https://aistudio.google.com/apikey sahifasidan olinadigan kalit
4. Botni ishga tushiring:
   ```
   python bot.py
   ```

> Kalitlarni hech qachon kodga yozmang va GitHub'ga yuklamang: `.env` fayli `.gitignore` ichida.

## Katalog

`zapchastlar_katalog__1_.xlsx` ustunlari: `Kod`, `Nomi`, `Narx (so'm)`, `Marka`, `Izoh`.
Repodagi fayl bo'sh namunadir: kodlar bor, mahsulot ma'lumotlarini o'zingiz to'ldirasiz.

## Railway'ga joylashtirish (24/7 ishlash uchun)
1. railway.app ga GitHub bilan kiring
2. "New Project" → shu repo
3. Variables bo'limiga `TELEGRAM_TOKEN` va `GEMINI_API_KEY` qo'shing
4. Tayyor, bot 24/7 ishlaydi

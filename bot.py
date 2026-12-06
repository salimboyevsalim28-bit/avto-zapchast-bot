import os
import logging
import pandas as pd
import google.generativeai as genai
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# === SOZLAMALAR ===
# Kalitlar kodda emas, muhit o'zgaruvchilarida (yoki .env faylida) saqlanadi.
# Namuna: .env.example
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
EXCEL_FILE = os.environ.get("EXCEL_FILE", "zapchastlar_katalog__1_.xlsx")

if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
    raise SystemExit(
        "TELEGRAM_TOKEN va GEMINI_API_KEY topilmadi. "
        ".env.example faylini .env deb nusxalang va kalitlarni yozing."
    )

# === LOGGING ===
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# === GEMINI SOZLASH ===
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# === EXCEL YUKLASH ===
def load_excel():
    try:
        df = pd.read_excel(EXCEL_FILE, dtype={"Kod": str})
        df["Kod"] = df["Kod"].str.strip()
        return df
    except Exception as e:
        logging.error(f"Excel yuklashda xato: {e}")
        return None

df = load_excel()

# === /start BUYRUG'I ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚗 Assalomu alaykum! Avto Zapchast Botiga xush kelibsiz!\n\n"
        "📦 Mahsulot kodi yuboring → narxini ko'rsataman\n"
        "❓ Avto zapchast haqida savol bering → javob beraman\n\n"
        "Misol: 00001 yoki 'Nexia uchun moy filtri qancha turadi?'"
    )

# === /help BUYRUG'I ===
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 Yordam:\n\n"
        "🔢 Mahsulot kodi yuboring (masalan: 00001)\n"
        "   → Narx va ma'lumotlarini ko'rsataman\n\n"
        "💬 Savol yuboring (masalan: 'Tormoz kolodkasi qanday almashtiriladi?')\n"
        "   → Sun'iy intellekt javob beradi\n\n"
        "📋 /katalog → Barcha mahsulotlar ro'yxati"
    )

# === /katalog BUYRUG'I ===
async def katalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global df
    df = load_excel()
    if df is None:
        await update.message.reply_text("❌ Katalog yuklanmadi.")
        return

    # Faqat to'ldirilgan mahsulotlarni ko'rsatish
    filled = df[df["Nomi"].notna() & (df["Nomi"] != "")]
    if filled.empty:
        await update.message.reply_text("📋 Katalogda hali mahsulot ma'lumoti kiritilmagan.")
        return

    text = "📋 *Mavjud mahsulotlar:*\n\n"
    for _, row in filled.head(20).iterrows():
        text += f"🔹 `{row['Kod']}` — {row['Nomi']} — {row['Narx (so\'m)']} so'm\n"

    if len(filled) > 20:
        text += f"\n...va yana {len(filled) - 20} ta mahsulot"

    await update.message.reply_text(text, parse_mode="Markdown")

# === XABAR HANDLER ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global df
    user_text = update.message.text.strip()

    # Kod tekshirish (raqamli, 3-6 xona)
    if user_text.isdigit() or (len(user_text) <= 6 and user_text.isdigit()):
        kod = user_text.zfill(5)  # 5 xonaga to'ldirish
        df = load_excel()

        if df is None:
            await update.message.reply_text("❌ Katalog yuklanmadi.")
            return

        natija = df[df["Kod"] == kod]

        if natija.empty:
            await update.message.reply_text(
                f"❌ *{kod}* kodli mahsulot topilmadi.\n\n"
                "To'g'ri kod yuboryapsizmi? Masalan: 00001",
                parse_mode="Markdown"
            )
        else:
            row = natija.iloc[0]
            nomi = row["Nomi"] if pd.notna(row["Nomi"]) and row["Nomi"] != "" else "Kiritilmagan"
            narx = row["Narx (so'm)"] if pd.notna(row["Narx (so'm)"]) else "Kiritilmagan"
            marka = row["Marka"] if pd.notna(row["Marka"]) and row["Marka"] != "" else "Kiritilmagan"
            izoh = row["Izoh"] if pd.notna(row["Izoh"]) and row["Izoh"] != "" else "Yo'q"

            text = (
                f"✅ *Mahsulot topildi!*\n\n"
                f"🔢 *Kod:* `{kod}`\n"
                f"📦 *Nomi:* {nomi}\n"
                f"💰 *Narx:* {narx} so'm\n"
                f"🚗 *Marka:* {marka}\n"
                f"📝 *Izoh:* {izoh}"
            )
            await update.message.reply_text(text, parse_mode="Markdown")

    else:
        # AI ga savol yuborish
        await update.message.reply_text("🤔 Javob tayyorlanmoqda...")
        try:
            prompt = (
                f"Sen avto zapchast do'konining yordamchisisisan. "
                f"Faqat avtomobil va avto zapchastlar haqida savollarga javob ber. "
                f"Javobni o'zbek tilida qisqa va aniq ber.\n\n"
                f"Savol: {user_text}"
            )
            response = model.generate_content(prompt)
            await update.message.reply_text(f"🤖 {response.text}")
        except Exception as e:
            logging.error(f"Gemini xato: {e}")
            await update.message.reply_text(
                "❌ Javob olishda xato yuz berdi. Iltimos qayta urinib ko'ring."
            )

# === BOTNI ISHGA TUSHIRISH ===
if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("katalog", katalog))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Bot ishga tushdi!")
    app.run_polling()

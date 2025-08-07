import os
import tempfile
import logging
import pandas as pd
import nest_asyncio
import asyncio

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    CommandHandler,
    filters,
)
from pydub import AudioSegment
import speech_recognition as sr
from fuzzywuzzy import process
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)
nest_asyncio.apply()
# Load Q&A data from Excel
def load_qa_from_excel(path):
    df = pd.read_excel(path)
    qas = []
    for _, row in df.iterrows():
        question = str(row["Question"]).strip()
        answer = str(row["Answer"]).strip()
        qas.append((question, answer))
    return qas

# Fuzzy search best match
def find_best_match(query, qas):
    questions = [q for q, a in qas]
    best_match, score = process.extractOne(query, questions)
    logger.info(f"Query: {query} | Best match: {best_match} | Score: {score}")
    return best_match, score

# Convert OGG voice to WAV
def ogg_to_wav(ogg_path, wav_path):
    audio = AudioSegment.from_file(ogg_path)
    audio.export(wav_path, format="wav")

# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎙️ Hello! Send your question by text or voice.\n"
        "I'll search the best match from the Excel file and return the answer."
    )

# Handle voice messages
async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    voice = update.message.voice
    if not voice:
        await update.message.reply_text("Please send a voice message.")
        return

    ogg_file = await context.bot.get_file(voice.file_id)
    with tempfile.TemporaryDirectory() as tmpdirname:
        ogg_path = os.path.join(tmpdirname, "voice.ogg")
        wav_path = os.path.join(tmpdirname, "voice.wav")

        await ogg_file.download_to_drive(ogg_path)
        ogg_to_wav(ogg_path, wav_path)

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
            try:
                text = recognizer.recognize_google(audio_data)
                logger.info(f"Recognized speech: {text}")
            except Exception as e:
                logger.error(f"Speech recognition error: {e}")
                await update.message.reply_text("❌ Sorry, I couldn't understand the audio.")
                return

    best_q, score = find_best_match(text, context.bot_data['qas'])
    if score < 70:
        await update.message.reply_text("❌ No matching question found.")
        return

    for q, a in context.bot_data['qas']:
        if q == best_q:
            await update.message.reply_text(f"*Q:* {q}\n\n*A:* {a}", parse_mode="Markdown")
            return

# Handle text messages
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    if not user_text:
        await update.message.reply_text("Please send a text or voice message.")
        return

    best_q, score = find_best_match(user_text, context.bot_data['qas'])
    if score < 70:
        await update.message.reply_text("❌ No matching question found.")
        return

    for q, a in context.bot_data['qas']:
        if q == best_q:
            await update.message.reply_text(f"*Q:* {q}\n\n*A:* {a}", parse_mode="Markdown")
            return

# Main bot entry point
async def main():
    TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    if not TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not found in .env file!")
        return

    qas = load_qa_from_excel("questions_answers.xlsx")
    logger.info(f"✅ Loaded {len(qas)} Q&A pairs from Excel.")

    app = ApplicationBuilder().token(TOKEN).build()
    app.bot_data['qas'] = qas

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.VOICE, voice_handler))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), text_handler))

    logger.info("🤖 Bot is running...")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())

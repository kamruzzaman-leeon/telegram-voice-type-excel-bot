# 🤖 Telegram Voice-Excel Q&A Bot

This is a smart Telegram bot that accepts **voice or text** questions and returns the **most relevant answer** by searching from a provided Excel (`.xlsx`) file. It uses fuzzy keyword matching to return best-fit answers from your knowledge base.

---

## 📦 Features

- 🎙️ Voice recognition (Speech-to-Text)
- 🔍 Fuzzy search using `fuzzywuzzy` and `Levenshtein`
- 📊 Excel-based question-answer training data
- 💡 Returns most relevant Q&A based on user input
- 🔁 Continuous polling using `python-telegram-bot` v20+

---

## 🛠️ Installation

### 1. Clone the project

```bash
git clone https://github.com/kamruzzaman-leeon/telegram-voice-excel-bot.git
cd telegram-voice-excel-bot

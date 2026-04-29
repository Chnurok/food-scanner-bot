# Food Scanner Bot

Telegram bot for analyzing food labels with vision AI.

It can work from a product photo or a text query, and it can personalize the response using a saved health profile.

## What it does

- reads product labels from photos
- analyzes ingredients with Claude Vision
- flags harmful additives and questionable ingredients
- highlights useful parts of the composition when present
- stores a simple user health profile to personalize advice
- supports both photo-based and text-based analysis

## Features

- 📸 photo analysis
- ✍️ text-based product lookup
- 👤 health profile support
- ⚠️ additive and ingredient warnings
- 🇷🇺 Russian-language UX
- 🤖 Telegram-first flow

## Requirements

- Python 3.10+
- Telegram bot token
- Anthropic API key

## Install

```bash
git clone https://github.com/Chnurok/food-scanner-bot.git
cd food-scanner-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Use environment variables:

```bash
export TELEGRAM_BOT_TOKEN=your_bot_token
export ANTHROPIC_API_KEY=your_anthropic_key
export PROFILES_FILE=./profiles.json
```

Create the profile store from the example:

```bash
cp profiles.json.example profiles.json
```

## Run

```bash
python3 bot.py
```

## User flow

1. open the bot with `/start`
2. choose photo mode or text mode
3. optionally fill in a health profile
4. send a product label or product name
5. receive a short ingredient-focused analysis

## Health profile support

The bot can save lightweight user context such as:

- nutrition goals
- allergies
- health conditions
- basic personal preferences

That lets the answer shift from generic analysis to more personal recommendations.

## Example use cases

- checking snack ingredients in a store
- evaluating additives quickly from a package photo
- comparing processed foods for health-conscious users
- building a more personalized nutrition assistant experience

## Notes

- Responses depend on image quality and label readability.
- This project is designed as a practical Telegram bot, not a medical device.
- Health-related output should be treated as informational guidance, not diagnosis.

## License

MIT

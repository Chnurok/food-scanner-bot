# Food Scanner Bot

![Preview](assets/preview.svg)

Telegram bot for analyzing food labels with vision AI.

It can work from a product photo or a text query, and it can personalize the response using a saved health profile.

## Why use it

This is a practical consumer bot: point it at a label, get a short ingredient-focused breakdown, and shift the answer based on allergies, goals, or health context.

## Highlights

- 📸 reads product labels from photos
- ✍️ supports text-based product lookup
- 👤 stores a lightweight health profile
- ⚠️ flags harmful additives and questionable ingredients
- 🇷🇺 Russian-language UX
- 🤖 Telegram-first flow

## Quick start

```bash
git clone https://github.com/Chnurok/food-scanner-bot.git
cd food-scanner-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
cp profiles.json.example profiles.json
python3 bot.py
```

## Configuration

```bash
TELEGRAM_BOT_TOKEN=your_bot_token
ANTHROPIC_API_KEY=your_anthropic_key
PROFILES_FILE=./profiles.json
```

## User flow

1. open the bot with `/start`
2. choose photo mode or text mode
3. optionally fill in a health profile
4. send a product label or product name
5. receive a short ingredient-focused analysis

## Example use cases

- checking snack ingredients in a store
- evaluating additives quickly from a package photo
- comparing processed foods for health-conscious users
- building a more personalized nutrition assistant experience

## Notes

- responses depend on image quality and label readability
- this project is practical product guidance, not a medical device
- health-related output should be treated as informational, not diagnostic

## License

MIT

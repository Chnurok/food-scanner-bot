# Food Scanner Bot

Telegram бот для анализа состава продуктов с использованием Claude Vision API.

## Возможности

- 📸 Сканирование фото продуктов
- 🔍 Анализ состава через Claude Vision
- 🧪 Оценка вредности ингредиентов
- 💡 Рекомендации по здоровому питанию
- 🇷🇺 Русский интерфейс

## Установка

```bash
pip install python-telegram-bot anthropic requests pillow
```

## Конфигурация

Переменные окружения:
```bash
TELEGRAM_BOT_TOKEN=your_bot_token
ANTHROPIC_API_KEY=your_anthropic_key
```

Создайте `profiles.json`:
```json
{}
```

## Запуск

```bash
python bot.py
```

## Systemd Service

```ini
[Unit]
Description=Food Scanner Telegram Bot
After=network.target

[Service]
Type=simple
User=clawd
WorkingDirectory=/home/clawd/food-bot
Environment="TELEGRAM_BOT_TOKEN=YOUR_TOKEN"
Environment="ANTHROPIC_API_KEY=YOUR_KEY"
ExecStart=/usr/bin/python3 /home/clawd/food-bot/bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Использование

1. Отправьте боту фото упаковки продукта
2. Бот проанализирует состав
3. Получите детальный отчёт о вредности и рекомендации

## Лицензия

MIT
